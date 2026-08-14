# -*- coding: utf-8 -*-
{
    'name': 'Otomater Quiz MCQ',
    'version': '19.0.1.0.0',
    'category': 'Website',
    'summary': 'Animated public MCQ quiz with lead capture, score bands, and bulk question upload',
    'description': """
Otomater Quiz MCQ
===================
A public, animated multiple-choice quiz that captures Name, Phone, Place
and Email before showing the result, computes a percentage score, and
matches it against admin-configured score bands (e.g. "10% Scholarship
Earned!") — same lead-capture pattern used across Otomater's other public
tools, feeding straight into Custom Leads.

- **Quizzes** — one record per quiz/campaign, with its own logo, submit
  animation on/off toggle, and how long a result stays valid.
- **Questions** — 4-option MCQs, added manually or bulk-uploaded from an
  Excel file (Question, Option A-D, Correct Option columns).
- **Score Bands** — admin sets percentage ranges (e.g. 0-40%, 40-70%,
  70-100%) each with its own label and message, shown on the animated
  result card.
- **Attempts** — every submission recorded with the student's details,
  score, percentage and matched band — and synced into Custom Leads.

Built for Anjion Learning / Otomater.
""",
    'author': 'Otomater',
    'company': 'Otomater',
    'website': 'https://otomater.com',
    'license': 'OPL-1',
    'depends': ['base', 'mail', 'custom_leads_19'],
    'data': [
        'security/quiz_groups.xml',
        'security/ir.model.access.csv',
        'data/quiz_sequence.xml',
        'wizard/quiz_question_import_views.xml',
        'views/quiz_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': True,
}
