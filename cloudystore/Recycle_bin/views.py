from django.http import HttpResponseRedirect
from django.shortcuts import render
from Recycle_bin.models import RecycleBin
from File.models import File
import datetime


def recycle(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = RecycleBin.objects.filter(user_id=ss)
    context = {
        'x': obj
    }
    return render(request, 'Recycle_bin/recyclebin.html', context)


def dlttt(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = RecycleBin.objects.filter(bin_id=idd, user_id=ss).first()
    if obj:
        obj.delete()
    return recycle(request)


def restore(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = RecycleBin.objects.filter(bin_id=idd, user_id=ss).first()
    if obj:
        ob = File()
        ob.user_id = obj.user_id
        ob.file_name = obj.bin_name
        ob.type = obj.file_type or 'Personal'
        ob.status = ''
        ob.save()
        obj.delete()
    return recycle(request)