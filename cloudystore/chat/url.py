from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path('<int:friend_id>/', views.chat_home, name='chat_room'),
    path('<int:friend_id>/messages/', views.chat_messages, name='chat_messages'),
]
