from django.urls import re_path as url
from . import views

urlpatterns = [
    url('admin_home/',views.admin_home),
    url('index/',views.index),
    url('user_home/',views.user_home),
    url('signup/', views.user),
    url('log/', views.login),
    url('logout/', views.logout_view),

]