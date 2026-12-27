"""cloud_security URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path as url
from File import views as file_views
from temp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    url('Alert/',include('Alert.url')),
    url('chat/',include('chat.url')),
    url('Comment/',include('Comment.url')),
    url('Complaint/',include('Complaint.url')),
    url('Feedback/',include('Feedback.url')),
    url('File/',include('File.url')),
    url('Friends/',include('Friends.url')),
    url('login/',include('login.url')),
    url('Recycle_bin/',include('Recycle_bin.url')),
    url('user/', include('user.url')),
    url('request/', include('request.url')),
    url('temp/',include('temp.url')),
    path('media/<path:filename>', file_views.serve_media, name='serve_media'),
    url('$', views.index)

]
