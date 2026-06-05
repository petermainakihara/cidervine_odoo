from odoo import api, fields, models, SUPERUSER_ID, _
from odoo.exceptions import ValidationError

class PartnerVehicle(models.Model):
    _name = 'partner.vehicle'
    _description = 'Partner Vehicle'

    # Relationship to the partner (customer)
    customer_id = fields.Many2one('res.partner', string='Customer',ondelete='cascade')

    # Link to the fleet vehicle model
    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle', required=True)

    # Display the license plate in the related vehicle model
    license_plate = fields.Char(related='vehicle_id.license_plate', string='License Plate',readonly=True)

    #You can also add a name field here if needed to display the customer's vehicles clearly
    name = fields.Char(compute="_compute_vehicle_name", store=True)

    # Compute name based on the license plate (or any other attribute you prefer)
    @api.depends('vehicle_id.license_plate')
    def _compute_vehicle_name(self):
        for record in self:
            record.name = record.vehicle_id.license_plate

    @property
    def _rec_names_search(self):
        # Specify the fields to be searched in the dropdown
        return ['license_plate']
    

    
    


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    # Associate a customer with the vehicle
    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        tracking=True,
        help='Associate a customer with this vehicle',
        copy=False,
        check_company=True
    )

    # Associate an owner with the vehicle
    owner_id = fields.Many2one(
        'res.partner',
        string='Owner',
        tracking=True,
        help='Associate an owner with this vehicle',
        required=True,
        copy=False,
        check_company=True
    )

    section = fields.Char(string="Section")

    license_plate = fields.Char(
        string='License Plate',
        required=True,
        copy=False,
        help="Unique license plate for the vehicle.",
    )

    _sql_constraints = [
        ('name_unique_constraint', 'UNIQUE(name)', 'A vehicle with this License Plate already exists. Please use a unique one.')
    ]

    @api.constrains('license_plate')
    def _check_license_plate(self):
        """
        This Python constraint provides a better user experience and cleans the data
        before the SQL constraint is even checked. It's a best-practice combination.
        """
        for vehicle in self:
            if vehicle.license_plate:
                # Normalize the license plate: uppercase and remove spaces
                normalized_plate = "".join(vehicle.license_plate.upper().split())
                
                # Check for other vehicles with the same normalized plate
                existing = self.search([
                    ('id', '!=', vehicle.id),
                    ('license_plate', '=ilike', normalized_plate)
                ])
                if existing:
                    raise ValidationError(f"A vehicle with license plate '{vehicle.license_plate}' already exists. Please use a unique license plate.")
                
                # Optional: Update the field with the cleaned value
                if vehicle.license_plate != normalized_plate:
                    vehicle.license_plate = normalized_plate


class ResPartner(models.Model):
    _inherit = 'res.partner'

    vehicle_ids = fields.One2many('fleet.vehicle', 'customer_id', string='Vehicles')