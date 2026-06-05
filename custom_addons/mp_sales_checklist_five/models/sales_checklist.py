from odoo import models, fields, api

class SalesChecklist(models.Model):
    _name = 'sales.checklist'
    _description = 'Sales Checklist'

    name = fields.Char(string='Checklist Item', required=True)
    active = fields.Boolean(string='Active', default=True)
    description = fields.Text(string='Description')
