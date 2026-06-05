# -*- coding: utf-8 -*-
from odoo import models, fields, tools

class WorkshopProductAnalysisReport(models.Model):
    _name = 'workshop.product.analysis.report'
    _description = 'Workshop Product & Category Analysis'
    _auto = False
    _rec_name = 'order_name'
    _order = 'order_date desc, order_name desc'

    # --- UPDATED: Replaced location_id with warehouse_id ---
    warehouse_id = fields.Many2one('stock.warehouse', string='Location', readonly=True)

    # --- Other fields remain the same ---
    order_line_id = fields.Many2one('sale.order.line', readonly=True)
    order_name = fields.Char(string='Order name', readonly=True)
    order_date = fields.Date(string='Order Date', readonly=True)
    sale_order_type = fields.Selection([('sale_order', 'Sale Order'), ('workshop_order', 'Workshop Order')], string='Order Type', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Customer', readonly=True)
    product_id = fields.Many2one('product.product', string='Product / Service', readonly=True)
    quantity = fields.Float(string='Quantity', readonly=True)
    price_subtotal = fields.Float(string='Subtotal', readonly=True)
    product_category_id = fields.Many2one('product.category', string='Product Category', readonly=True)
    product_subcategory_id = fields.Many2one('product.category', string='Product Subcategory', readonly=True)
    product_tag_id = fields.Many2one('product.tag', string='Product Tag', readonly=True)
    customer_segment_id = fields.Many2one('partner.category', string='Customer Segment', readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                WITH product_tags AS (
                    SELECT DISTINCT ON (rel.product_template_id)
                        rel.product_template_id, pt.id AS tag_id
                    FROM product_tag_product_template_rel rel
                    JOIN product_tag pt ON rel.product_tag_id = pt.id
                )
                SELECT
                    sol.id as id,
                    sol.id as order_line_id,
                    so.name as order_name,
                    so.date_order::date as order_date,

                    -- --- UPDATED: Selecting warehouse_id instead of team_id ---
                    so.warehouse_id as warehouse_id,

                    so.order_type as sale_order_type,
                    so.partner_id as partner_id,
                    rp.partner_category_id as customer_segment_id,
                    sol.product_id as product_id,
                    sol.product_uom_qty as quantity,
                    sol.price_subtotal as price_subtotal,
                    pc.parent_id as product_subcategory_id,
                    pt.categ_id as product_category_id,
                    tags.tag_id as product_tag_id
                FROM
                    sale_order_line sol
                    LEFT JOIN sale_order so ON (sol.order_id = so.id)
                    LEFT JOIN res_partner rp ON (so.partner_id = rp.id)
                    LEFT JOIN product_product pp ON (sol.product_id = pp.id)
                    LEFT JOIN product_template pt ON (pp.product_tmpl_id = pt.id)
                    LEFT JOIN product_category pc ON (pt.categ_id = pc.id)
                    LEFT JOIN product_tags tags ON (pt.id = tags.product_template_id)
                WHERE
                    so.state IN ('sale', 'done') AND sol.product_id IS NOT NULL
            )
        """)