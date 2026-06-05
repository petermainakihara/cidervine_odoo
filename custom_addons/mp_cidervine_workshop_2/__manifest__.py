{
    'name': 'Workshop Smart Button ',
    'version': '1.0',
    'summary': 'Add Workshop smart button to Sales Order',
    'depends': ['sale_management','sale_stock','fleet','web_editor','hr_payroll'],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/work_shop_order_views.xml',
        'views/sale_order_create_invoice.xml',
        'views/workshop_checklist_views.xml',
        'views/workshop_order_report_template.xml',
        'views/account_move_views.xml',
        'views/report_invoice.xml',
        'views/reports_layout.xml',

    ],
    'assets': {
        'web.assets_backend': [

        ],
    },

    'installable': True,
    'application': False,
}
