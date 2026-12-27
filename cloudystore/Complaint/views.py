from django.shortcuts import render
from Complaint.models import Complaint
from datetime import datetime
from cloudystore.decorators import admin_required_custom, login_required_custom


@login_required_custom
def complaint(request):
    ss = request.session["u_id"]
    if request.method == 'POST':
        obj = Complaint()
        obj.complaint = request.POST.get('complaint')
        obj.date = datetime.today()
        obj.time = datetime.now()
        obj.user_id = ss
        obj.reply = 'pending'
        obj.save()
    return render(request, 'Complaint/complaint1.html')


@admin_required_custom
def reply(request, idd):
    if request.method == 'POST':
        obj = Complaint.objects.get(complaint_id=idd)
        obj.reply = request.POST.get('Reply')
        obj.save()
        return view_admin_complaint(request)
    return render(request, 'Complaint/reply.html')


@login_required_custom
def complaint_reply(request):
    ss = request.session["u_id"]
    obj = Complaint.objects.filter(user_id=ss)
    context = {
        'view': obj
    }
    return render(request, 'Complaint/complaintreply.html', context)


@login_required_custom
def viewreply(request):
    ss = request.session["u_id"]
    obj = Complaint.objects.filter(user_id=ss)
    context = {
        'rep': obj
    }
    return render(request, 'Complaint/view reply.html', context)


@admin_required_custom
def view_admin_complaint(request):
    obj = Complaint.objects.all()
    context = {
        'view': obj
    }
    return render(request, 'Complaint/view complaint & reply.html', context)
