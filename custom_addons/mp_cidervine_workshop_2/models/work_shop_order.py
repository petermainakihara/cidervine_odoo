from odoo import models, fields, api
from datetime import datetime
from odoo.exceptions import UserError

class WorkshopOrder(models.Model):
    _name = 'workshop.order'
    _description = 'Workshop Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    sale_order_id = fields.Many2one('sale.order', string="Related Sale Order")
    vehicle_owner = fields.Many2one('res.partner', string="Vehicle Owner", required=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string="Vehicle", required=True)
    mechanic_id = fields.Many2one('hr.employee', string="Service Advisor",tracking=True)
    technician_ids = fields.Many2many('hr.employee', 'workshop_order_hr_employee_rel', 'order_id', 'employee_id', string="Technicians",tracking=True)
    technician_id = fields.Many2one('hr.employee',string="Techician",tracking=True, domain="[('department_id.name', 'ilike', 'Workshop')]")
    check_in_time = fields.Datetime(string="Check-In Time",required=True,default=fields.Datetime.now,tracking=True)
    check_out_time = fields.Datetime(string="Check-Out Time")
    final_odometer_reading = fields.Float(string="Final Odometer Reading")
    dispatch_date = fields.Datetime(string="Dispatch Date")
    service_start_time = fields.Datetime(string="Service Start Time")
    service_end_time = fields.Datetime(string="Service End Time")
    mechanic_remarks = fields.Html(string="Technician Remarks")
    dispatch_service_advisor_remarks = fields.Html(string="Service Advisor Remarks")
    total_elapsed_time = fields.Float(string="Total Elapsed Time (s)", default=0.0)
    current_start_time = fields.Datetime(string="Current Service Start Time", readonly=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('paused', 'Paused'),
        ('delivered', 'Delivered')
    ], default='draft', string="Status", tracking=True)
    today_date = fields.Char(string="Today's Date", default=lambda self: datetime.today().strftime('%b %d, %Y'), readonly=True)
    elapsed_time = fields.Char(string="Elapsed Time", compute='_compute_elapsed_time', readonly=True, store=True)
    formatted_check_in_time = fields.Char(string="Formatted Check-In Time", compute="_compute_formatted_check_in_time", readonly=True)
    formatted_check_out_time = fields.Char(string="Formatted Check-Out Time", compute="_compute_formatted_check_out_time", readonly=True)
    dispatch_checklist_item_ids = fields.One2many('workshop.checklist.item', 'dispatch_order_id', string='Vehicle Dispatch Checklist',auto_join=True)
    show_delivery_button = fields.Boolean(compute='_compute_show_delivery_button', store=True)
    order_line_ids = fields.One2many('workshop.order.line', 'workshop_order_id', string='Service Items', copy=True,)
    sale_id = fields.Many2one('sale.order', string="Sale", ondelete='set null')

    @api.model
    def create(self, vals):
        new_record = super(WorkshopOrder, self).create(vals)
        if new_record.sale_order_id and not new_record.dispatch_checklist_item_ids and hasattr(new_record.sale_order_id, 'check_list_item_ids'):
            vehicle_check_items = new_record.sale_order_id.check_list_item_ids
            dispatch_items = []
            for item in vehicle_check_items:
                if item.checklist_item_id:
                    dispatch_items.append((0, 0, {
                        'checklist_item_id': item.checklist_item_id.id,
                        'is_available': item.is_available,
                        'narration': item.narration,
                    }))
            if dispatch_items:
                new_record.dispatch_checklist_item_ids = dispatch_items
        return new_record

    # Your V17 methods for the buttons and timer logic
    def start_service(self):
        now = fields.Datetime.now()
        self.write({
            'service_start_time': now,
            'current_start_time': now,
            'state': 'in_progress'
        })

        self.message_post(body="Service is now In Progress.")

    def pause_service(self):
        if self.state != 'in_progress' or not self.current_start_time:
            raise UserError("Service is not active to be paused.")
        now = fields.Datetime.now()
        elapsed = (fields.Datetime.from_string(now) - fields.Datetime.from_string(self.current_start_time)).total_seconds()
        self.total_elapsed_time += elapsed
        self.write({
            'current_start_time': False,
            'state': 'paused'
        })

        self.message_post(body="Service is Paused.")

    def resume_service(self):
        if self.state != 'paused':
            raise UserError("Service is not paused.")
        now = fields.Datetime.now()
        self.write({
            'current_start_time': now,
            'state': 'in_progress'
        })

        self.message_post(body="Service is now resumed")

    def end_service(self):
        now = fields.Datetime.now()
        if self.state == 'in_progress' and self.current_start_time:
            elapsed = (fields.Datetime.from_string(now) - fields.Datetime.from_string(self.current_start_time)).total_seconds()
            self.total_elapsed_time += elapsed
        self.write({
            'service_end_time': now,
            'check_out_time': now,
            'current_start_time': False,
            'state': 'delivered'
        })
        if self.sale_order_id:
            self.sale_order_id.write({'check_out_time': now})

        self.message_post(body="Service ended, dispatching vehicle.")

    def dispatch_service(self):
        self.write({'dispatch_date': fields.Datetime.now()})

        self.message_post(body="Disptached successfully")

    def action_view_report(self):
        return self.env.ref("mp_cidervine_workshop_2.action_report_workshop_order_detail").report_action(self) # Make sure this report name is correct in V18

    @api.depends('total_elapsed_time', 'current_start_time', 'state')
    def _compute_elapsed_time(self):
        for record in self:
            running = 0
            if record.state == 'in_progress' and record.current_start_time:
                running = (fields.Datetime.from_string(fields.Datetime.now()) - fields.Datetime.from_string(record.current_start_time)).total_seconds()
            total_seconds = record.total_elapsed_time + running
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            record.elapsed_time = f"{int(hours)}h {int(minutes)}m {int(seconds)}s"

    def _format_datetime(self, dt):
        return dt.strftime('%b %d, %Y, %I:%M %p') if dt else ""

    @api.depends('check_in_time')
    def _compute_formatted_check_in_time(self):
        for record in self:
            record.formatted_check_in_time = self._format_datetime(record.check_in_time)

    @api.depends('check_out_time')
    def _compute_formatted_check_out_time(self):
        for record in self:
            record.formatted_check_out_time = self._format_datetime(record.check_out_time)

    @api.depends('dispatch_date')
    def _compute_show_delivery_button(self):
        for record in self:
            record.show_delivery_button = bool(record.dispatch_date)

    def action_open_delivery(self):
        if self.sale_order_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Delivery Orders',
                'view_mode': 'tree,form',
                'res_model': 'stock.picking',
                'domain': [('origin', '=', self.sale_order_id.name)],
                'target': 'current',
            }
        return False

    def action_create_invoice_from_sale(self):
        if not self.sale_order_id:
            raise UserError("No related Sale Order found to create an invoice.")
        
        # In Odoo 18, _create_invoices is a bit different. This is a safer way to call it.
        invoice_wizard = self.env['sale.advance.payment.inv'].with_context({
            'active_model': 'sale.order',
            'active_ids': self.sale_order_id.ids,
            'active_id': self.sale_order_id.id,
        }).create({
            'advance_payment_method': 'delivered', # 'delivered' means regular invoice
        })
        invoice_wizard.create_invoices()
        
        # Find the newly created invoice
        invoice = self.sale_order_id.invoice_ids.filtered(lambda inv: inv.state == 'draft')[:1]
        
        if not invoice:
            raise UserError("Invoice creation failed. Check the Sale Order's status and invoicing policy.")
            
        return {
            'type': 'ir.actions.act_window',
            'name': 'Customer Invoice',
            'view_mode': 'form',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'target': 'current',
        }