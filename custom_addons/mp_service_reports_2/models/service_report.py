# -*- coding: utf-8 -*-

import logging
import csv
from io import StringIO
from datetime import datetime, timedelta

from odoo import models, fields, api
from odoo.http import request

_logger = logging.getLogger(__name__)


class ServiceReport(models.Model):
    _name = 'service.report'
    _description = 'Service Report'

    owner_id = fields.Many2one('res.partner', string="Owner", readonly=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string="Vehicle", readonly=True)
    visits = fields.Float(string="Visits", readonly=True)
    service_history_ids = fields.One2many('service.history', 'report_id', string="Service History")

    def action_populate_report(self):
        # This method is a simple wrapper to call the main logic.
        self._populate_service_report()

    @api.model
    def _populate_service_report(self):
        """
        Populate service reports and history in a highly optimized way
        using bulk creation and efficient in-memory data processing.
        This replaces the previous method that caused performance issues.
        """
        _logger.info("Starting optimized service report population...")

        sale_reports = self.env['sale.order'].search([('vehicle_id', '!=', False), ('vehicle_owner', '!=', False)])
        _logger.info(f"Found {len(sale_reports)} sale orders with vehicles to process.")

        if not sale_reports:
            self.search([]).unlink() # Clear old data even if there's nothing new
            _logger.info("No sale orders with vehicles found. Cleared old service reports.")
            return

        # Step 2: Aggregate vehicle data in memory (this is extremely fast).
        vehicle_visit_data = {}
        for sale in sale_reports:
            vehicle_id = sale.vehicle_id.id
            if vehicle_id not in vehicle_visit_data:
                vehicle_visit_data[vehicle_id] = {
                    'owner_id': sale.vehicle_owner.id,
                    'visits': 0,
                }
            vehicle_visit_data[vehicle_id]['visits'] += 1

        # Step 3: Prepare the values for the bulk creation of Service Reports.
        report_vals_list = []
        for vehicle_id, data in vehicle_visit_data.items():
            report_vals_list.append({
                'owner_id': data['owner_id'],
                'vehicle_id': vehicle_id,
                'visits': data['visits'],
            })

        self.search([]).unlink()
        
        if not report_vals_list:
            _logger.info("No valid vehicle data to create reports.")
            return

        new_reports = self.create(report_vals_list)
        _logger.info(f"Bulk created {len(new_reports)} service reports.")

        vehicle_to_report_map = {report.vehicle_id.id: report.id for report in new_reports}

        # Step 6: Prepare and bulk create Service History records.
        history_vals_list = []
        for sale in sale_reports:
            # Use our map to find the correct report_id instantly.
            report_id = vehicle_to_report_map.get(sale.vehicle_id.id)
            if report_id:
                history_vals_list.append({
                    'service_date': sale.write_date.date(),
                    'check_in_time': sale.check_in_time,
                    'check_out_time': None,  # Assuming check_out_time is not available
                    'odometer_reading': sale.odometer_reading,
                    'report_id': report_id,
                    'vehicle_id': sale.vehicle_id.id,
                    'owner_id': sale.vehicle_owner.id,
                    'sale_id': sale.id,
                })

        # Create all service history records in a SINGLE database query.
        if history_vals_list:
            self.env['service.history'].create(history_vals_list)
            _logger.info(f"Bulk created {len(history_vals_list)} service history records.")

        _logger.info("Service report population finished successfully.")

    def _create_dummy_service_history(self, report):
        # Create dummy service history for the report
        dummy_service_data = [
            {
                'service_date': datetime.today().date(),
                'check_in_time': datetime.now() - timedelta(days=1),
                'check_out_time': None,
                'odometer_reading': 12000.5,
            },
            {
                'service_date': datetime.today().date() - timedelta(days=7),
                'check_in_time': datetime.now() - timedelta(days=8),
                'check_out_time': None,
                'odometer_reading': 12100.0,
            },
        ]

        for data in dummy_service_data:
            self.env['service.history'].create({
                'service_date': data['service_date'],
                'check_in_time': data['check_in_time'],
                'check_out_time': data['check_out_time'],
                'odometer_reading': data['odometer_reading'],
                'report_id': report.id,
            })


    def generate_dummy_histories(self):
        # Method to generate dummy histories
        for record in self:
            self._create_dummy_service_history(record)
        return True

    def action_export_service_history(self):
        
        service_histories = self.mapped('service_history_ids')

        if not service_histories:
            return None 

        # Create a CSV file in memory
        csv_data = StringIO()
        csv_writer = csv.writer(csv_data)

        # Write headers
        csv_writer.writerow(['Service Date', 'Check-in Time', 'Check-out Time', 'Odometer Reading'])

        # Write data rows
        for history in service_histories:
            csv_writer.writerow([
                history.service_date,
                history.check_in_time,
                history.check_out_time,
                history.odometer_reading
            ])

        csv_data.seek(0)

        filename = f"service_history_report_{self.vehicle_id.name or 'unknown'}.csv"
        
        return request.make_response(
            csv_data.getvalue(),
            headers=[
                ('Content-Type', 'text/csv'),
                ('Content-Disposition', f'attachment; filename="{filename}"')
            ]
        )