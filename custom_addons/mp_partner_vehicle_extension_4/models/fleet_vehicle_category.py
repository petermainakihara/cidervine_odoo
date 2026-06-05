from odoo import models, fields

class FleetVehicleCategory(models.Model):
    _name = 'fleet.vehicle.category'
    _description = 'Vehicle Category'
    _order = 'name'

    name = fields.Char(string='Category Name', required=True)
    description = fields.Text(string='Description')