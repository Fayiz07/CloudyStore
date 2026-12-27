from django.urls import re_path as url
from . import views

urlpatterns = [
    url('feedback/',views.feedback),
    url('view_fdback/',views.view_feedback)

]