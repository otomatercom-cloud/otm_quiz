# -*- coding: utf-8 -*-
import base64
import io

from odoo import fields, models
from odoo.exceptions import UserError


class OtmQuizQuestionImport(models.TransientModel):
    _name = 'otm.quiz.question.import'
    _description = 'Bulk Upload Quiz Questions'

    quiz_id = fields.Many2one('otm.quiz.quiz', string='Quiz', required=True)
    file = fields.Binary(string='Excel File', required=True,
                          help='Columns, in order: Question, Option A, Option B, Option C, Option D, Correct (A/B/C/D). '
                               'First row is treated as a header and skipped.')
    filename = fields.Char(string='Filename')

    def action_import(self):
        self.ensure_one()
        if not self.file:
            raise UserError('Please attach a file first.')
        try:
            import openpyxl
        except ImportError:
            raise UserError('The "openpyxl" Python package is required on the server to read Excel files.')

        wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(self.file)), data_only=True)
        sheet = wb.active

        created = 0
        errors = []
        rows = list(sheet.iter_rows(values_only=True))
        if rows and rows[0] and str(rows[0][0]).strip().lower() in ('question', 'questions'):
            rows = rows[1:]  # drop header row

        next_seq = (max(self.quiz_id.question_ids.mapped('sequence')) + 10) if self.quiz_id.question_ids else 10

        for i, row in enumerate(rows, start=2):
            if not row or not row[0]:
                continue
            try:
                question_text, opt_a, opt_b, opt_c, opt_d, correct = (row + (None,) * 6)[:6]
                if not all([question_text, opt_a, opt_b, opt_c, opt_d, correct]):
                    raise ValueError('missing one or more required columns')
                correct = str(correct).strip().upper()
                if correct not in ('A', 'B', 'C', 'D'):
                    raise ValueError('Correct Option must be A, B, C or D (got "%s")' % correct)

                self.env['otm.quiz.question'].create({
                    'quiz_id': self.quiz_id.id,
                    'sequence': next_seq,
                    'question_text': str(question_text).strip(),
                    'option_a': str(opt_a).strip(),
                    'option_b': str(opt_b).strip(),
                    'option_c': str(opt_c).strip(),
                    'option_d': str(opt_d).strip(),
                    'correct_option': correct,
                })
                next_seq += 10
                created += 1
            except Exception as e:
                errors.append('Row %d: %s' % (i, e))

        message = '%d question(s) imported.' % created
        if errors:
            message += '\n\nSkipped %d row(s):\n%s' % (len(errors), '\n'.join(errors[:20]))

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Question Import',
                'message': message,
                'type': 'success' if not errors else 'warning',
                'sticky': bool(errors),
            },
        }
