from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..models import PartnerRequest, StudyRequest


@login_required
@require_POST
def send_partner_request(request, pk):
    today = timezone.localdate()
    target = get_object_or_404(
        StudyRequest.objects.exclude(user=request.user),
        pk=pk, is_active=True, exam_date__gte=today,
    )

    partner_request, created = PartnerRequest.objects.get_or_create(
        from_user=request.user,
        to_user=target.user,
        study_request=target,
    )

    if created:
        messages.success(request, 'Заявка отправлена. Ответ появится в разделе «Заявки».')
    elif partner_request.status == 'declined':
        messages.error(request, 'Эта заявка уже была отклонена.')
    else:
        messages.info(request, 'Вы уже отправили заявку на этот запрос.')

    return redirect('search')


@login_required
def partner_requests(request):
    base = PartnerRequest.objects.select_related(
        'from_user', 'from_user__profile',
        'to_user', 'to_user__profile',
        'study_request', 'study_request__subject',
    )
    incoming = sorted(base.filter(to_user=request.user, hidden_by_recipient=False),
                      key=lambda r: r.status != 'pending')
    outgoing = list(base.filter(from_user=request.user, hidden_by_sender=False))

    return render(request, 'core/partner_requests.html', {
        'incoming': incoming,
        'outgoing': outgoing,
        'incoming_has_history': any(p.status != 'pending' for p in incoming),
        'outgoing_has_history': any(p.status != 'pending' for p in outgoing),
    })


@login_required
@require_POST
def respond_partner_request(request, pk, action):
    if action not in ('accept', 'decline'):
        raise Http404

    partner_request = get_object_or_404(
        PartnerRequest, pk=pk, to_user=request.user, status='pending')

    if action == 'accept':
        partner_request.status = 'accepted'
        messages.success(request, 'Заявка принята. Теперь вы партнёры по подготовке.')
    else:
        partner_request.status = 'declined'
        messages.success(request, 'Заявка отклонена.')
    partner_request.save()

    return redirect('partner_requests')


@login_required
@require_POST
def cancel_partner_request(request, pk):
    partner_request = get_object_or_404(
        PartnerRequest, pk=pk, from_user=request.user, status='pending')
    partner_request.delete()
    messages.success(request, 'Заявка отозвана.')
    return redirect('partner_requests')


@login_required
@require_POST
def clear_partner_requests(request, box):
    if box == 'incoming':
        queryset = PartnerRequest.objects.filter(to_user=request.user, hidden_by_recipient=False)
        flag = 'hidden_by_recipient'
    elif box == 'outgoing':
        queryset = PartnerRequest.objects.filter(from_user=request.user, hidden_by_sender=False)
        flag = 'hidden_by_sender'
    else:
        raise Http404

    count = queryset.exclude(status='pending').update(**{flag: True})
    if count:
        messages.success(request, f'История очищена, заявок скрыто: {count}.')
    else:
        messages.info(request, 'Очищать нечего: все заявки ждут ответа.')
    return redirect('partner_requests')