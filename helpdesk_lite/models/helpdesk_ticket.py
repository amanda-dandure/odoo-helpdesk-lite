from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class HelpdeskTicket(models.Model):
    _name = 'helpdesk.ticket'
    _description = 'Helpdesk Ticket'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, id desc'

    PRIORITY = [
        ('0', 'Low'),
        ('1', 'Medium'),
        ('2', 'High'),
        ('3', 'Critical'),
    ]

    name = fields.Char(string='Subject', required=True, tracking=True)
    number = fields.Char(
        string='Ticket Number',
        readonly=True,
        copy=False,
        default='New',
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        tracking=True,
    )
    user_id = fields.Many2one(
        'res.users',
        string='Assigned To',
        default=lambda self: self.env.user,
        tracking=True,
    )
    stage_id = fields.Many2one(
        'helpdesk.stage',
        string='Stage',
        ondelete='restrict',
        tracking=True,
        group_expand='_read_group_stage_ids',
        default=lambda self: self._default_stage(),
    )
    priority = fields.Selection(PRIORITY, default='0', tracking=True)
    tag_ids = fields.Many2many('helpdesk.tag', string='Tags')
    description = fields.Html(string='Description')
    resolution = fields.Text(string='Resolution Notes', readonly=True)
    deadline = fields.Datetime(string='SLA Deadline', tracking=True)
    closed_date = fields.Datetime(string='Closed On', readonly=True)
    active = fields.Boolean(default=True)

    is_overdue = fields.Boolean(compute='_compute_is_overdue', store=False)
    days_open = fields.Integer(compute='_compute_days_open', string='Days Open', store=False)
    is_closed = fields.Boolean(related='stage_id.is_closed', store=True, readonly=True)

    def _default_stage(self):
        return self.env['helpdesk.stage'].search([], order='sequence asc', limit=1)

    @api.model
    def _read_group_stage_ids(self, stages, domain):
        return self.env['helpdesk.stage'].search([])

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('number', 'New') == 'New':
                vals['number'] = self.env['ir.sequence'].next_by_code('helpdesk.ticket') or 'New'
        return super().create(vals_list)

    @api.depends('deadline')
    def _compute_is_overdue(self):
        now = datetime.now()
        for ticket in self:
            ticket.is_overdue = bool(
                ticket.deadline and not ticket.is_closed and ticket.deadline < now
            )

    @api.depends('create_date', 'closed_date')
    def _compute_days_open(self):
        now = datetime.now()
        for ticket in self:
            end = ticket.closed_date or now
            if ticket.create_date:
                delta = end - ticket.create_date.replace(tzinfo=None)
                ticket.days_open = delta.days
            else:
                ticket.days_open = 0

    def action_close(self):
        self.ensure_one()
        if self.stage_id.is_closed:
            raise UserError(_('This ticket is already closed.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Close Ticket'),
            'res_model': 'ticket.close.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_ticket_id': self.id},
        }

    def action_reopen(self):
        self.ensure_one()
        open_stage = self.env['helpdesk.stage'].search(
            [('is_closed', '=', False)], order='sequence asc', limit=1
        )
        self.write({
            'stage_id': open_stage.id,
            'closed_date': False,
            'resolution': False,
        })
