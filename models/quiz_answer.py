# -*- coding: utf-8 -*-
from odoo import fields, models


class OtmQuizAnswer(models.Model):
    _name = 'otm.quiz.answer'
    _description = 'Quiz Attempt Answer'
    _order = 'attempt_id, question_id'

    attempt_id = fields.Many2one('otm.quiz.attempt', string='Attempt', required=True, ondelete='cascade', index=True)
    question_id = fields.Many2one('otm.quiz.question', string='Question', required=True, ondelete='cascade')
    selected_option = fields.Selection([
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ], string='Selected')
    is_correct = fields.Boolean(string='Correct')
