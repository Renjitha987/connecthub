from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .forms import UserUpdateForm, ProfileUpdateForm
from .models import Follow
from posts.models import Post
from notifications.models import Notification

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def profile_view(request, username):
    user_obj = get_object_or_404(User, username=username)
    user_posts = Post.objects.filter(author=user_obj)
    
    is_following = False
    if request.user.is_authenticated and request.user != user_obj:
        is_following = Follow.objects.filter(user_from=request.user, user_to=user_obj).exists()
        
    context = {
        'profile_user': user_obj,
        'posts': user_posts,
        'is_following': is_following,
        'follower_count': user_obj.followers.count(),
        'following_count': user_obj.following.count(),
    }
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile', username=request.user.username)
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'accounts/edit_profile.html', context)

@login_required
def follow_user(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if request.user != user_to_follow:
        follow, created = Follow.objects.get_or_create(user_from=request.user, user_to=user_to_follow)
        if not created:
            follow.delete()
            # Delete follow notifications (optional, but good for cleanliness)
            Notification.objects.filter(actor=request.user, recipient=user_to_follow, notification_type='FOLLOW').delete()
            messages.info(request, f'Unfollowed {username}')
        else:
            Notification.objects.create(
                actor=request.user,
                recipient=user_to_follow,
                notification_type='FOLLOW'
            )
            messages.success(request, f'Followed {username}')
    return redirect('profile', username=username)

def search_users(request):
    query = request.GET.get('q')
    if query:
        results = User.objects.filter(username__icontains=query)
    else:
        results = None
    return render(request, 'accounts/search.html', {'results': results, 'query': query})
