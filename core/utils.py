from django.db.models import Q
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Friendship, Message, PartnerRequest


#Друзья

def get_friendship(user_a, user_b):
    return Friendship.objects.filter(
        Q(from_user=user_a, to_user=user_b) | Q(from_user=user_b, to_user=user_a)
    ).first()


def friend_state(me, friendship):
    if friendship is None:
        return None
    if friendship.status == 'accepted':
        return 'friends'
    return 'sent' if friendship.from_user_id == me.id else 'incoming'


def redirect_back(request, default):
    nxt = request.POST.get('next', '')
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(default)


#Уведомления
def unread_total(user):
    return (Message.objects
            .filter(Q(friendship__from_user=user) | Q(friendship__to_user=user),
                    friendship__status='accepted',
                    read_at__isnull=True)
            .exclude(sender=user)
            .count())


def badge_counts(user):
    return {
        'partners': PartnerRequest.objects.filter(to_user=user, status='pending').count(),
        'friends': Friendship.objects.filter(to_user=user, status='pending').count(),
        'unread': unread_total(user),
    }