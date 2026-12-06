from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Profile, StudyRequest, StudySession


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = 'form-check-input'
            elif isinstance(widget, forms.Select):
                css = 'form-select'
            else:
                css = 'form-control'
            widget.attrs.setdefault('class', css)


class RegisterForm(BootstrapMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ('username',)


class LoginForm(BootstrapMixin, AuthenticationForm):
    error_messages = {
        'invalid_login': 'Неверное имя пользователя или пароль.',
        'inactive': 'Этот аккаунт отключён.',
    }


class ProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('full_name', 'city', 'status', 'about')
        widgets = {
            'about': forms.Textarea(attrs={'rows': 4}),
        }


class StudyRequestForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = StudyRequest
        fields = ('subject', 'exam_type', 'exam_date', 'goal', 'format', 'time_of_day')
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'goal': forms.Textarea(attrs={'rows': 3}),
        }


class StudySessionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = StudySession
        fields = ('topic', 'start_time', 'link')
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'},
                                              format='%Y-%m-%dT%H:%M'),
            'link': forms.URLInput(attrs={'placeholder': 'https://...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['start_time'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M']

    def clean_start_time(self):
        value = self.cleaned_data['start_time']
        if 'start_time' in self.changed_data and value < timezone.now():
            raise forms.ValidationError('Время занятия не может быть в прошлом.')
        return value