# -*- coding: utf-8 -*-
from odoo import models, fields, tools

class CiderSalesAnalysisReport(models.Model):
    _name = 'cider.sales.analysis.report'
    _description = 'Cider Vine Sales Analysis Report'
    _auto = False
    _rec_name = 'order_name'

    # --- ALL FIELDS IN ONE MODEL ---
    # Line Level Info
    order_line_id = fields.Many2one('sale.order.line', readonly=True)
    order_name = fields.Char(string='Order #', readonly=True)
    order_date = fields.Date(string='Order Date', readonly=True)
    
    # Hierarchical Dimensions from your diagram
    company_id = fields.Many2one('res.company', string='Company', readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Location', readonly=True)
    sale_order_type = fields.Selection([('sale_order', 'Sale Order'), ('workshop_order', 'Workshop Order')], string='Order Type', readonly=True)
    revenue_type = fields.Selection([('parts', 'Repair Service (Parts)'), ('labour', 'Labour Service')], string='Service Type', readonly=True)
    vehicle_model_id = fields.Many2one('fleet.vehicle.model', string='Vehicle Model', readonly=True)
    vehicle_category_id = fields.Many2one('fleet.vehicle.model.category', string='Vehicle Category', readonly=True)

    product_category_id = fields.Many2one('product.category', string='Product Category', readonly=True)

    # Other useful dimensions
    partner_id = fields.Many2one('res.partner', string='Customer', readonly=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle', readonly=True)
    technician_id = fields.Many2one('hr.employee', string='Technician', readonly=True)
    product_id = fields.Many2one('product.product', string='Product', readonly=True)

    # Measures
    quantity = fields.Float(string='Quantity', readonly=True)
    price_subtotal = fields.Float(string='Subtotal', readonly=True)
    vehicle_count = fields.Integer(string='Vehicle Count', readonly=True) # Will be 1 or 0 per line

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    sol.id as id,
                    sol.id as order_line_id,
                    so.name as order_name,
                    so.date_order::date as order_date,
                    
                    -- Hierarchical Dimensions
                    so.company_id as company_id,
                    so.warehouse_id as warehouse_id,
                    so.order_type as sale_order_type,
                    -- CASE
                    --    WHEN pc.name ILIKE '%Labour%' OR pc.name ILIKE '%Service%'
                    --   THEN 'labour'
                    --    ELSE 'parts'
                    -- END as revenue_type,
                    -- CASE
                    --    WHEN pt.type = 'service' THEN 'labour'
                    --    ELSE 'parts'
                    -- END as revenue_type,
                    CASE
                        -- Here we extract the 'en_US' text before doing the ILIKE
                        WHEN pt.type = 'service' AND pt.name->>'en_US' ILIKE '%Repair%' THEN 'repairs'
                        WHEN pt.type = 'service' THEN 'labour'
                        ELSE 'parts'
                    END as revenue_type,
                    fv.category_id as vehicle_category_id,
                    fv.model_id as vehicle_model_id,
                    pt.categ_id as product_category_id,

                    -- Other Dimensions
                    so.partner_id as partner_id,
                    so.vehicle_id as vehicle_id,
                    wo.technician_id as technician_id,
                    sol.product_id as product_id,
                    
                    -- Measures
                    sol.product_uom_qty as quantity,
                    sol.price_subtotal as price_subtotal,
                    -- Use a window function to count a vehicle only once per order
                    CASE WHEN ROW_NUMBER() OVER(PARTITION BY so.id, so.vehicle_id) = 1 THEN 1 ELSE 0 END as vehicle_count

                FROM
                    sale_order_line sol
                    JOIN sale_order so ON (sol.order_id = so.id)
                    LEFT JOIN workshop_order wo ON (so.id = wo.sale_order_id)
                    LEFT JOIN fleet_vehicle fv ON (so.vehicle_id = fv.id)
                    LEFT JOIN product_product pp ON (sol.product_id = pp.id)
                    LEFT JOIN product_template pt ON (pp.product_tmpl_id = pt.id)
                    LEFT JOIN product_category pc ON (pt.categ_id = pc.id)
                WHERE
                    sol.display_type IS NULL AND so.state IN ('sale', 'done')
            )
        """)
