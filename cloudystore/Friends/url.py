from django.urls import re_path as url
from . import views

urlpatterns = [
    url('friends/',views.friends),
    url('accept_frd/',views.accept_friends),
    url('add_frnd/',views.add_friends),
    url('accepted/(?P<idd>\w+)',views.accept),
    url('rejected/(?P<idd>\w+)',views.reject),
    url('view_acc/', views.view_accepted)
]