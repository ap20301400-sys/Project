from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from ..forms import StudySessionForm
from ..models import PartnerRequest, StudySession


def other_user(partner_request, me):
    if partner_request.from_user_id == me.id:
        return partner_request.to_user
    return partner_request.from_user


def accepted_partnerships(user):
    return (PartnerRequest.objects
            .filter(Q(from_user=user) | Q(to_user=user), status='accepted')
            .select_related('from_user', 'from_user__profile',
                            'to_user', 'to_user__profile',
                            'study_request', 'study_request__subject'))


def user_sessions(user):
    return (StudySession.objects
            .filter(Q(partner_request__from_user=user) | Q(partner_request__to_user=user),
                    partner_request__status='accepted')
            .select_related('created_by',
                            'partner_request', 'partner_request__from_user',
                            'partner_request__from_user__profile',
                            'partner_request__to_user', 'partner_request__to_user__profile',
                            'partner_request__study_request__subject'))


@login_required
def study_sessions(request):
    me = request.user
    now = timezone.now()
    base = user_sessions(me)

    def wrap(session):
        return {
            'session': session,
            'partner': other_user(session.partner_request, me),
            'subject': session.partner_request.study_request.subject,
            'mine': session.created_by_id == me.id,
        }

    upcoming = [wrap(s) for s in base.filter(start_time__gte=now).order_by('start_time')]
    past = [wrap(s) for s in base.filter(start_time__lt=now).order_by('-start_time')[:10]]
    partnerships = [{'pr': pr, 'partner': other_user(pr, me),
                     'subject': pr.study_request.subject}
                    for pr in accepted_partnerships(me)]

    return render(request, 'core/sessions.html', {
        'upcoming': upcoming,
        'past': past,
        'partnerships': partnerships,
    })


@login_required
def session_create(request, pr_id):
    partner_request = get_object_or_404(accepted_partnerships(request.user), pk=pr_id)
    partner = other_user(partner_request, request.user)

    session = StudySession(partner_request=partner_request, created_by=request.user)

    if request.method == 'POST':
        form = StudySessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, 'Занятие назначено.')
            return redirect('study_sessions')
    else:
        form = StudySessionForm(instance=session)

    return render(request, 'core/session_form.html', {
        'form': form,
        'title': f'Новое занятие: {partner.profile.full_name or partner.username}',
    })


@login_required
def session_edit(request, pk):
    session = get_object_or_404(user_sessions(request.user), pk=pk, created_by=request.user)

    if request.method == 'POST':
        form = StudySessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, 'Занятие обновлено.')
            return redirect('study_sessions')
    else:
        form = StudySessionForm(instance=session)

    return render(request, 'core/session_form.html', {'form': form, 'title': 'Изменить занятие'})


@login_required
def session_delete(request, pk):
    session = get_object_or_404(user_sessions(request.user), pk=pk, created_by=request.user)

    if request.method == 'POST':
        session.delete()
        messages.success(request, 'Занятие удалено.')
        return redirect('study_sessions')

    return render(request, 'core/session_confirm_delete.html', {'session': session})