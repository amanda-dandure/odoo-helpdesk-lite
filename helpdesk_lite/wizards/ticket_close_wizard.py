from datetime import datetime

from odoo import _, fields, models
from odoo.exceptions import UserError


class TicketCloseWizard(models.TransientModel):
    _name = 'ticket.close.wizard'
    _description = 'Close Ticket Wizard'

    ticket_id = fields.Many2one('helpdesk.ticket', required=True, readonly=True)
    resolution = fields.Text(string='Resolution Notes', required=True)

    def action_confirm_close(self):
        self.ensure_one()
        closed_stage = self.env['helpdesk.stage'].search(
            [('is_closed', '=', True)], order='sequence asc', limit=1
        )
        if not closed_stage:
            raise UserError(_(
                'No closing stage found. Please configure a stage marked as "Closing Stage".'
            ))
        self.ticket_id.write({
            'stage_id': closed_stage.id,
            'resolution': self.resolution,
            'closed_date': datetime.now(),
        })
        self.ticket_id.message_post(
            body=_('Ticket closed. Resolution: %s', self.resolution),
            message_type='comment',
            subtype_xmlid='mail.mt_note',
        )
        return {'type': 'ir.actions.act_window_close'}
