from odoo import models, fields, api
from odoo.exceptions import ValidationError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    vehicle_id = fields.Many2one(
        'fleet.vehicle',
        string="Vehicle",
        domain="[('owner_id', '=', vehicle_owner)]",
    )
    vehicle_owner = fields.Many2one('res.partner', string='Vehicle Owner', default=lambda self: self.partner_id)
    """vehicle_category_id = fields.Many2one(
        'fleet.vehicle.model.category',
        string='Vehicle Category',
        related='vehicle_id.category_id', 
        store=True,
        readonly=True
    )"""


    check_in_time = fields.Datetime(string='Check In Time')
    check_out_time = fields.Datetime(string='Check Out Time')
    odometer_reading = fields.Float(string=' Current Odometer Reading')

#check on odometer reading
    @api.constrains('order_type','odometer_reading')
    def _check_odometer_reading(self):
        """
        This constraint ensures the odometer reading is a positive number.
        It runs every time the odometer_reading field is saved.
        """
        for record in self:
            if record.order_type == 'workshop_order' and not record.odometer_reading:
                raise ValidationError("Please enter Odometer Reading for this workshop order")
            # We check if the reading is zero or less
            #if record.odometer_reading <= 0:
                # If it is, we raise an error with a user-friendly message
                #raise ValidationError("The Odometer Reading must be entered and must be greater than zero.")

    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        """
        Triggered when the partner is changed.
        Sets the vehicle owner but does not handle vehicle fetching.
        """
        # Log the selected partner for debugging
        print(f"Selected Partner ID: {self.partner_id.id if self.partner_id else 'None'}")

        if self.partner_id:
            # Set vehicle_owner to match partner_id
            self.vehicle_owner = self.partner_id
            print(f"Vehicle Owner updated to: {self.vehicle_owner.name}")
        else:
            # Clear vehicle_owner if no partner is selected
            self.vehicle_owner = False
            print("No partner selected, clearing vehicle_owner.")

    @api.onchange('vehicle_owner')
    def _onchange_vehicle_owner(self):
        """
        Triggered when the vehicle owner is changed.
        Updates the vehicle list (domain) based on the owner.
        """
        print()
        if self.vehicle_owner:
            # Fetch vehicles associated with the selected vehicle owner
            vehicle_ids = self.vehicle_owner.vehicle_ids.mapped('id')
            print(f"Vehicle IDs for selected owner: {vehicle_ids}")

            # Set the domain for vehicle_id to only show vehicles for this owner
            domain = [('customer_id', '=', self.vehicle_owner.id)]
            # print(f"Setting domain for vehicle_id: {domain}")
            return {
                'domain': {'vehicle_id': domain}
            }
        else:
            # Clear the vehicle_id domain if no vehicle owner is selected
            print("No vehicle owner selected, clearing vehicle_id domain.")
            return {
                'domain': {'vehicle_id': []}
            }

    @api.onchange('vehicle_id')
    def _onchange_vehicle_id(self):
        # Get the partner ID from the selected vehicle
        owner_id = self.vehicle_id.owner_id.id if self.vehicle_id else None

        # Print the vehicle ID and corresponding partner ID
        print(f"Vehicle ID changed: {self.vehicle_id.id if self.vehicle_id else 'None'}")
        print(f"Corresponding Partner ID: {owner_id if owner_id else 'None'}")
