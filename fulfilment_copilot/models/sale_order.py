from odoo import fields, models

from ..utils import margin_pct, priority_score


class SaleOrder(models.Model):
    _inherit = "sale.order"

    copilot_promise_date = fields.Date("Promise Date", readonly=True, copy=False)
    copilot_margin_pct = fields.Float("True Margin %", readonly=True, copy=False)
    copilot_priority_score = fields.Float("Priority Score", readonly=True, copy=False)
    copilot_summary = fields.Text("Copilot Analysis", readonly=True, copy=False)

    def _copilot_score(self, margin):
        days = None
        if self.commitment_date:
            days = (self.commitment_date.date() - fields.Date.context_today(self)).days
        return priority_score(self.partner_id.commercial_partner_id.copilot_tier, margin, days)

    def action_copilot_check(self):
        min_margin = float(self.env["ir.config_parameter"].sudo().get_param("fulfilment_copilot.min_margin", 10))
        for order in self:
            lines = order.order_line.filtered(lambda l: not l.display_type and l.product_id)
            report, dates, unknown, others, net, cost = [], [], False, {}, 0.0, 0.0
            for line in lines:
                # sudo: salespeople usually lack Inventory/Manufacturing/Purchase rights, but need the supply picture
                r, c = line.sudo()._copilot_compute(), line.sudo()._copilot_costs()
                line.write({
                    "copilot_free_qty": r["free"], "copilot_shortage_qty": r["short"],
                    "copilot_promise_date": r["date"], "copilot_source": r["source"],
                    "copilot_make_cost": c["make"], "copilot_buy_cost": c["buy"],
                    "copilot_margin_pct": c["margin"], "copilot_advice": c["advice"],
                })
                net += c["net_total"]
                cost += c["cost_total"]
                if r["date"]:
                    dates.append(r["date"])
                else:
                    unknown = True
                report.append("%s: need %s, free %s -> %s (%s); margin %.1f%%; %s" % (
                    line.product_id.display_name, line.product_uom_qty, r["free"],
                    r["date"] or "no date", dict(line._fields["copilot_source"].selection)[r["source"]],
                    c["margin"], c["advice"]))
                if c["margin"] < min_margin:
                    report.append("  Warning: margin below %.0f%% for %s" % (min_margin, line.product_id.display_name))
                for m in r["competing"]:
                    so = m.sale_line_id.order_id
                    if so:
                        others[so] = others.get(so, 0.0) + max(m.product_qty - m.quantity, 0.0)
            margin = margin_pct(net, cost)
            score = order._copilot_score(margin)
            if others:
                ranking = sorted([(score, order.name + " (this)", 0.0)] + [
                    (o.copilot_priority_score, o.name, q) for o, q in others.items()], reverse=True)
                report.append("Scarce stock: %d orders compete. Priority ranking (tier + margin + urgency):" % len(ranking))
                report += ["  #%d %s - score %.0f%s" % (i, n, sc, " - %s units waiting" % q if q else "")
                           for i, (sc, n, q) in enumerate(ranking, 1)]
                report.append("  Orders never checked by Copilot show score 0.")
            if unknown:
                report.append("Warning: some products have no stock, receipt, BoM or vendor, so no date can be promised.")
            order.write({
                "copilot_promise_date": max(dates) if dates and not unknown else False,
                "copilot_margin_pct": margin, "copilot_priority_score": score,
                "copilot_summary": "\n".join(report),
            })
        return True

    def action_copilot_apply(self):
        for order in self.filtered("copilot_promise_date"):
            order.commitment_date = fields.Datetime.to_datetime(order.copilot_promise_date)
        return True
