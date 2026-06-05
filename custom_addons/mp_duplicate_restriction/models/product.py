from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ProductProduct(models.Model):
    _inherit = 'product.product'

    _sql_constraints = [
        ('default_code_unique', 'UNIQUE(default_code)', 'The Internal Reference must be unique!'),
    ]

    @api.constrains('default_code')
    def _check_default_code_unique_no_space(self):
        for record in self:
            if not record.default_code:
                continue

            # Remove ALL whitespace (spaces, tabs, newlines) and convert to lowercase
            # This ensures 'RM 026', 'RM026', 'rm 026' are all treated as identical
            normalized_code = "".join(record.default_code.split()).lower()
            
            if not normalized_code:
                continue
                
            # Check database for any other record with the same normalized code
            # using Postgres regexp_replace to strip whitespace from stored codes too
            self.env.cr.execute("""
                SELECT id FROM product_product 
                WHERE lower(regexp_replace(default_code, '\s+', '', 'g')) = %s 
                AND id != %s
                LIMIT 1
            """, (normalized_code, record.id))
            
            if self.env.cr.fetchone():
                raise ValidationError(_("The Internal Reference '%s' already exists for another product!") % record.default_code)
