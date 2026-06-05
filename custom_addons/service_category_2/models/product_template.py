from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    service_category_ids = fields.Many2many(
        'service.category',
        'service_category_product_rel',
        'product_id',
        'category_id',
        string="Service Categories"
    )
