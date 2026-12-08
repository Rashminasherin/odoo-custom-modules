from odoo import api, fields, models

from ..utils import pick_incoming_date, risk_level, risk_score

OPEN_STATES = ("confirmed", "waiting", "partially_available", "assigned")


class CopilotOrderRisk(models.Model):
    _name = "copilot.order.risk"
    _description = "Confirmed Order Delivery Risk"
    _order = "risk_score desc, deadline"

    _order_unique = models.Constraint("UNIQUE(order_id)", "One risk record per order.")

    order_id = fields.Many2one("sale.order", required=True, ondelete="cascade", index=True)
    partner_id = fields.Many2one(related="order_id.partner_id", store=True)
    user_id = fields.Many2one(related="order_id.user_id", store=True, string="Salesperson")
    company_id = fields.Many2one(related="order_id.company_id", store=True)
    deadline = fields.Date()
    overdue_days = fields.Integer()
    unreserved_qty = fields.Float("Unreserved Qty")
    risk_score = fields.Float("Risk Score", aggregator="avg")
    level = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")], default="low")
    reason = fields.Text()

    def _evaluate(self, order):
        """Risk values for one confirmed order, or None if nothing is left to deliver."""
        today = fields.Date.context_today(self)
        moves = self.env["stock.move"].search([
            ("sale_line_id", "in", order.order_line.ids),
            ("state", "in", OPEN_STATES),
            ("picking_type_id.code", "=", "outgoing"),
        ])
        if not moves:
            return None
        deadline = order.commitment_date.date() if order.commitment_date else min(m.date.date() for m in moves)
        overdue = max((today - deadline).days, 0)
        total = sum(moves.mapped("product_qty"))
        short = {m: max(m.product_qty - m.quantity, 0.0) for m in moves}
        unreserved = sum(short.values())
        late_products = []
        for m, qty in short.items():
            if not qty:
                continue
            incoming = self.env["stock.move"].search([
                ("product_id", "=", m.product_id.id),
                ("state", "in", ("waiting", "confirmed", "assigned")),
                ("picking_type_id.code", "=", "incoming"),
                ("picking_type_id.warehouse_id", "=", m.picking_type_id.warehouse_id.id),
            ])
            date = pick_incoming_date(qty, [(i.date.date(), i.product_qty) for i in incoming])
            if date is None or date > deadline:
                late_products.append("%s (%s)" % (m.product_id.display_name, "no incoming supply" if date is None else "supply on %s" % date))
        score = risk_score(overdue, unreserved / total if total else 0, bool(late_products))
        reasons = []
        if overdue:
            reasons.append("%d days past the delivery date" % overdue)
        if unreserved:
            reasons.append("%s of %s units not reserved" % (unreserved, total))
        if late_products:
            reasons.append("Supply too late or missing: " + ", ".join(late_products))
        return {"deadline": deadline, "overdue_days": overdue, "unreserved_qty": unreserved,
                "risk_score": score, "level": risk_level(score), "reason": "; ".join(reasons) or "On track"}

    @api.model
    def _refresh(self):
        """Recompute risk for all confirmed orders; open an activity when an order turns high/critical."""
        self = self.sudo()
        existing = {r.order_id.id: r for r in self.search([])}
        for order in self.env["sale.order"].search([("state", "=", "sale")]):
            vals = self._evaluate(order)
            rec = existing.pop(order.id, None)
            if vals is None:
                if rec:
                    rec.unlink()
                continue
            was_high = rec and rec.level in ("high", "critical")
            if rec:
                rec.write(vals)
            else:
                rec = self.create(dict(vals, order_id=order.id))
            if rec.level in ("high", "critical") and not was_high:
                order.activity_schedule(
                    "mail.mail_activity_data_todo",
                    summary="Order at risk (%s): %s" % (rec.level, order.name),
                    note=rec.reason, user_id=(order.user_id or self.env.user).id)
        for rec in existing.values():  # no longer confirmed (cancelled, etc.)
            rec.unlink()

    @api.model
    def action_open(self):
        self._refresh()
        return self.env["ir.actions.act_window"]._for_xml_id("fulfilment_copilot.copilot_order_risk_action")
