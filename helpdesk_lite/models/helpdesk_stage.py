from odoo import fields, models


class HelpdeskStage(models.Model):
    _name = 'helpdesk.stage'
    _description = 'Helpdesk Stage'
    _order = 'sequence, id'

    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    fold = fields.Boolean(
        string='Folded in Kanban',
        help='Fold this stage in the kanban view when there are no tickets in it.',
    )
    is_closed = fields.Boolean(
        string='Closing Stage',
        help='Tickets in this stage are considered resolved.',
    )
    ticket_count = fields.Integer(compute='_compute_ticket_count', string='Tickets')

    def _compute_ticket_count(self):
        data = self.env['helpdesk.ticket'].read_group(
            [('stage_id', 'in', self.ids)],
            ['stage_id'],
            ['stage_id'],
        )
        counts = {row['stage_id'][0]: row['stage_id_count'] for row in data}
        for stage in self:
            stage.ticket_count = counts.get(stage.id, 0)
