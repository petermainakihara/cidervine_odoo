from odoo import models, fields

class SaleReport(models.Model):
    _inherit = 'sale.report'

    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle', readonly=True)
    vehicle_category_id = fields.Many2one('fleet.vehicle.model.category', string='Vehicle Category', readonly=True)

    def _select(self):
        select_str = super()._select()
        select_str = select_str.replace(
            "s.project_id AS project_id",
            "s.project_id AS project_id, s.vehicle_id AS vehicle_id, s.vehicle_category_id AS vehicle_category_id"
        )
        select_str = select_str.replace(
            "NULL AS project_id",
            "NULL AS project_id, NULL AS vehicle_id, NULL AS vehicle_category_id", 1
        )
        return select_str

    def _group_by(self):
        group_by_str = super()._group_by()
        group_by_str += ", s.vehicle_id, s.vehicle_category_id"
        return group_by_str