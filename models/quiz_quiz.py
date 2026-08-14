# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class OtmQuizQuiz(models.Model):
    _name = 'otm.quiz.quiz'
    _description = 'MCQ Quiz'
    _inherit = ['mail.thread']
    _order = 'name'

    name = fields.Char(string='Quiz Name', required=True, tracking=True)
    slug = fields.Char(string='Slug', required=True, copy=False, index=True, tracking=True,
                        help='Used in the public URL: /quiz/<slug>. Letters, numbers, dashes.')
    active = fields.Boolean(default=True)

    title = fields.Char(string='Display Title', required=True, help='Shown at the top of the quiz page.')
    subtitle = fields.Char(string='Subtitle', default='Your Scholarship Exam Results')
    logo = fields.Image(string='Logo', max_width=300, max_height=300)

    animation_enabled = fields.Boolean(string='Submit Animation', default=True,
                                        help='Play a celebration animation on the result screen after submit.')
    valid_days = fields.Integer(string='Result Valid For (days)', default=180)

    time_limit_minutes = fields.Integer(string='Time Limit (minutes)', default=0,
                                         help='Countdown shown once the quiz starts. 0 = no time limit '
                                              '(auto-submits whatever is answered when it hits zero).')
    start_date = fields.Datetime(string='Start Date', help='Quiz is not accessible before this. Leave blank for no restriction.')
    end_date = fields.Datetime(string='End Date', help='Quiz is not accessible after this. Leave blank for no restriction.')
    max_attempts = fields.Integer(string='Max Attempts per Phone', default=1,
                                   help='0 = unlimited attempts for the same phone number.')

    question_ids = fields.One2many('otm.quiz.question', 'quiz_id', string='Questions')
    question_count = fields.Integer(compute='_compute_counts', string='Questions')
    band_ids = fields.One2many('otm.quiz.score.band', 'quiz_id', string='Score Bands')
    attempt_ids = fields.One2many('otm.quiz.attempt', 'quiz_id', string='Attempts')
    attempt_count = fields.Integer(compute='_compute_counts', string='Attempts')
    public_url = fields.Char(compute='_compute_public_url', string='Public Link')

    _sql_constraints = [
        ('slug_unique', 'unique(slug)', 'A quiz with this slug already exists.'),
    ]

    @api.constrains('start_date', 'end_date')
    def _check_date_range(self):
        for rec in self:
            if rec.start_date and rec.end_date and rec.start_date > rec.end_date:
                raise ValidationError('End Date must be after Start Date for "%s".' % rec.name)

    @api.depends('slug')
    def _compute_public_url(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url', '')
        for rec in self:
            rec.public_url = '%s/quiz/%s' % (base_url, rec.slug or '')

    @api.depends('question_ids', 'attempt_ids')
    def _compute_counts(self):
        for rec in self:
            rec.question_count = len(rec.question_ids)
            rec.attempt_count = len(rec.attempt_ids)

    def get_band_for_percentage(self, percentage):
        self.ensure_one()
        band = self.band_ids.filtered(
            lambda b: b.min_percent <= percentage <= b.max_percent
        )[:1]
        return band

    def get_status(self):
        """'not_started' | 'closed' | 'open' — based on start_date/end_date
        against the current time. Both server-checked (controller) and
        surfaced to the front end for messaging."""
        self.ensure_one()
        now = fields.Datetime.now()
        if self.start_date and now < self.start_date:
            return 'not_started'
        if self.end_date and now > self.end_date:
            return 'closed'
        return 'open'

    def attempts_used_for_phone(self, phone):
        self.ensure_one()
        if not phone:
            return 0
        return self.env['otm.quiz.attempt'].sudo().search_count([
            ('quiz_id', '=', self.id),
            ('phone', '=', phone),
        ])
