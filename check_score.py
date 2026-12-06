import os
from datetime import date

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import StudyRequest
from core.views import calculate_score, MAX_SCORE


mine = StudyRequest(exam_type='ege', exam_date=date(2027, 6, 10),
                    time_of_day='morning', format='online')


cases = [
    ('Полное совпадение, формат "любой"',    'ege', date(2027, 6, 12), 'morning', 'any',     7),
    ('Полное совпадение, формат тот же',     'ege', date(2027, 6, 10), 'morning', 'online',  7),
    ('Совпало только время',                 'oge', date(2027, 6, 25), 'morning', 'offline', 3),
    ('Совпал только тип',                    'ege', date(2027, 6, 25), 'evening', 'offline', 3),
    ('Совпал только "любой" формат',         'oge', date(2027, 6, 25), 'evening', 'any',     2),
    ('Ничего не совпало, даты в 30 днях',    'oge', date(2027, 6, 25), 'evening', 'offline', 1),
    ('Граница: ровно 7 дней',                'oge', date(2027, 6, 17), 'evening', 'offline', 2),
    ('Граница: 8 дней',                      'oge', date(2027, 6, 18), 'evening', 'offline', 1),
    ('Граница: ровно 30 дней',               'oge', date(2027, 7, 10), 'evening', 'offline', 1),
    ('Дата раньше моей на 7 дней',           'oge', date(2027, 6, 3),  'evening', 'offline', 2),
    ('Тип+время+формат, даты 20 дней',       'ege', date(2027, 6, 30), 'morning', 'online',  6),
    ('Тип+время, даты 8 дней',               'ege', date(2027, 6, 18), 'morning', 'offline', 5),
]

ok = True
for name, exam_type, d, tod, fmt, expected in cases:
    other = StudyRequest(exam_type=exam_type, exam_date=d, time_of_day=tod, format=fmt)
    got = calculate_score(mine, other)
    status = 'OK ' if got == expected else 'ОШИБКА'
    if got != expected:
        ok = False
    print(f'{status} | {name:40} | ждали {expected}, получили {got} | {got * 100 // MAX_SCORE}%')

print('\nВсе проверки пройдены' if ok else '\nЕсть расхождения')