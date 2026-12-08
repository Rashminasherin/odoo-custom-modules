from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    copilot_promise_date = fields.Date("Promise Date", readonly=True, copy=False)
    copilot_summary = fields.Text("Copilot Analysis", readonly=True, copy=False)

    def action_copilot_check(self):
        for order in self:
            lines = order.order_line.filtered(lambda l: not l.display_type and l.product_id)
            report, dates, unknown, others = [], [], False, {}
            for line in lines:
                r = line._copilot_compute()
                line.write({
                    "copilot_free_qty": r["free"], "copilot_shortage_qty": r["short"],
                    "copilot_promise_date": r["date"], "copilot_source": r["source"],
                })
                if r["date"]:
                    dates.append(r["date"])
                else:
                    unknown = True
                report.append("%s: need %s, free %s -> %s (%s)" % (
                    line.product_id.display_name, line.product_uom_qty, r["free"],
                    r["date"] or "no date", dict(line._fields["copilot_source"].selection)[r["source"]]))
                for m in r["competing"]:
                    so = m.sale_line_id.order_id.name or m.reference
                    others[so] = others.get(so, 0.0) + max(m.product_qty - m.quantity, 0.0)
            if others:
                report.append("Orders already waiting for the same stock: " + ", ".join(
                    "%s (%s units)" % kv for kv in others.items()))
            if unknown:
                report.append("Warning: some products have no stock, receipt, BoM or vendor, so no date can be promised.")
            order.write({
                "copilot_promise_date": max(dates) if dates and not unknown else False,
                "copilot_summary": "\n".join(report),
            })
        return True

    def action_copilot_apply(self):
        for order in self.filtered("copilot_promise_date"):
            order.commitment_date = fields.Datetime.to_datetime(order.copilot_promise_date)
        return True
