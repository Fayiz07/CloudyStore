from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import render

from user.models import User
from request.models import Request
import datetime


def accepted_request(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    reqs = Request.objects.filter(status='friend').filter(Q(user_id=ss) | Q(sender_id=ss))
    seen_ids = set()
    friends_list = []
    for req in reqs:
        other_id = req.sender_id if req.user_id == ss else req.user_id
        if other_id == ss or other_id in seen_ids:
            continue
        other_user = User.objects.filter(user_id=other_id).first()
        if other_user:
            seen_ids.add(other_id)
            friends_list.append({
                'req_id': req.req_id,
                'friend': other_user,
                'date': req.date,
                'status': req.status,
            })
    context = {
        'ar': friends_list
    }
    return render(request, 'request/accepted_request.html', context)


def manage_request(request):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    reqs = Request.objects.filter(sender_id=ss).exclude(user_id=ss).order_by('-req_id')
    seen_ids = set()
    unique_reqs = []
    for req in reqs:
        if req.user_id not in seen_ids:
            seen_ids.add(req.user_id)
            unique_reqs.append(req)
    context = {
        'mr': unique_reqs
    }
    return render(request, 'request/manage_request.html', context)


def accept(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = Request.objects.filter(req_id=idd, sender_id=ss).first()
    if obj:
        obj.status = 'friend'
        obj.save()
    if request.GET.get('next') == 'add_frnd':
        return HttpResponseRedirect('/user/add_frnd/')
    return manage_request(request)


def reject(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = Request.objects.filter(req_id=idd, sender_id=ss).first()
    if obj:
        obj.status = 'rejected'
        obj.save()
    if request.GET.get('next') == 'add_frnd':
        return HttpResponseRedirect('/user/add_frnd/')
    return manage_request(request)


def unfriend(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    obj = Request.objects.filter(req_id=idd).filter(Q(user_id=ss) | Q(sender_id=ss)).first()
    if obj:
        obj.status = 'rejected'
        obj.save()
    return accepted_request(request)


def request(request, idd):
    ss = request.session.get("u_id")
    if not ss:
        return HttpResponseRedirect('/login/login/')
    target_id = int(idd)
    if target_id == ss:
        return HttpResponseRedirect('/user/add_frnd/')
    existing = Request.objects.filter(
        Q(user_id=ss, sender_id=target_id) | Q(user_id=target_id, sender_id=ss)
    ).order_by('-req_id').first()
    if existing is None:
        obj = Request()
        obj.user_id = ss
        obj.receiver_id = 1
        obj.sender_id = target_id
        obj.status = "requested"
        obj.date = datetime.datetime.today()
        obj.time = datetime.datetime.now()
        obj.save()
    elif existing.status == 'rejected':
        existing.user_id = ss
        existing.receiver_id = 1
        existing.sender_id = target_id
        existing.status = "requested"
        existing.date = datetime.datetime.today()
        existing.time = datetime.datetime.now()
        existing.save()
    return HttpResponseRedirect('/user/add_frnd/')

