from odoo import models, fields

class WorkShopOrderCheck(models.Model):
    _name = 'workshop.vehicle.check'
    _description = 'Vehicle Check out'

    workshop_order_id = fields.Many2one('workshop.order', string='Workshop Order', required=True)
    checklist_item_id = fields.Many2one('workshop.checklist', string='Checklist Item', required=True)
    is_available = fields.Boolean(string='Is Available', default=False)
    narration = fields.Char(string='Narration')



