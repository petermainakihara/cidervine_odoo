from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Make sure to use a regular Boolean field instead of a private field
    checklist_populated = fields.Boolean(default=False)

    check_list_item_ids = fields.One2many(
        'sales.vehicle.check',
        'sale_order_id',
        string='Vehicle Check In'
    )
    service_advisor_remarks = fields.Text(string="Service advisor remarks")

    @api.onchange('vehicle_id')
    def _onchange_vehicle_id(self):
        """Populate checklist items when a vehicle is selected, and clear previous entries."""
        if not self.vehicle_id:
            return

        # Clear existing checklist items
        self.check_list_item_ids = False

        # Fetch all active checklist items
        active_checklist_item_ids = self.env['sales.checklist'].search([('active', '=', True)]).mapped('id')
        print(f"Fetched checklist item IDs for vehicle {self.vehicle_id.name}: {active_checklist_item_ids}")

        # Populate check_list_item_ids with the fetched checklist item IDs
        vehicle_checks = []
        for item_id in active_checklist_item_ids:
            vehicle_checks.append((0, 0, {'checklist_item_id': item_id}))

        self.check_list_item_ids = vehicle_checks


