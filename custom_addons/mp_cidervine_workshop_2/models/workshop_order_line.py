# File: /home/bakari-rhoka-bubu/Development/WORK/odoo17/custom-addons/mp_cidervine_workshop_2/models/workshop_order_line.py

from odoo import models, fields, api

class WorkshopOrderLine(models.Model):
    _name = 'workshop.order.line'
    _description = 'Workshop Order Line'

    workshop_order_id = fields.Many2one('workshop.order', string='Workshop Order', required=True)
    product_id = fields.Many2one('product.product', string='Product', required=True)
    quantity = fields.Float(string='Quantity', required=True)
    price_unit = fields.Float(string='Unit Price', required=True)
    subtotal = fields.Float(string='Subtotal', compute='_compute_subtotal', store=True)

    @api.depends('quantity', 'price_unit')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.price_unit
