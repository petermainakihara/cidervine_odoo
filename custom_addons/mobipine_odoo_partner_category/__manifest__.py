{
    'name': "Mobipine Partner Categories",

    'summary': """
        Adds multiple structured category fields to Partners (Contacts).""",

    'description': """
        This module enhances the Odoo Contacts app by adding several new, distinct categorization models:
        - Partner Category
        - Trade Category
        - Outlet Type
        - County
        - Sub-County

        These can be managed from the Contacts configuration menu and assigned to individual partners.
    """,

    'author': "Mobipine Limited",
    'website': "https://www.yourcompany.com",

    'category': 'Sales/CRM',
    'version': '1.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'contacts'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'data/county_data.xml',
        'views/partner_category_views.xml',
        'views/res_partner_views.xml',
    ],
    'installable': True,
    'application': True,
}