from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.db.models.functions import Greatest, Least
from django.utils import timezone


def validate_future_date(value):
    """Дата экзамена не может быть в прошлом."""
    if value < timezone.localdate():
        raise ValidationError('Дата экзамена не может быть в прошлом')


class Profile(models.Model):

    STATUS_CHOICES = [
        ('schoolkid', 'Школьник'),
        ('student', 'Студент'),
        ('tutor', 'Репетитор'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    full_name = models.CharField('Имя', max_length=100, blank=True)
    city = models.CharField('Город', max_length=100, blank=True)
    status = models.CharField('Кто вы', max_length=10, choices=STATUS_CHOICES, default='student')
    about = models.TextField('О себе', blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

    def __str__(self):
        return self.user.username


class Subject(models.Model):

    name = models.CharField('Предмет', max_length=100, unique=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Предмет'
        verbose_name_plural = 'Предметы'
        ordering = ['name']

    def __str__(self):
        return self.name


class StudyRequest(models.Model):

    EXAM_CHOICES = [
        ('ege', 'ЕГЭ'),
        ('oge', 'ОГЭ'),
        ('uni', 'Экзамен в вузе'),
        ('other', 'Другое'),
    ]
    FORMAT_CHOICES = [
        ('online', 'Онлайн'),
        ('offline', 'Офлайн'),
        ('any', 'Любой'),
    ]
    TIME_CHOICES = [
        ('morning', 'Утро'),
        ('day', 'День'),
        ('evening', 'Вечер'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_requests',
                             verbose_name='Пользователь')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name='Предмет')
    exam_type = models.CharField('Экзамен', max_length=10, choices=EXAM_CHOICES)
    exam_date = models.DateField('Дата экзамена', validators=[validate_future_date])
    goal = models.TextField('Цель', blank=True)
    format = models.CharField('Формат', max_length=10, choices=FORMAT_CHOICES, default='any')
    time_of_day = models.CharField('Удобное время', max_length=10, choices=TIME_CHOICES)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Запрос на подготовку'
        verbose_name_plural = 'Запросы на подготовку'
        ordering = ['exam_date', '-created_at']
        indexes = [
            models.Index(fields=['subject', 'exam_date'], name='req_subject_date_idx'),
            models.Index(fields=['is_active', 'exam_date'], name='req_active_date_idx'),
        ]

    def __str__(self):
        return f'{self.user.username}: {self.subject} ({self.exam_date})'


class UserLink(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает ответа'),
        ('accepted', 'Принята'),
        ('declined', 'Отклонена'),
    ]

    from_user = models.ForeignKey(User, on_delete=models.CASCADE,
                                  related_name='%(class)s_sent', verbose_name='От кого')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE,
                                related_name='%(class)s_received', verbose_name='Кому')
    status = models.CharField('Статус', max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField('Создана', auto_now_add=True)

    class Meta:
        abstract = True

    def __str__(self):
        return f'{self.from_user} → {self.to_user} ({self.get_status_display()})'


class PartnerRequest(UserLink):

    study_request = models.ForeignKey(StudyRequest, on_delete=models.CASCADE, verbose_name='Запрос')
    hidden_by_sender = models.BooleanField('Скрыта у отправителя', default=False)
    hidden_by_recipient = models.BooleanField('Скрыта у адресата', default=False)

    class Meta:
        verbose_name = 'Заявка на подготовку'
        verbose_name_plural = 'Заявки на подготовку'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['from_user', 'to_user', 'study_request'],
                name='partnerrequest_unique'),
            models.CheckConstraint(
                condition=~Q(from_user=F('to_user')),
                name='partnerrequest_not_self'),
        ]


class Friendship(UserLink):
    chat_cleared_at = models.DateTimeField('Переписка очищена', null=True, blank=True)
    class Meta:
        verbose_name = 'Дружба'
        verbose_name_plural = 'Дружба'
        ordering = ['-created_at']
        constraints = [

            models.UniqueConstraint(
                Least('from_user', 'to_user'),
                Greatest('from_user', 'to_user'),
                name='friendship_unique_pair'),
            models.CheckConstraint(
                condition=~Q(from_user=F('to_user')),
                name='friendship_not_self'),
        ]


class Message(models.Model):

    friendship = models.ForeignKey(Friendship, on_delete=models.CASCADE,
                                   related_name='messages', verbose_name='Дружба')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Отправитель')
    text = models.TextField('Сообщение')
    created_at = models.DateTimeField('Отправлено', auto_now_add=True)
    delivered_at = models.DateTimeField('Доставлено', null=True, blank=True)
    read_at = models.DateTimeField('Прочитано', null=True, blank=True)

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['friendship', 'created_at'], name='msg_friendship_time_idx'),
        ]

    def __str__(self):
        return f'{self.sender}: {self.text[:30]}'


class StudySession(models.Model):

    partner_request = models.ForeignKey(PartnerRequest, on_delete=models.CASCADE,
                                        related_name='sessions', verbose_name='Заявка')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Создал')
    topic = models.CharField('Тема занятия', max_length=200)
    start_time = models.DateTimeField('Дата и время')
    link = models.URLField('Ссылка на звонок', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Занятие'
        verbose_name_plural = 'Занятия'
        ordering = ['start_time']

    def clean(self):
        if self.partner_request_id and self.partner_request.status != 'accepted':
            raise ValidationError('Занятие можно создать только для принятой заявки')

    # Если ссылки ещё нет, создаём встречу в Телемосте
    def save(self, *args, **kwargs):
        
        if not self.link:
            from .video import create_room
            self.link = create_room()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.topic} ({self.start_time})'