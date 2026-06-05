from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    partner_category_id = fields.Many2one(
        'partner.category',
        string='Partner Category'
    )
    trade_category_id = fields.Many2one(
        'trade.category',
        string='Trade Category'
    )
    outlet_type_id = fields.Many2one(
        'outlet.type',
        string='Outlet Type'
    )
    county_id = fields.Many2one(
        'county',
        string='County'
    )
    sub_county_id = fields.Many2one(
        'sub.county',
        string='Sub-County'
    )