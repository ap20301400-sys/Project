from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, F, Max, OuterRef, Q, Subquery, Value
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..models import Friendship, Message
from ..utils import unread_total


MAX_MESSAGE_LENGTH = 2000


def get_chat_or_404(user, pk):

    friendships = (Friendship.objects
                   .filter(Q(from_user=user) | Q(to_user=user))
                   .select_related('from_user', 'from_user__profile',
                                   'to_user', 'to_user__profile'))
    return get_object_or_404(friendships, pk=pk, status='accepted')


def message_to_dict(message, me):
    return {
        'id': message.id,
        'text': message.text,
        'mine': message.sender_id == me.id,
        'time': timezone.localtime(message.created_at).strftime('%d.%m %H:%M'),
    }


@login_required
def chats(request):
    me = request.user
    last = Message.objects.filter(friendship=OuterRef('pk')).order_by('-created_at')
    unread = (Message.objects
              .filter(friendship=OuterRef('pk'), read_at__isnull=True)
              .exclude(sender=me)
              .order_by()
              .values('friendship')
              .annotate(c=Count('pk'))
              .values('c'))

    rows = (Friendship.objects
            .filter(Q(from_user=me) | Q(to_user=me), status='accepted')
            .select_related('from_user', 'from_user__profile', 'to_user', 'to_user__profile')
            .annotate(last_text=Subquery(last.values('text')[:1]),
                      last_time=Subquery(last.values('created_at')[:1]),
                      last_sender=Subquery(last.values('sender_id')[:1]),
                      unread=Coalesce(Subquery(unread), Value(0)))
            .order_by(F('last_time').desc(nulls_last=True)))

    dialogs = []
    for f in rows:
        dialogs.append({
            'friendship': f,
            'user': f.to_user if f.from_user_id == me.id else f.from_user,
            'mine_last': f.last_sender == me.id,
        })

    return render(request, 'core/chats.html', {'dialogs': dialogs})


@login_required
def chat(request, pk):
    friendship = get_chat_or_404(request.user, pk)
    other = friendship.to_user if friendship.from_user_id == request.user.id else friendship.from_user
    return render(request, 'core/chat.html', {
        'friendship': friendship,
        'other': other,
        'max_length': MAX_MESSAGE_LENGTH,
    })


@login_required
def chat_messages(request, pk):

    friendship = get_chat_or_404(request.user, pk)
    me = request.user
    now = timezone.now()

  
    incoming = friendship.messages.exclude(sender=me)
    incoming.filter(delivered_at__isnull=True).update(delivered_at=now)
    if request.GET.get('read') == '1':
        incoming.filter(read_at__isnull=True).update(read_at=now)

    try:
        after = int(request.GET.get('after', 0))
    except ValueError:
        after = 0

    if after > 0:
        items = list(friendship.messages.filter(id__gt=after).order_by('id'))
    else:
        items = list(friendship.messages.order_by('-id')[:200])[::-1]

    mine = friendship.messages.filter(sender=me)
    read_up_to = mine.filter(read_at__isnull=False).aggregate(m=Max('id'))['m'] or 0
    delivered_up_to = mine.filter(delivered_at__isnull=False).aggregate(m=Max('id'))['m'] or 0

    return JsonResponse({
        'messages': [message_to_dict(m, me) for m in items],
        'delivered_up_to': max(delivered_up_to, read_up_to),
        'read_up_to': read_up_to,
        'unread_total': unread_total(me),
        'cleared_at': friendship.chat_cleared_at.isoformat() if friendship.chat_cleared_at else '',
    })


@login_required
@require_POST
def chat_send(request, pk):
    friendship = get_chat_or_404(request.user, pk)

    text = request.POST.get('text', '').strip()
    if not text:
        return JsonResponse({'error': 'Сообщение пустое.'}, status=400)
    if len(text) > MAX_MESSAGE_LENGTH:
        return JsonResponse({'error': 'Сообщение слишком длинное.'}, status=400)

    message = Message.objects.create(friendship=friendship, sender=request.user, text=text)
    return JsonResponse(message_to_dict(message, request.user))


@login_required
@require_POST
def chat_clear(request, pk):
    friendship = get_chat_or_404(request.user, pk)
    friendship.messages.all().delete()
    friendship.chat_cleared_at = timezone.now()
    friendship.save(update_fields=['chat_cleared_at'])
    messages.success(request, 'Переписка очищена.')
    return redirect('chat', pk=friendship.pk)