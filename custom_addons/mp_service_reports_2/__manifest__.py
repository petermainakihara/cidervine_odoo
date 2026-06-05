{
    'name': 'Service Reports 2',
    'version': '2.0',
    'summary': 'Module to manage and display service reports',
    'category': 'Sales',
    'author': 'Mobipine',
    'website': 'https://mobipine.com',
    'depends': ['base', 'sale', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'views/service_report_menu.xml',
        'views/service_report_view.xml',
        'views/service_report_templates.xml',
        'views/service_history_report.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
