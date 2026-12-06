"""Главная страница, регистрация."""

from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from ..forms import RegisterForm


def home(request):
    return render(request, 'core/home.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()          # профиль создастся сам, через сигнал
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно. Добро пожаловать!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {'form': form})