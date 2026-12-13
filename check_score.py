import os
from datetime import date

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import StudyRequest
from core.views.matching import MAX_SCORE, calculate_score

# Мой запрос: ЕГЭ, 10.06.2027, утро, онлайн
mine = StudyRequest(exam_type='ege', exam_date=date(2027, 6, 10),
                    time_of_day='morning', format='online')

# (описание, дата, время, формат, ожидаемые баллы); тип экзамена в баллах не участвует
cases = [
    ('Полное совпадение, формат "любой"',   date(2027, 6, 12), 'morning', 'any',     5),
    ('Полное совпадение, формат тот же',    date(2027, 6, 10), 'morning', 'online',  5),
    ('Время+формат, даты 20 дней',          date(2027, 6, 30), 'morning', 'online',  4),
    ('Только время, даты 15 дней',          date(2027, 6, 25), 'morning', 'offline', 3),
    ('Время, даты 8 дней',                  date(2027, 6, 18), 'morning', 'offline', 3),
    ('Только "любой" формат, даты 15 дней', date(2027, 6, 25), 'evening', 'any',     2),
    ('Граница: ровно 7 дней',               date(2027, 6, 17), 'evening', 'offline', 2),
    ('Дата раньше моей на 7 дней',          date(2027, 6, 3),  'evening', 'offline', 2),
    ('Ничего не совпало, даты 15 дней',     date(2027, 6, 25), 'evening', 'offline', 1),
    ('Граница: 8 дней',                     date(2027, 6, 18), 'evening', 'offline', 1),
    ('Граница: ровно 30 дней',              date(2027, 7, 10), 'evening', 'offline', 1),
]

ok = True
for name, d, tod, fmt, expected in cases:
    other = StudyRequest(exam_type='ege', exam_date=d, time_of_day=tod, format=fmt)
    got = calculate_score(mine, other)
    status = 'OK ' if got == expected else 'ОШИБКА'
    if got != expected:
        ok = False
    print(f'{status} | {name:40} | ждали {expected}, получили {got} | {got * 100 // MAX_SCORE}%')

print('\nВсе проверки пройдены' if ok else '\nЕсть расхождения!')