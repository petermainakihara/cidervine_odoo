from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    ujumbe_api_key = fields.Char(
        string='Ujumbe API Key',
        config_parameter='ujumbe_sms.api_key',
    )
    ujumbe_email = fields.Char(
        string='Ujumbe Account Email',
        config_parameter='ujumbe_sms.email',
    )
    ujumbe_sender_id = fields.Char(
        string='Sender ID',
        config_parameter='ujumbe_sms.sender_id',
        default='UjumbeSMS',
    )
    ujumbe_url = fields.Char(
        string='Ujumbe API URL',
        config_parameter='ujumbe_sms.url',
        default='https://ujumbesms.co.ke/api/messaging',
    )
