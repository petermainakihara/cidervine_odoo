{
    'name': 'Cidervine Reports',
    'version': '1.0',
    'summary': 'Cidervine Reports',
    'description': """
        Provides detailed, filterable, and groupable reports for workshop operations, including:
        - Workshop Order analysis by SKU
        - Sales analysis by Vehicle, Vehicle Category, Technician, and more.
    """,
    'author': 'Your Name',
    'category': 'Reporting',
    'depends': [
        'sale',
        'account',
        'fleet',
        'mp_service_reports_2',
        'mp_partner_vehicle_extension_4',
        'service_category_2',
        'mp_cidervine_workshop_2', # Assumed name of your main workshop module
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/workshop_vehicle_analysis_views.xml', # New
        'views/workshop_product_analysis_views.xml', # Renamed
        'views/sales_analysis_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}