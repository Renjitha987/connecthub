from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from .models import Post, Like, Comment
from .forms import PostForm, CommentForm
from accounts.models import Follow
from notifications.models import Notification

def home(request):
    if request.user.is_authenticated:
        # Personalized feed: Own posts + Posts from people we follow
        following_users = Follow.objects.filter(user_from=request.user).values_list('user_to', flat=True)
        posts = Post.objects.filter(
            Q(author__in=following_users) | Q(author=request.user)
        ).select_related('author', 'author__profile').prefetch_related('likes', 'comments')
    else:
        posts = Post.objects.all().select_related('author', 'author__profile').prefetch_related('likes', 'comments')
    
    post_form = PostForm()
    comment_form = CommentForm()
    
    context = {
        'posts': posts,
        'post_form': post_form,
        'comment_form': comment_form,
    }
    return render(request, 'posts/feed.html', context)

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('home')
    return redirect('home')

@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    return redirect('home')

@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like_obj, created = Like.objects.get_or_create(user=request.user, post=post)
    
    action = 'liked'
    if not created:
        like_obj.delete()
        action = 'unliked'
    else:
        # Create notification
        if post.author != request.user:
            Notification.objects.create(
                actor=request.user,
                recipient=post.author,
                post=post,
                notification_type='LIKE'
            )
            
    return JsonResponse({
        'action': action,
        'likes_count': post.likes.count()
    })

@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.post = post
            comment.save()
            
            # Create notification
            if post.author != request.user:
                Notification.objects.create(
                    actor=request.user,
                    recipient=post.author,
                    post=post,
                    notification_type='COMMENT'
                )
                
            return JsonResponse({
                'username': comment.user.username,
                'content': comment.content,
                'created_at': 'just now'
            })
    return JsonResponse({'error': 'Invalid request'}, status=400)
