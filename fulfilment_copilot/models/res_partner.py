from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    copilot_tier = fields.Selection(
        [("standard", "Standard"), ("silver", "Silver"), ("gold", "Gold"), ("strategic", "Strategic")],
        "Customer Tier", default="standard", help="Used to rank orders that compete for scarce stock.")
