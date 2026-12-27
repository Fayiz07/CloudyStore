from django.urls import re_path as url
from . import views

urlpatterns = [
    url('recycle/',views.recycle),
    url('dlt/(?P<idd>\w+)', views.dlttt),
    url('re/(?P<idd>\w+)', views.restore),

]