"""Все представления (view) приложения, разложенные по темам.
Здесь они собраны вместе, поэтому в urls.py по-прежнему пишем views.имя_функции."""

from .accounts import home, register  
from .profiles import profile, profile_edit, user_profile  
from .study_requests import my_requests, create_request, edit_request, toggle_request, delete_request
from .matching import search  
from .partners import send_partner_request, partner_requests, respond_partner_request, cancel_partner_request, clear_partner_requests
from .friendship import friends, send_friend_request, respond_friend_request, cancel_friend_request, delete_friend
from .messaging import chats, chat, chat_messages, chat_send, chat_clear  
from .lessons import study_sessions, session_create, session_edit, session_delete
from .badges import notifications  