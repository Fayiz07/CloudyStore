from django.urls import re_path as url
from . import views

urlpatterns = [
    url('blocked_f/',views.blocked_file),
    url('upload/',views.file),
    url('fi_sharing/',views.file_sharing),
    url('manage_fil/',views.manage_file),
    url('personal_fle/',views.personal_file),
    url('public_file/',views.public_file),
    url('search_fie/(?P<idd>\w+)',views.search_file),
    url('rejected/(?P<idd>\w+)',views.Rejected),
    url('delete/(?P<idd>\w+)',views.delete),
    url('file_main/',views.filemain),
    url('up_file', views.file_up)
]