# -*- coding: utf-8 -*-
from odoo import models, fields, tools

class WorkshopVehicleAnalysisReport(models.Model):
    _name = 'workshop.vehicle.analysis.report'
    _description = 'Workshop Vehicle & Revenue Analysis'
    _auto = False
    _rec_name = 'order_name'

    # --- UPDATED: Replaced location_id with warehouse_id ---
    warehouse_id = fields.Many2one('stock.warehouse', string='Location', readonly=True)

    # --- Other fields remain the same ---
    order_id = fields.Many2one('sale.order', readonly=True)
    order_name = fields.Char(string='Order #', readonly=True)
    order_date = fields.Date(string='Order Date', readonly=True)
    sale_order_type = fields.Selection([('sale_order', 'Sale Order'), ('workshop_order', 'Workshop Order')], string='Order Type', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Customer', readonly=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle', readonly=True)
    vehicle_category_id = fields.Many2one('fleet.vehicle.model.category', string='Vehicle Category', readonly=True)
    technician_id = fields.Many2one('hr.employee', string='Technician', readonly=True)
    order_state = fields.Selection([('sale', 'Sales Order'), ('done', 'Locked'), ('cancel', 'Cancelled')], string='Status', readonly=True)
    total_parts_revenue = fields.Float(string='Parts Revenue', readonly=True)
    total_labour_revenue = fields.Float(string='Labour Revenue', readonly=True)
    total_revenue = fields.Float(string='Total Revenue', readonly=True)
    vehicle_count = fields.Integer(string='Vehicle Count', readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    so.id as id,
                    so.id as order_id,
                    so.name as order_name,
                    so.date_order::date as order_date,
                    
                    -- --- UPDATED: Selecting warehouse_id instead of team_id ---
                    so.warehouse_id as warehouse_id,
                    
                    so.order_type as sale_order_type,
                    so.partner_id as partner_id,
                    so.vehicle_id as vehicle_id,
                    fv.category_id as vehicle_category_id,
                    wo.technician_id as technician_id,
                    so.state as order_state,
                    SUM(CASE
                        WHEN pc.name ILIKE '%Labour%' OR pc.name ILIKE '%Service%'
                        THEN sol.price_subtotal ELSE 0
                    END) as total_labour_revenue,
                    SUM(CASE
                        WHEN pc.name NOT ILIKE '%Labour%' AND pc.name NOT ILIKE '%Service%'
                        THEN sol.price_subtotal ELSE 0
                    END) as total_parts_revenue,
                    SUM(sol.price_subtotal) as total_revenue,
                    CASE WHEN so.vehicle_id IS NOT NULL THEN 1 ELSE 0 END as vehicle_count
                FROM
                    sale_order so
                    LEFT JOIN sale_order_line sol ON (so.id = sol.order_id)
                    LEFT JOIN workshop_order wo ON (so.id = wo.sale_order_id)
                    LEFT JOIN fleet_vehicle fv ON (so.vehicle_id = fv.id)
                    LEFT JOIN product_product pp ON (sol.product_id = pp.id)
                    LEFT JOIN product_template pt ON (pp.product_tmpl_id = pt.id)
                    LEFT JOIN product_category pc ON (pt.categ_id = pc.id)
                WHERE
                    so.state IN ('sale', 'done', 'cancel')
                GROUP BY
                    so.id, fv.category_id, wo.technician_id
            )
        """)
