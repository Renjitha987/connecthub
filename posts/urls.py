from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('post/new/', views.post_create, name='post-create'),
    path('post/<int:pk>/delete/', views.post_delete, name='post-delete'),
    path('post/<int:pk>/like/', views.like_post, name='post-like'),
    path('post/<int:pk>/comment/', views.add_comment, name='post-comment'),
]
