from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    copilot_scrap_pct = fields.Float("Expected Scrap %", help="Added on top of BoM material cost when estimating make cost.")
