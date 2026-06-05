{
    'name': 'Service Categories 2',
    'version': '2.0',
    'summary': 'Manage Service Categories in Sales',
    'description': """
        This module allows managing Service Categories, which can be linked to Sales Orders.
    """,
    'author': 'Emmanuel Shisoka',
    'depends': ['sale'],
    'data': [
        'views/service_category_views.xml',
        'views/product_service_category.xml',
        'views/sale_order_form_view.xml',
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
