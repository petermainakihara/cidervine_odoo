from odoo import models, fields, api
from datetime import datetime
class ServiceHistory(models.Model):
    _name = 'service.history'
    _description = 'Service History'

    service_date = fields.Date(string="Service Date", required=True)
    check_in_time = fields.Datetime(string="Check-in Time")
    check_out_time = fields.Datetime(string="Check-out Time")
    odometer_reading = fields.Float(string="Odometer Reading (Check-in)")
    report_id = fields.Many2one('service.report', string="Service Report", ondelete='cascade')
    today_date = datetime.today().strftime('%d/%m/%Y'),

    # Adding vehicle_id and owner_id fields to the service history
    vehicle_id = fields.Many2one('fleet.vehicle', string="Vehicle", ondelete='set null')
    owner_id = fields.Many2one('res.partner', string="Owner", ondelete='set null')
    sale_id = fields.Many2one('sale.order', string="Sale", ondelete='set null')

    def action_view_service_history_report(self):
        self.ensure_one()
        return self.env.ref('mp_service_reports_2.action_report_service_history_detail').report_action(self)
