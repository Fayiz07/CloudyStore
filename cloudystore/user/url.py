from django.urls import re_path as url
from . import views

urlpatterns = [
    url('manage_usr/',views.manage_user),
    url('user/',views.user),
    url('approved/(?P<idd>\w+)',views.approved),
    url('rejected/(?P<idd>\w+)',views.Rejected),
    url('vi_usr/', views.vi_user),
    url('mng_pro/(?P<idd>\w+)', views.mng_pro),
    url('pro_viewww',views.view_pro),
    url('profile',views.vi_user),
    url('settings/(?P<idd>\w+)',views.setting),
    url('add_frnd/', views.add_friends),
    url('view_fff/', views.file_view),
    url('view_prof/', views.vi_profile),
    url('dltttt/(?P<idd>\w+)', views.delt)

]