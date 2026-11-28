from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class BootstrapMixin:
    """Добавляет полям Bootstrap-классы, чтобы формы выглядели аккуратно."""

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
    pass