import os
from django.conf import settings
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponseForbidden, HttpResponseRedirect
from django.shortcuts import render
from django.utils._os import safe_join
from cloudystore.decorators import admin_required_custom, login_required_custom
from File.models import File
import datetime
from django.core.files.storage import FileSystemStorage
from Recycle_bin.models import RecycleBin
from user.models import User

@login_required_custom
def file(request):
    ss = request.session["u_id"]
    if request.method == 'POST':
        obj = File()
        obj.date = datetime.datetime.today()
        obj.time = datetime.datetime.today()
        myfile = request.FILES['fn']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        obj.file_name = filename
        obj.user_id = ss
        obj.type = request.POST.get('type')
        obj.save()
        return HttpResponseRedirect('/File/file_main/')
    return render(request, 'File/file.html')

@login_required_custom
def file_up(request):
    return render(request, 'File/file_upload.html')

@login_required_custom
def file_sharing(request):
    ss = request.session["u_id"]
    obj = File.objects.filter(Q(type__iexact='public') | Q(user_id=ss))
    context = {
        'fs': obj
    }
    return render(request, 'File/file sharing.html', context)

def personal_file(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = File.objects.filter(user_id=ss, type__iexact='personal')
    context = {
        'pfs': obj
    }
    return render(request, 'File/personal files sharing.html', context)

def public_file(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = File.objects.filter(type__iexact='public').exclude(status__iexact='rejected')
    context = {
        'pfs': obj,
        'current_uid': ss,
    }
    return render(request, 'File/public files sharing.html', context)

@login_required_custom
def search_file(request):
    ss = request.session["u_id"]
    if request.method == 'POST':
        vv = request.POST.get('lop', '')
        obj = File.objects.filter(
            Q(type__iexact='public') | Q(user_id=ss),
            file_name__icontains=vv
        ).exclude(status__iexact='rejected')
        context = {
            'fsea': obj
        }
        return render(request, 'File/Search file.html', context)
    return render(request, 'File/Search file.html')

@admin_required_custom
def manage_file(request):
    obj = File.objects.all()
    context = {
        'mf': obj
    }
    return render(request, 'File/view & manage file.html', context)

@admin_required_custom
def blocked_file(request):
    obj = File.objects.all()
    context = {
        'bf': obj
    }
    return render(request, 'File/view blocked file.html', context)

@admin_required_custom
def Rejected(request, idd):
    obj = File.objects.get(file_id=idd)
    obj.status = 'rejected'
    obj.save()
    return manage_file(request)

def delete(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = File.objects.filter(file_id=idd, user_id=ss).first()
    if obj:
        ob = RecycleBin()
        ob.bin_name = obj.file_name
        ob.user_id = obj.user_id
        ob.file_type = obj.type
        ob.date = datetime.datetime.today()
        ob.time = datetime.datetime.today()
        ob.save()
        obj.delete()
    return personal_file(request)

def filemain(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    if request.method == 'POST':
        vv = request.POST.get('lop', '')
        obj = File.objects.filter(
            Q(type__iexact='public') | Q(user_id=ss),
            file_name__icontains=vv
        ).exclude(status__iexact='rejected')
        context = {
            'a': obj
        }
        return render(request, 'File/Search file.html', context)
    else:
        obj = File.objects.filter(user_id=ss)
        context = {
            'a': obj
        }
    return render(request, 'File/Search file.html', context)


def serve_media(request, filename):
    uid = request.session.get("u_id")
    if not uid:
        return HttpResponseRedirect('/login/login/')

    u_type = request.session.get("u_type")
    is_admin = (u_type == "admin")

    file_records = File.objects.filter(file_name=filename)
    bin_records = RecycleBin.objects.filter(bin_name=filename)
    is_profile_photo = User.objects.filter(photo=filename).exists()

    allowed = False
    if is_admin or is_profile_photo:
        allowed = True
    elif file_records.exists():
        for f in file_records:
            if f.type.lower() == 'public' and (f.status or '').lower() != 'rejected':
                allowed = True
                break
            if f.user_id == uid:
                allowed = True
                break
    elif bin_records.exists():
        if bin_records.filter(user_id=uid).exists():
            allowed = True

    if not allowed:
        return HttpResponseForbidden("You do not have permission to access this file.")

    try:
        full_path = safe_join(str(settings.MEDIA_ROOT), filename)
    except ValueError:
        raise Http404("Invalid path")

    if not os.path.isfile(full_path):
        raise Http404("File not found")

    return FileResponse(open(full_path, 'rb'))