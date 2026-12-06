from .utils import badge_counts


def pending_requests_count(request):
    if request.user.is_authenticated:
        counts = badge_counts(request.user)
        return {
            'pending_count': counts['partners'],
            'friend_pending_count': counts['friends'],
            'unread_count': counts['unread'],
        }
    return {}