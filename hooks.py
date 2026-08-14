# -*- coding: utf-8 -*-

SAMPLE_QUESTIONS = [
    ('Which document is primarily used as evidence of a contract of carriage between a shipper and a carrier?',
     'Invoice', 'Bill of Lading', 'Purchase Order', 'Debit Note', 'B'),
    ("A company's inventory turnover ratio is decreasing. What does this most likely indicate?",
     'Faster inventory movement', 'Excess or slow-moving inventory', 'Higher sales efficiency', 'Lower inventory holding', 'B'),
    ('Which Excel function is most appropriate to search for a value in one table and return a corresponding value from another column?',
     'COUNT', 'SUM', 'XLOOKUP', 'ROUND', 'C'),
    ('If the cost price of an item is \u20b9800 and it is sold at a 15% loss, what is its selling price?',
     '\u20b9680', '\u20b9700', '\u20b9720', '\u20b9740', 'A'),
    ('A hospital wants to reduce patient waiting time without increasing staff. Which approach would be most effective initially?',
     'Increase paperwork', 'Process mapping and workflow analysis', 'Reduce appointment availability', 'Increase consultation fees', 'B'),
    ('Which department is primarily responsible for maintaining employee records, recruitment and employee relations?',
     'Finance', 'HR', 'Logistics', 'Procurement', 'B'),
    ('A warehouse has 10,000 units in stock, but the system shows 10,450 units. What is this situation called?',
     'Stock surplus', 'Inventory discrepancy', 'Stock turnover', 'Reorder level', 'B'),
    ('If a product has a high demand but low profit margin, which strategy could improve profitability?',
     'Stop selling it immediately', 'Reduce unnecessary operational costs', 'Increase wastage', 'Reduce inventory accuracy', 'B'),
    ('Which accounting equation is correct?',
     'Assets = Liabilities \u2212 Capital', 'Assets = Capital \u2212 Liabilities', 'Assets = Liabilities + Capital', 'Capital = Assets + Liabilities', 'C'),
    ("A patient's medical information is accidentally disclosed to an unauthorized person. Which principle has primarily been violated?",
     'Efficiency', 'Confidentiality', 'Inventory control', 'Recruitment', 'B'),
    ('A logistics company receives an order but does not have enough stock. What should the company check first?',
     'Employee attendance', 'Reorder level and supplier lead time', 'Office expenses', 'Payroll', 'B'),
    ('If \u20b95,000 becomes \u20b96,050 in 2 years under simple interest, what is the annual interest rate?',
     '9%', '10%', '10.5%', '11%', 'C'),
    ('Which one is NOT normally considered a core function of HR?',
     'Recruitment', 'Training', 'Performance appraisal', 'Freight forwarding', 'D'),
    ('In international trade, which document generally provides details of the goods, price and buyer/seller information?',
     'Commercial Invoice', 'Attendance Register', 'GRN', 'Payslip', 'A'),
    ('A company has current assets of \u20b94 lakh and current liabilities of \u20b92 lakh. What is its current ratio?',
     '0.5:1', '1:1', '2:1', '4:1', 'C'),
    ('If all managers are employees and some employees are graduates, which conclusion is definitely correct?',
     'All managers are graduates', 'Some managers are graduates', 'All managers are employees', 'No managers are graduates', 'C'),
    ('Find the next number: 2, 6, 12, 20, 30, ?',
     '36', '40', '42', '44', 'C'),
    ('If LOGISTICS is coded as 12-15-7-9-19-20-9-3-19, what would HR be coded as?',
     '8-18', '9-17', '8-19', '7-18', 'A'),
    ('Which organization is primarily associated with international trade rules?',
     'WHO', 'WTO', 'UNESCO', 'UNICEF', 'B'),
    ('A clock shows 3:15. What is the approximate angle between the hour hand and minute hand?',
     '0\u00b0', '7.5\u00b0', '15\u00b0', '22.5\u00b0', 'B'),
]


def post_init_hook(env):
    """Seeds one ready-to-use sample quiz (General Aptitude & GK) with 20
    real questions and answers, so the module is demonstrably usable out
    of the box rather than an empty shell."""
    Quiz = env['otm.quiz.quiz']
    if Quiz.search_count([('slug', '=', 'sample-aptitude-gk')]):
        return  # already seeded

    quiz = Quiz.create({
        'name': 'Sample Aptitude & GK Quiz',
        'slug': 'sample-aptitude-gk',
        'title': 'Aptitude & GK Quiz',
        'subtitle': 'Test your business awareness & reasoning',
        'animation_enabled': True,
        'valid_days': 180,
    })

    env['otm.quiz.score.band'].create([
        {'quiz_id': quiz.id, 'min_percent': 0, 'max_percent': 39.99,
         'label': 'Keep Practicing', 'message': 'Review the basics and try again \u2014 you will get there.'},
        {'quiz_id': quiz.id, 'min_percent': 40, 'max_percent': 69.99,
         'label': 'Good Effort!', 'message': 'A solid attempt \u2014 a bit more practice and you will ace it.'},
        {'quiz_id': quiz.id, 'min_percent': 70, 'max_percent': 100,
         'label': 'Excellent Score!', 'message': 'Congratulations on your achievement.'},
    ])

    Question = env['otm.quiz.question']
    for i, (text, a, b, c, d, correct) in enumerate(SAMPLE_QUESTIONS):
        Question.create({
            'quiz_id': quiz.id,
            'sequence': (i + 1) * 10,
            'question_text': text,
            'option_a': a,
            'option_b': b,
            'option_c': c,
            'option_d': d,
            'correct_option': correct,
        })
