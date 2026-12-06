"""Друзья: заявки, принятие, отклонение, удаление."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..models import Friendship
from ..utils import get_friendship, redirect_back


@login_required
def friends(request):
    me = request.user
    rows = (Friendship.objects
            .filter(Q(from_user=me) | Q(to_user=me))
            .select_related('from_user', 'from_user__profile', 'to_user', 'to_user__profile'))

    friends_list, incoming, outgoing = [], [], []
    for f in rows:
        other = f.to_user if f.from_user_id == me.id else f.from_user
        item = {'friendship': f, 'user': other}
        if f.status == 'accepted':
            friends_list.append(item)
        elif f.to_user_id == me.id:
            incoming.append(item)
        else:
            outgoing.append(item)

    return render(request, 'core/friends.html', {
        'friends_list': friends_list,
        'incoming': incoming,
        'outgoing': outgoing,
    })


@login_required
@require_POST
def send_friend_request(request, user_id):
    other = get_object_or_404(User, pk=user_id)
    if other == request.user:
        raise Http404

    friendship = get_friendship(request.user, other)

    if friendship is None:
        try:
            Friendship.objects.create(from_user=request.user, to_user=other)
            messages.success(request, 'Заявка в друзья отправлена.')
        except IntegrityError:
            messages.info(request, 'Заявка уже существует.')
    elif friendship.status == 'accepted':
        messages.info(request, 'Вы уже друзья.')
    elif friendship.from_user_id == request.user.id:
        messages.info(request, 'Вы уже отправили заявку этому человеку.')
    else:
        friendship.status = 'accepted'
        friendship.save()
        messages.success(request, 'Этот человек уже предлагал вам дружбу, теперь вы друзья.')

    return redirect_back(request, 'friends')


@login_required
@require_POST
def respond_friend_request(request, pk, action):
    """Принять или отклонить заявку в друзья: только адресат."""
    if action not in ('accept', 'decline'):
        raise Http404

    friendship = get_object_or_404(Friendship, pk=pk, to_user=request.user, status='pending')

    if action == 'accept':
        friendship.status = 'accepted'
        friendship.save()
        messages.success(request, 'Заявка принята. Теперь вы друзья.')
    else:
        friendship.delete()       
        messages.success(request, 'Заявка отклонена.')

    return redirect_back(request, 'friends')


@login_required
@require_POST
def cancel_friend_request(request, pk):
    friendship = get_object_or_404(Friendship, pk=pk, from_user=request.user, status='pending')
    friendship.delete()
    messages.success(request, 'Заявка отозвана.')
    return redirect_back(request, 'friends')


@login_required
def delete_friend(request, pk):
    friendships = Friendship.objects.filter(Q(from_user=request.user) | Q(to_user=request.user))
    friendship = get_object_or_404(friendships, pk=pk, status='accepted')
    other = friendship.to_user if friendship.from_user_id == request.user.id else friendship.from_user

    if request.method == 'POST':
        friendship.delete()
        messages.success(request, 'Пользователь удалён из друзей.')
        return redirect('friends')

    return render(request, 'core/friend_confirm_delete.html', {'other': other})