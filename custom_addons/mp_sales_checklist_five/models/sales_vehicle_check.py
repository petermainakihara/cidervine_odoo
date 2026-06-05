from odoo import models, fields

class SalesVehicleCheck(models.Model):
    _name = 'sales.vehicle.check'
    _description = 'Vehicle Check In'

    sale_order_id = fields.Many2one('sale.order', string='Sale Order', required=True)
    checklist_item_id = fields.Many2one('sales.checklist', string='Checklist Item', required=True)
    is_available = fields.Boolean(string='Is Available', default=False)
    narration = fields.Char(string='Narration')



