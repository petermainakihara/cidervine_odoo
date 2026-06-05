from odoo import models, fields

class WorkshopChecklist(models.Model):
    _name = 'workshop.checklist'
    _description = 'Workshop Checklist'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
class WorkshopChecklistItem(models.Model):
    _name = 'workshop.checklist.item'
    _description = 'Workshop Checklist Item'

    #workshop_order_id = fields.Many2one(
    #    comodel_name='workshop.order',
    #    string='Workshop Order',
    #    ondelete='cascade'
    #)

    checklist_item_id = fields.Many2one(
        comodel_name='sales.checklist',
        string='Checklist Item'
    )
    is_available = fields.Boolean(string='Is Available')
    narration = fields.Text(string='Narration')
    dispatch_order_id = fields.Many2one(
        comodel_name='workshop.order',
        string='Dispatch Order',
        ondelete='cascade'
    )
