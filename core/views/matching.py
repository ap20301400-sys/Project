from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone

from ..models import Friendship, PartnerRequest, StudyRequest
from ..utils import friend_state


MAX_SCORE = 5


def calculate_score(mine, other):
    score = 0

    if mine.time_of_day == other.time_of_day:
        score += 2

    if mine.format == other.format or 'any' in (mine.format, other.format):
        score += 1

    days = abs((mine.exam_date - other.exam_date).days)
    if days <= 7:
        score += 2
    elif days <= 30:
        score += 1

    return score


@login_required
def search(request):
    today = timezone.localdate()


    my_list = list(
        StudyRequest.objects
        .filter(user=request.user, is_active=True, exam_date__gte=today)
        .select_related('subject')
    )

    best = {}  

    for mine in my_list:
        candidates = (
            StudyRequest.objects
            .filter(
                subject=mine.subject,
                exam_type=mine.exam_type,      
                is_active=True,
                exam_date__gte=today,
                exam_date__range=(mine.exam_date - timedelta(days=30),
                                  mine.exam_date + timedelta(days=30)),
            )
            .exclude(user=request.user)
            .select_related('user', 'user__profile', 'subject')
        )

        for other in candidates:
            score = calculate_score(mine, other)
            if other.pk not in best or score > best[other.pk]['score']:
                best[other.pk] = {
                    'mine': mine,
                    'other': other,
                    'score': score,
                    'percent': score * 100 // MAX_SCORE,
                }


    sent = dict(
        PartnerRequest.objects
        .filter(from_user=request.user, study_request_id__in=list(best.keys()))
        .values_list('study_request_id', 'status')
    )
    wants_me = set(
        PartnerRequest.objects
        .filter(to_user=request.user, status='pending')
        .values_list('from_user_id', flat=True)
    )
    friend_map = {}  
    for f in Friendship.objects.filter(Q(from_user=request.user) | Q(to_user=request.user)):
        other_id = f.to_user_id if f.from_user_id == request.user.id else f.from_user_id
        friend_map[other_id] = friend_state(request.user, f)

    for pk, row in best.items():
        row['request_status'] = sent.get(pk)
        row['wants_you'] = row['other'].user_id in wants_me
        row['friend_status'] = friend_map.get(row['other'].user_id)

    groups = {}
    for row in best.values():
        groups.setdefault(row['other'].subject, []).append(row)

    result = []
    for subject in sorted(groups, key=lambda s: s.name):
        rows = sorted(groups[subject], key=lambda r: (-r['percent'], r['other'].exam_date))
        result.append({'subject': subject, 'rows': rows})

    return render(request, 'core/search.html', {
        'groups': result,
        'has_requests': bool(my_list),
        'max_score': MAX_SCORE,
    })