from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = "account.move"

    vehicle_id = fields.Many2one('fleet.vehicle', string="Vehicle", readonly=True)

    @api.model
    def create(self, vals):
        """ Ensure vehicle_id is copied from sale order to invoice """
        if vals.get('invoice_origin'):
            sale_order = self.env['sale.order'].search([('name', '=', vals['invoice_origin'])], limit=1)
            if sale_order and sale_order.vehicle_id:
                vals['vehicle_id'] = sale_order.vehicle_id.id
        return super().create(vals)
