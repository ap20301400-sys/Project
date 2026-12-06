from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..forms import StudyRequestForm
from ..models import StudyRequest


@login_required
def my_requests(request):
    requests_list = StudyRequest.objects.filter(user=request.user).select_related('subject')
    return render(request, 'core/my_requests.html', {
        'requests_list': requests_list,
        'today': timezone.localdate(),
    })


@login_required
def create_request(request):
    if request.method == 'POST':
        form = StudyRequestForm(request.POST)
        if form.is_valid():
            study_request = form.save(commit=False)
            study_request.user = request.user
            study_request.save()
            messages.success(request, 'Запрос создан.')
            return redirect('my_requests')
    else:
        form = StudyRequestForm()

    return render(request, 'core/request_form.html', {'form': form, 'title': 'Новый запрос'})


@login_required
def edit_request(request, pk):
    study_request = get_object_or_404(StudyRequest, pk=pk, user=request.user)

    if request.method == 'POST':
        form = StudyRequestForm(request.POST, instance=study_request)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запрос обновлён.')
            return redirect('my_requests')
    else:
        form = StudyRequestForm(instance=study_request)

    return render(request, 'core/request_form.html', {'form': form, 'title': 'Изменить запрос'})


@login_required
@require_POST
def toggle_request(request, pk):
    study_request = get_object_or_404(StudyRequest, pk=pk, user=request.user)
    study_request.is_active = not study_request.is_active
    study_request.save()
    if study_request.is_active:
        messages.success(request, 'Запрос снова активен и виден в поиске.')
    else:
        messages.success(request, 'Запрос приостановлен и скрыт из поиска.')
    return redirect('my_requests')


@login_required
def delete_request(request, pk):
    study_request = get_object_or_404(StudyRequest, pk=pk, user=request.user)

    if request.method == 'POST':
        study_request.delete()
        messages.success(request, 'Запрос удалён.')
        return redirect('my_requests')

    return render(request, 'core/request_confirm_delete.html', {'study_request': study_request})