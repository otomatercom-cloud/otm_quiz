# -*- coding: utf-8 -*-
import base64
import json
import os

from odoo import http
from odoo.http import request

_STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'src')


def _image_mimetype(raw_bytes):
    if raw_bytes[:8] == b'\x89PNG\r\n\x1a\n':
        return 'image/png'
    if raw_bytes[:3] == b'\xff\xd8\xff':
        return 'image/jpeg'
    if raw_bytes[:6] in (b'GIF87a', b'GIF89a'):
        return 'image/gif'
    return 'image/png'


class OtmQuizController(http.Controller):

    @http.route('/quiz/<string:slug>', type='http', auth='public', website=False, methods=['GET'], csrf=False)
    def play(self, slug, **kw):
        quiz = request.env['otm.quiz.quiz'].sudo().search([('slug', '=', slug), ('active', '=', True)], limit=1)
        if not quiz:
            return request.not_found()
        template_path = os.path.join(_STATIC_DIR, 'quiz_template.html')
        with open(template_path, encoding='utf-8') as f:
            html = f.read()
        html = html.replace('__QUIZ_SLUG__', slug)
        return request.make_response(html, headers=[('Content-Type', 'text/html; charset=utf-8')])

    @http.route('/otm_quiz/image/<string:slug>', type='http', auth='public', methods=['GET'], csrf=False)
    def quiz_image(self, slug, **kw):
        quiz = request.env['otm.quiz.quiz'].sudo().search([('slug', '=', slug)], limit=1)
        if not quiz or not quiz.logo:
            return request.not_found()
        raw = base64.b64decode(quiz.logo)
        return request.make_response(raw, headers=[
            ('Content-Type', _image_mimetype(raw)),
            ('Cache-Control', 'public, max-age=3600'),
        ])

    @http.route('/otm_quiz/api/<string:slug>', type='http', auth='public', methods=['GET'], csrf=False)
    def quiz_api(self, slug, **kw):
        quiz = request.env['otm.quiz.quiz'].sudo().search([('slug', '=', slug), ('active', '=', True)], limit=1)
        if not quiz:
            return self._json({'error': 'Quiz not found for slug "%s"' % slug}, status=404)

        base_url = request.httprequest.url_root.rstrip('/')
        payload = {
            'title': quiz.title,
            'subtitle': quiz.subtitle,
            'logo_url': ('%s/otm_quiz/image/%s' % (base_url, quiz.slug)) if quiz.logo else '',
            'animation_enabled': quiz.animation_enabled,
            'status': quiz.get_status(),
            'start_date': quiz.start_date.strftime('%B %d, %Y %I:%M %p') if quiz.start_date else '',
            'end_date': quiz.end_date.strftime('%B %d, %Y %I:%M %p') if quiz.end_date else '',
            'time_limit_minutes': quiz.time_limit_minutes,
            'max_attempts': quiz.max_attempts,
            # correct_option deliberately excluded — never sent to the client
            'questions': [{
                'id': q.id,
                'question_text': q.question_text,
                'options': {'A': q.option_a, 'B': q.option_b, 'C': q.option_c, 'D': q.option_d},
            } for q in quiz.question_ids],
        }
        return self._json(payload)

    @http.route('/otm_quiz/api/<string:slug>/attempts', type='http', auth='public', methods=['GET'], csrf=False)
    def quiz_attempts_used(self, slug, phone=None, **kw):
        """Called right when the student clicks 'Start Quiz', so the front
        end can block starting before they answer anything if they've
        already used up their attempts."""
        quiz = request.env['otm.quiz.quiz'].sudo().search([('slug', '=', slug), ('active', '=', True)], limit=1)
        if not quiz:
            return self._json({'error': 'Quiz not found for slug "%s"' % slug}, status=404)
        used = quiz.attempts_used_for_phone((phone or '').strip())
        return self._json({
            'attempts_used': used,
            'max_attempts': quiz.max_attempts,
            'allowed': (quiz.max_attempts <= 0) or (used < quiz.max_attempts),
        })

    @http.route('/otm_quiz/api/<string:slug>/submit', type='http', auth='public', methods=['POST'], csrf=False)
    def quiz_submit(self, slug, **kw):
        quiz = request.env['otm.quiz.quiz'].sudo().search([('slug', '=', slug), ('active', '=', True)], limit=1)
        if not quiz:
            return self._json({'error': 'Quiz not found for slug "%s"' % slug}, status=404)

        status = quiz.get_status()
        if status == 'not_started':
            return self._json({'error': 'This quiz has not opened yet.'}, status=403)
        if status == 'closed':
            return self._json({'error': 'This quiz has closed.'}, status=403)

        try:
            body = json.loads(request.httprequest.data or b'{}')
        except ValueError:
            return self._json({'error': 'Invalid request body.'}, status=400)

        student_name = (body.get('name') or '').strip()
        phone = (body.get('phone') or '').strip()
        place = (body.get('place') or '').strip()
        email = (body.get('email') or '').strip()
        answers = body.get('answers') or {}

        if not student_name or not phone:
            return self._json({'error': 'Name and phone number are required.'}, status=400)

        used = quiz.attempts_used_for_phone(phone)
        if quiz.max_attempts > 0 and used >= quiz.max_attempts:
            return self._json({'error': 'You have already used all your attempts for this quiz.'}, status=403)

        attempt = request.env['otm.quiz.attempt'].sudo().submit(
            quiz, student_name, phone, place, email, answers
        )

        band = attempt.band_id
        return self._json({
            'registration_no': attempt.registration_no,
            'score': attempt.score,
            'total': attempt.total,
            'percentage': round(attempt.percentage, 1),
            'valid_until': attempt.valid_until.strftime('%B %d, %Y') if attempt.valid_until else '',
            'band_label': band.label if band else 'Quiz Completed',
            'band_message': band.message if band else '',
            'animation_enabled': quiz.animation_enabled,
        })

    def _json(self, payload, status=200):
        return request.make_response(
            json.dumps(payload, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')],
            status=status,
        )
