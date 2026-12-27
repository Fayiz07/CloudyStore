import datetime

from django.contrib.auth.hashers import make_password
from django.core.files.storage import FileSystemStorage
from django.db.models import Q
from django.http import HttpResponseForbidden, HttpResponseRedirect
from django.shortcuts import render

from cloudystore.decorators import admin_required_custom, login_required_custom
from Recycle_bin.models import RecycleBin
from request.models import Request
from user.models import User
from login.models import Login
from File.models import File


@admin_required_custom
def manage_user(request):
    obj = User.objects.all()
    context = {
        'mu': obj
    }
    return render(request, 'user/manage user.html', context)


@login_required_custom
def view_pro(request):
    ss = request.session["u_id"]
    obj = User.objects.filter(user_id=ss)
    context = {
        'mu': obj
    }
    return render(request, 'user/updt.html', context)


@login_required_custom
def mng_pro(request, idd):
    ss = request.session["u_id"]
    if int(idd) != ss:
        return HttpResponseForbidden("Forbidden")
    obj = User.objects.get(user_id=ss)
    context = {
        'v': obj
    }
    if request.method == 'POST':
        obj.address = request.POST.get('Address')
        obj.age = request.POST.get('age')
        obj.gender = request.POST.get('gen')
        obj.email = request.POST.get('email')
        obj.name = request.POST.get('nm')
        obj.phone_no = request.POST.get('num')
        raw_pass = request.POST.get('pass', '')
        hashed_pass = make_password(raw_pass)
        obj.password = hashed_pass
        if 'img' in request.FILES:
            myfile = request.FILES['img']
            fs = FileSystemStorage()
            filename = fs.save(myfile.name, myfile)
            obj.photo = filename
        obj.save()
        Login.objects.filter(u_id=ss, type='user').update(username=obj.email, password=hashed_pass)
        return view_pro(request)
    return render(request, 'user/manage_profile.html', context)


def user(request):
    if request.method == 'POST':
        raw_pass = request.POST.get('pass', '')
        hashed_pass = make_password(raw_pass)
        obj = User()
        obj.status = 'pending'
        obj.address = 'pending'
        obj.age = request.POST.get('age')
        obj.gender = request.POST.get('gen')
        obj.email = request.POST.get('email')
        obj.name = request.POST.get('nm')
        obj.phone_no = request.POST.get('pn')
        obj.password = hashed_pass
        myfile = request.FILES['img']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        obj.photo = filename
        obj.save()
        obj1 = Login()
        obj1.username = obj.email
        obj1.password = hashed_pass
        obj1.type = 'user'
        obj1.u_id = obj.user_id
        obj1.save()
        return HttpResponseRedirect('/login/login/')
    return render(request, 'user/user.html')


@admin_required_custom
def approved(request, idd):
    obj = User.objects.get(user_id=idd)
    obj.status = 'approved'
    obj.save()
    return manage_user(request)


@admin_required_custom
def Rejected(request, idd):
    obj = User.objects.get(user_id=idd)
    obj.status = 'rejected'
    obj.save()
    return manage_user(request)


@login_required_custom
def file_view(request):
    ss = request.session["u_id"]
    obj = File.objects.filter(Q(type__iexact='public') | Q(user_id=ss))
    context = {
        'b': obj
    }
    return render(request, 'user/file.html', context)


@login_required_custom
def vi_user(request):
    ss = request.session["u_id"]
    obj = User.objects.filter(user_id=ss)
    obs = User.objects.get(user_id=ss)
    obb = File.objects.filter(user_id=ss)
    context = {
        'mu': obj,
        'vv': obs,
        'b': obb
    }
    return render(request, 'user/profile.html', context)


@login_required_custom
def delt(request, idd):
    ss = request.session["u_id"]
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
    return vi_user(request)


@login_required_custom
def vi_profile(request):
    ss = request.session["u_id"]
    obj = User.objects.filter(user_id=ss)
    obs = User.objects.get(user_id=ss)
    obb = File.objects.filter(Q(type__iexact='public') | Q(user_id=ss))
    context = {
        'mu': obj,
        'vv': obs,
        'b': obb
    }
    return render(request, 'user/profile2.html', context)


@login_required_custom
def setting(request, idd):
    ss = request.session["u_id"]
    if int(idd) != ss:
        return HttpResponseForbidden("Forbidden")
    obj = User.objects.get(user_id=ss)
    context = {
        'ss': obj
    }
    if request.method == 'POST':
        obj.age = request.POST.get('dob')
        obj.email = request.POST.get('email')
        obj.name = request.POST.get('username')
        obj.phone_no = request.POST.get('phone')
        raw_pass = request.POST.get('password', '')
        hashed_pass = make_password(raw_pass)
        obj.password = hashed_pass
        if 'img' in request.FILES:
            myfile = request.FILES['img']
            fs = FileSystemStorage()
            filename = fs.save(myfile.name, myfile)
            obj.photo = filename
        obj.save()
        Login.objects.filter(u_id=ss, type='user').update(username=obj.email, password=hashed_pass)
    return render(request, 'user/settings.html', context)


@login_required_custom
def add_friends(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')

    reqs = Request.objects.filter(Q(user_id=ss) | Q(sender_id=ss)).order_by('-req_id')
    latest_by_other = {}
    for r in reqs:
        other_id = r.sender_id if r.user_id == ss else r.user_id
        if other_id == ss or other_id in latest_by_other:
            continue
        latest_by_other[other_id] = r

    users = User.objects.exclude(user_id=ss).order_by('name')
    af = []
    for u in users:
        r = latest_by_other.get(u.user_id)
        if r is None or r.status == 'rejected':
            af.append({'user': u, 'state': 'none', 'req_id': None})
        elif r.status == 'friend':
            continue
        elif r.status == 'requested':
            if r.user_id == ss:
                af.append({'user': u, 'state': 'sent', 'req_id': r.req_id})
            else:
                af.append({'user': u, 'state': 'received', 'req_id': r.req_id})

    context = {
        'af': af
    }
    return render(request, 'user/view&add friend.html', context)