from odoo import models, fields, api


class ServiceCategory(models.Model):
    _name = 'service.category'
    _description = 'Service Category'

    name = fields.Char(string='Category Name', required=True)
    description = fields.Text(string='Description')
    product_ids = fields.Many2many(
        'product.template',
        'service_category_product_rel',
        'category_id',
        'product_id',
        string="Products"
    )



class SaleOrder(models.Model):
    _inherit = 'sale.order'

    service_category_id = fields.Many2one(
        'service.category',
        string="Service Category",
    )

    service_type = fields.Selection(
        [('under_warranty', 'Under Warranty'),
         ('paid_service', 'Paid Service')],
        string="Service Type",
    )

    order_type = fields.Selection(
        [('workshop_order', 'Workshop Order'),
         ('sale_order', 'Sale Order')],
        string="Order Type",
    )


    @api.onchange('service_category_id')
    def _onchange_service_category(self):
        if self.service_category_id:
            # Fetch product variants for the selected service category
            products = self.service_category_id.product_ids.mapped('product_variant_ids')

            # Debug log with IDs and names
            product_details = [(product.id, product.display_name) for product in products]
            print(f"Products fetched for Service Category '{self.service_category_id.name}': {product_details}")

            # Clear existing order lines
            self.order_line = [(5, 0, 0)]

            # Populate order lines with product names
            self.order_line = [(0, 0, {
                'product_id': product.id,
                'product_uom_qty': 1,  # Default quantity
                'name': product.display_name,  # Pass the product name into the 'name' field
            }) for product in products]



