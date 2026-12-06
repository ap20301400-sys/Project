from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        authentication_form=LoginForm,
        redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('users/<int:user_id>/', views.user_profile, name='user_profile'),

    path('requests/', views.my_requests, name='my_requests'),
    path('requests/new/', views.create_request, name='create_request'),
    path('requests/<int:pk>/edit/', views.edit_request, name='edit_request'),
    path('requests/<int:pk>/toggle/', views.toggle_request, name='toggle_request'),
    path('requests/<int:pk>/delete/', views.delete_request, name='delete_request'),

    path('search/', views.search, name='search'),

    # заявки на подготовку
    path('partners/', views.partner_requests, name='partner_requests'),
    path('partners/send/<int:pk>/', views.send_partner_request, name='send_partner_request'),
    path('partners/clear/<str:box>/', views.clear_partner_requests, name='clear_partner_requests'),
    path('partners/<int:pk>/cancel/', views.cancel_partner_request, name='cancel_partner_request'),
    path('partners/<int:pk>/<str:action>/', views.respond_partner_request, name='respond_partner_request'),

    # друзья
    path('friends/', views.friends, name='friends'),
    path('friends/send/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('friends/<int:pk>/cancel/', views.cancel_friend_request, name='cancel_friend_request'),
    path('friends/<int:pk>/delete/', views.delete_friend, name='delete_friend'),
    path('friends/<int:pk>/<str:action>/', views.respond_friend_request, name='respond_friend_request'),

    # чаты
    path('chats/', views.chats, name='chats'),
    path('chats/<int:pk>/', views.chat, name='chat'),
    path('chats/<int:pk>/messages/', views.chat_messages, name='chat_messages'),
    path('chats/<int:pk>/send/', views.chat_send, name='chat_send'),
    path('chats/<int:pk>/clear/', views.chat_clear, name='chat_clear'),

    # занятия
    path('sessions/', views.study_sessions, name='study_sessions'),
    path('sessions/new/<int:pr_id>/', views.session_create, name='session_create'),
    path('sessions/<int:pk>/edit/', views.session_edit, name='session_edit'),
    path('sessions/<int:pk>/delete/', views.session_delete, name='session_delete'),

    # значки в меню
    path('notifications/', views.notifications, name='notifications'),
]