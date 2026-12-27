from django.urls import re_path as url
from Alert import views

urlpatterns = [
    url('alert/',views.alert),
    url('view/',views.view_alert)
]