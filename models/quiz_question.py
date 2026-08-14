# -*- coding: utf-8 -*-
from odoo import fields, models


class OtmQuizQuestion(models.Model):
    _name = 'otm.quiz.question'
    _description = 'Quiz Question'
    _order = 'quiz_id, sequence, id'

    quiz_id = fields.Many2one('otm.quiz.quiz', string='Quiz', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    question_text = fields.Text(string='Question', required=True)
    option_a = fields.Char(string='Option A', required=True)
    option_b = fields.Char(string='Option B', required=True)
    option_c = fields.Char(string='Option C', required=True)
    option_d = fields.Char(string='Option D', required=True)
    correct_option = fields.Selection([
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ], string='Correct Option', required=True)
