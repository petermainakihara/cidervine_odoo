from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Define the order_type field
    order_type = fields.Selection([
        ('sale_order', 'Sale Order'),
        ('workshop_order', 'Workshop Order'),
    ], string='Order Type', default='sale_order')

    vehicle_owner = fields.Many2one('res.partner', string='Vehicle Owner')  
    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle')  
    check_in_time = fields.Datetime(string='Check In Time')  

    @api.onchange('partner_id')
    def _onchange_partner_id_set_vehicle_owner(self):
        """Automatically set vehicle_owner when selecting a customer."""
        if self.partner_id:
            self.vehicle_owner = self.partner_id

    def action_open_workshop(self):
        
        workshop_order = self.env['workshop.order'].search([('sale_order_id', '=', self.id)], limit=1)

        if not workshop_order:
            
            workshop_order = self.env['workshop.order'].create({
                'sale_order_id': self.id,
                'vehicle_owner': self.vehicle_owner.id,
                'vehicle_id': self.vehicle_id.id,
                'check_in_time': self.check_in_time,
                'create_uid': self.env.uid,
                'create_date': fields.Datetime.now(),
            })

        # Open the workshop order form view
        return {
            'type': 'ir.actions.act_window',
            'name': 'Workshop Order',
            'view_mode': 'form',
            'res_model': 'workshop.order',
            'res_id': workshop_order.id,
            'target': 'current',
        }
