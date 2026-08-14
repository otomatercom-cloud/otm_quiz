# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class OtmQuizScoreBand(models.Model):
    _name = 'otm.quiz.score.band'
    _description = 'Quiz Score Band'
    _order = 'quiz_id, min_percent'
    _rec_name = 'label'

    quiz_id = fields.Many2one('otm.quiz.quiz', string='Quiz', required=True, ondelete='cascade', index=True)
    min_percent = fields.Float(string='Min %', required=True)
    max_percent = fields.Float(string='Max %', required=True)
    label = fields.Char(string='Result Label', required=True, help='e.g. "10% Scholarship Earned!"')
    message = fields.Char(string='Message', default='Congratulations on your achievement')

    @api.constrains('min_percent', 'max_percent')
    def _check_range(self):
        for rec in self:
            if rec.min_percent > rec.max_percent:
                raise ValidationError('Min %% cannot be greater than Max %% for "%s".' % rec.label)
