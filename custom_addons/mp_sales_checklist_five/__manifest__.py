{
    'name': 'Sales Checklist',
    'version': '2.0',
    'category': 'Sales',
    'summary': 'Configuration for Sales Checklist',
    'description': 'Manage sales checklists for orders.',
    'author': 'Emmanuel Shisoka',
    'website': 'https://shisoka.xyz',
    'depends': ['base', 'sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/sales_checklist_views.xml',
        'views/sale_order_vehicle_check.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
