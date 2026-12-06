from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import ProfileForm
from ..models import Profile
from ..utils import friend_state, get_friendship


@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if not (profile.full_name or profile.city or profile.about):
        return redirect('profile_edit')

    return render(request, 'core/profile.html', {'profile': profile})


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль сохранён.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'core/profile_edit.html', {'form': form})


@login_required
def user_profile(request, user_id):
    if user_id == request.user.id:
        return redirect('profile')

    other = get_object_or_404(User, pk=user_id)
    profile, _ = Profile.objects.get_or_create(user=other)
    friendship = get_friendship(request.user, other)

    return render(request, 'core/user_profile.html', {
        'other': other,
        'profile': profile,
        'friendship': friendship,
        'state': friend_state(request.user, friendship),
    })