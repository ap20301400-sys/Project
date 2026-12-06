"""Данные для значков в меню (опрашивается с любой страницы)."""

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone

from ..models import Message
from ..utils import badge_counts


@login_required
def notifications(request):
    me = request.user
    (Message.objects
     .filter(Q(friendship__from_user=me) | Q(friendship__to_user=me),
             friendship__status='accepted', delivered_at__isnull=True)
     .exclude(sender=me)
     .update(delivered_at=timezone.now()))
    return JsonResponse(badge_counts(me))