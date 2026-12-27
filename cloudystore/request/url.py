from django.urls import re_path as url
from . import views

urlpatterns = [
    url('accepted_request/',views.accepted_request),
    url('unfriend/(?P<idd>\w+)',views.unfriend),
    url('manage_request/',views.manage_request),
    url('accept/(?P<idd>\w+)',views.accept),
    url('reject/(?P<idd>\w+)',views.reject),
    url('req/(?P<idd>\w+)',views.request)
]