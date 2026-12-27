from django.urls import re_path as url
from . import views

urlpatterns = [
    url('complaint/',views.complaint),
    url('reply/(?P<idd>\w+)',views.reply),
    url('c_rply/',views.complaint_reply),
    url('view_rly/',views.viewreply),
    url('admin_complaint_viw/',views.view_admin_complaint)
]