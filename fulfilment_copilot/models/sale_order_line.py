from datetime import timedelta

from odoo import fields, models
from odoo.tools import float_compare

from ..utils import pick_incoming_date

OPEN_OUT = ("confirmed", "waiting", "partially_available")


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    copilot_free_qty = fields.Float("Free Qty", readonly=True, copy=False)
    copilot_shortage_qty = fields.Float("Shortage", readonly=True, copy=False)
    copilot_promise_date = fields.Date("Promise Date", readonly=True, copy=False)
    copilot_source = fields.Selection(
        [
            ("stock", "In stock"),
            ("purchase", "Incoming receipt"),
            ("manufacture", "Manufacture"),
            ("replenish", "New purchase"),
            ("unknown", "No supply found"),
        ],
        "Supplied By", readonly=True, copy=False,
    )

    def _copilot_backlog(self, product, warehouse):
        """Unreserved demand from other orders: it is served before us (FIFO)."""
        moves = self.env["stock.move"].search([
            ("product_id", "=", product.id),
            ("state", "in", OPEN_OUT),
            ("picking_type_id.code", "=", "outgoing"),
            ("picking_type_id.warehouse_id", "=", warehouse.id),
            ("sale_line_id", "not in", self.ids),
        ])
        return moves, sum(max(m.product_qty - m.quantity, 0.0) for m in moves)

    def _copilot_incoming(self, product, warehouse):
        moves = self.env["stock.move"].search([
            ("product_id", "=", product.id),
            ("state", "in", ("waiting", "confirmed", "assigned")),
            ("picking_type_id.code", "=", "incoming"),
            ("picking_type_id.warehouse_id", "=", warehouse.id),
        ])
        return [(m.date.date(), m.product_qty) for m in moves]

    def _copilot_manufacture_days(self, product, short, warehouse):
        """Days to build `short` units, or None if the product has no BoM."""
        company = self.order_id.company_id
        bom = self.env["mrp.bom"]._bom_find(product, company_id=company.id).get(product)
        if not bom:
            return None
        delays = [0]
        for bl in bom.bom_line_ids:
            comp = bl.product_id
            need = bl.product_qty * short / (bom.product_qty or 1.0)
            free = comp.with_context(warehouse_id=warehouse.id).free_qty
            if comp.is_storable and float_compare(free, need, precision_rounding=comp.uom_id.rounding) < 0:
                seller = comp._select_seller(quantity=need, uom_id=comp.uom_id)
                delays.append((seller.delay if seller else 0) + company.po_lead)
        return bom.produce_delay + company.manufacturing_lead + max(delays)

    def _copilot_compute(self):
        """Return {free, short, date, source, competing} for one line."""
        self.ensure_one()
        product, order = self.product_id, self.order_id
        base = fields.Date.context_today(self) + timedelta(days=self.customer_lead or 0)
        res = {"free": 0.0, "short": 0.0, "date": base, "source": "stock", "competing": self.env["stock.move"]}
        if not product.is_storable:
            return res
        wh = order.warehouse_id
        uom = self.product_uom_id if "product_uom_id" in self._fields else self.product_uom  # renamed in 19
        qty = uom._compute_quantity(self.product_uom_qty, product.uom_id)
        free = product.with_context(warehouse_id=wh.id).free_qty
        short = max(qty - free, 0.0)
        res.update(free=free, short=short)
        if not short:
            return res

        competing, backlog = self._copilot_backlog(product, wh)
        res["competing"] = competing
        date = pick_incoming_date(short + backlog, self._copilot_incoming(product, wh))
        if date:
            res.update(date=max(base, date + timedelta(days=1)), source="purchase")
            return res
        days = self._copilot_manufacture_days(product, short, wh)
        if days is not None:
            res.update(date=base + timedelta(days=days), source="manufacture")
            return res
        seller = product._select_seller(quantity=short, uom_id=product.uom_id)
        if seller:
            res.update(date=base + timedelta(days=seller.delay + order.company_id.po_lead), source="replenish")
        else:
            res.update(date=False, source="unknown")
        return res
