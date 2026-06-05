import json
import logging
import requests
from odoo import models

_logger = logging.getLogger(__name__)


class SmsSms(models.Model):
    _inherit = 'sms.sms'

    def _get_ujumbe_config(self):
        """Read Ujumbe credentials from system settings."""
        get = self.env['ir.config_parameter'].sudo().get_param
        return {
            'api_key':   get('ujumbe_sms.api_key', ''),
            'email':     get('ujumbe_sms.email', ''),
            'sender_id': get('ujumbe_sms.sender_id', 'UjumbeSMS'),
            'url':       get('ujumbe_sms.url', 'https://ujumbesms.co.ke/api/messaging'),
        }

    def _normalize_number(self, number):
        """Convert any Kenyan number format to 07XXXXXXXX for Ujumbe."""
        number = number.replace('+', '').replace(' ', '').strip()
        if number.startswith('254') and len(number) == 12:
            number = '0' + number[3:]
        elif number.startswith('7') and len(number) == 9:
            number = '0' + number
        return number

    def _send_to_ujumbe(self, messages):
        """Core method that sends messages to Ujumbe API."""
        config = self._get_ujumbe_config()

        if not config['api_key'] or not config['email']:
            _logger.error("Ujumbe SMS: API key or email not configured. Go to Settings → General Settings → Ujumbe SMS Integration.")
            return [{'res_id': m.get('res_id'), 'state': 'error_credit',
                     'failure_reason': 'Ujumbe credentials not configured'} for m in messages]

        headers = {
            'X-Authorization': config['api_key'],
            'email':           config['email'],
            'Content-Type':    'application/json',
            'Cache-Control':   'no-cache',
        }

        message_bags = []
        for msg in messages:
            number = self._normalize_number(str(msg.get('number', '')))
            text   = msg.get('content') or msg.get('message', '')
            res_id = msg.get('res_id')
            if number and text:
                _logger.info("Ujumbe SMS: Normalizing → %s", number)
                message_bags.append({
                    'res_id': res_id,
                    'bag': {
                        "message_bag": {
                            "numbers": number,
                            "message": text,
                            "sender":  config['sender_id'],
                        }
                    }
                })

        if not message_bags:
            _logger.warning("Ujumbe SMS: No valid messages to send.")
            return [{'res_id': m.get('res_id'), 'state': 'error_credit'} for m in messages]

        payload = {"data": [b['bag'] for b in message_bags]}

        try:
            _logger.info("Ujumbe SMS: Sending payload: %s", json.dumps(payload))
            response      = requests.post(config['url'], data=json.dumps(payload),
                                          headers=headers, timeout=15)
            response_data = response.json() if response.text else {}
            _logger.info("Ujumbe SMS: Response: %s", response.text)

            status     = response_data.get('status', {})
            is_success = status.get('type') == 'success'

            if is_success:
                _logger.info("Ujumbe SMS: %d message(s) sent successfully.", len(message_bags))
                return [{'res_id': b['res_id'], 'state': 'success'} for b in message_bags]
            else:
                error_desc = status.get('description', 'Unknown error from Ujumbe')
                _logger.error("Ujumbe SMS error: %s", error_desc)
                return [{'res_id': b['res_id'], 'state': 'error_credit',
                         'failure_reason': error_desc} for b in message_bags]

        except Exception as e:
            _logger.error("Ujumbe SMS: Exception: %s", str(e))
            return [{'res_id': b['res_id'], 'state': 'error_credit',
                     'failure_reason': str(e)} for b in message_bags]

    def _send(self, unlink_failed=False, unlink_sent=True, raise_exception=False, **kwargs):
        """Override single SMS sending (Contacts)."""
        messages = [{'res_id': sms.id, 'number': sms.number, 'content': sms.body}
                    for sms in self if sms.number and sms.body]
        results = self._send_to_ujumbe(messages)
        for result in results:
            sms = self.browse(result['res_id'])
            if result['state'] == 'success':
                sms.write({'state': 'sent'})
            else:
                sms.write({'state': 'error', 'failure_type': 'sms_server'})

    def _send_with_api(self, sms_api, unlink_failed=False, unlink_sent=True,
                       raise_exception=False, **kwargs):
        """Override bulk SMS sending (SMS Marketing)."""
        messages = [{'res_id': sms.id, 'number': sms.number, 'content': sms.body}
                    for sms in self if sms.number and sms.body]
        results = self._send_to_ujumbe(messages)
        for result in results:
            sms = self.browse(result['res_id'])
            if result['state'] == 'success':
                sms.write({'state': 'sent'})
            else:
                sms.write({'state': 'error', 'failure_type': 'sms_server'})
