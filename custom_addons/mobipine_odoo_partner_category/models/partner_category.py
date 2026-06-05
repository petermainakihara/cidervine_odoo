from odoo import models, fields

class PartnerCategory(models.Model):
    _name = 'partner.category'
    _description = 'Partner Category'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')

class TradeCategory(models.Model):
    _name = 'trade.category'
    _description = 'Trade Category'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')

class OutletType(models.Model):
    _name = 'outlet.type'
    _description = 'Outlet Type'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')

class County(models.Model):
    _name = 'county'
    _description = 'County'
    _order = 'name'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')

class SubCounty(models.Model):
    _name = 'sub.county'
    _description = 'Sub-County'
    _order = 'name'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')
    county_id = fields.Many2one(
        'county', 
        string='County', 
        required=True, 
        ondelete='cascade'
    )