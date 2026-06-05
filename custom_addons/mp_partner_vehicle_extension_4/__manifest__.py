{
    'name': 'Partner Vehicle Extension 4',
    'version': '4.0',
    'summary': 'Adds vehicle information to contacts',
    'description': 'Extends the res.partner model to include vehicle information such as model, license plate, and color.',
    'author': 'emmanuel@mobipine',
    'depends': ['base', 'sale','fleet'],
    'data': [
        #'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'views/sale_order_views.xml',
        'views/fleet_vehicle_views.xml',
        #'views/fleet_vehicle_category_views.xml',
        #'views/sale_report_views.xml',
    ],
    'installable': True,
    'application': False,
}
