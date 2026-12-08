from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestCopilot(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Copilot Customer"})
        cls.wh = cls.env["stock.warehouse"].search([("company_id", "=", cls.env.company.id)], limit=1)
        cls.today = fields.Date.context_today(cls.env["sale.order"])

    def _product(self, name):
        return self.env["product.product"].create({"name": name, "type": "consu", "is_storable": True})

    def _check(self, product, qty):
        order = self.env["sale.order"].create({
            "partner_id": self.partner.id,
            "order_line": [(0, 0, {"product_id": product.id, "product_uom_qty": qty})],
        })
        order.action_copilot_check()
        return order, order.order_line

    def test_in_stock(self):
        p = self._product("In stock")
        self.env["stock.quant"]._update_available_quantity(p, self.wh.lot_stock_id, 10)
        order, line = self._check(p, 5)
        self.assertEqual(line.copilot_source, "stock")
        self.assertEqual(order.copilot_promise_date, self.today)

    def test_no_supply_has_no_date(self):
        order, line = self._check(self._product("Nothing"), 5)
        self.assertEqual(line.copilot_source, "unknown")
        self.assertFalse(order.copilot_promise_date)

    def test_vendor_lead_time(self):
        p = self._product("Bought")
        vendor = self.env["res.partner"].create({"name": "Vendor"})
        self.env["product.supplierinfo"].create({
            "partner_id": vendor.id, "product_tmpl_id": p.product_tmpl_id.id, "delay": 7, "price": 3.0})
        order, line = self._check(p, 5)
        self.assertEqual(line.copilot_source, "replenish")
        self.assertEqual(line.copilot_promise_date, self.today + timedelta(days=7 + self.env.company.po_lead))
        self.assertEqual(line.copilot_buy_cost, 3.0)
