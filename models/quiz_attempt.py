# -*- coding: utf-8 -*-
import logging

from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class OtmQuizAttempt(models.Model):
    _name = 'otm.quiz.attempt'
    _description = 'Quiz Attempt'
    _order = 'create_date desc'
    _rec_name = 'registration_no'

    quiz_id = fields.Many2one('otm.quiz.quiz', string='Quiz', required=True, ondelete='cascade', index=True)
    registration_no = fields.Char(string='Registration ID', required=True, copy=False, readonly=True,
                                   default=lambda self: self.env['ir.sequence'].next_by_code('otm.quiz.attempt'))

    student_name = fields.Char(string='Name', required=True)
    phone = fields.Char(string='Phone Number', required=True, index=True)
    place = fields.Char(string='Place')
    email = fields.Char(string='Email')

    score = fields.Integer(string='Score')
    total = fields.Integer(string='Total Questions')
    percentage = fields.Float(string='Percentage')
    band_id = fields.Many2one('otm.quiz.score.band', string='Result Band', readonly=True)
    valid_until = fields.Date(string='Valid Until')

    answer_ids = fields.One2many('otm.quiz.answer', 'attempt_id', string='Answers')
    lead_id = fields.Many2one('leads.logic', string='Linked Lead', copy=False, readonly=True)

    @api.model
    def submit(self, quiz, student_name, phone, place, email, answers):
        """answers: dict of {question_id (int): selected_option ('A'/'B'/'C'/'D')}.
        Scores against the quiz's questions, matches a score band, records
        the attempt, and syncs a lead. Returns the created attempt."""
        questions = quiz.question_ids
        total = len(questions)
        score = 0
        answer_vals = []
        for q in questions:
            selected = answers.get(str(q.id)) or answers.get(q.id)
            is_correct = bool(selected) and selected == q.correct_option
            if is_correct:
                score += 1
            answer_vals.append((0, 0, {
                'question_id': q.id,
                'selected_option': selected or False,
                'is_correct': is_correct,
            }))

        percentage = (score / total * 100.0) if total else 0.0
        band = quiz.get_band_for_percentage(percentage)
        valid_until = fields.Date.add(fields.Date.today(), days=quiz.valid_days or 180)

        attempt = self.create({
            'quiz_id': quiz.id,
            'student_name': student_name,
            'phone': phone,
            'place': place,
            'email': email,
            'score': score,
            'total': total,
            'percentage': percentage,
            'band_id': band.id if band else False,
            'valid_until': valid_until,
            'answer_ids': answer_vals,
        })
        attempt._sync_to_custom_leads()
        return attempt

    # ── Custom Leads sync (same pattern as otm_kit_access) ──────────────

    def _custom_leads_available(self):
        return 'leads.logic' in self.env and 'leads.sources' in self.env

    def _get_or_create_quiz_source(self):
        self.ensure_one()
        Source = self.env['leads.sources'].sudo()
        source_name = 'Quiz - %s' % (self.quiz_id.name or 'Quiz')
        source = Source.search([('name', '=', source_name)], limit=1)
        if not source:
            source = Source.create({'name': source_name, 'digital_lead': True, 'source': 'inbound_source'})
        return source

    def _sync_to_custom_leads(self):
        if not self._custom_leads_available():
            return
        Lead = self.env['leads.logic'].sudo()
        for record in self:
            if record.lead_id:
                continue
            try:
                last10 = (record.phone or '')[-10:]
                existing_lead = Lead.search([('phone_number', 'like', last10)], limit=1) if last10 else False
                if existing_lead:
                    record.lead_id = existing_lead.id
                    continue
                source = record._get_or_create_quiz_source()
                place_note = (' (Place: %s)' % record.place) if record.place else ''
                lead = Lead.create({
                    'name': record.student_name,
                    'phone_number': record.phone,
                    'leads_source': source.id,
                    'remarks': 'Scored %d%% on "%s" quiz%s.' % (round(record.percentage), record.quiz_id.name, place_note),
                })
                record.lead_id = lead.id
            except Exception as e:
                _logger.warning('otm_quiz: failed to sync attempt %s to custom_leads_19: %s', record.registration_no, e)
