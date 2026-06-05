from odoo import models, fields

class SaleServiceCategory(models.Model):
    _name = 'sale.service.category'
    _description = 'Service Category'

    name = fields.Char(string="Category Name", required=True)
    description = fields.Text(string="Description")
