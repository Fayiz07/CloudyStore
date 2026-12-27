from django.shortcuts import render
from Friends.models import Friends
from cloudystore.decorators import login_required_custom


@login_required_custom
def friends(request):
    ss = request.session["u_id"]
    if request.method == 'POST':
        obj = Friends()
        obj.friend_name = request.POST.get('nm')
        obj.email = request.POST.get('email')
        obj.gender = request.POST.get('gen')
        obj.age = request.POST.get('age')
        obj.address = request.POST.get('Address')
        obj.status = 'pending'
        obj.user_id = ss
        obj.save()
    return render(request, 'Friends/friends.html')


@login_required_custom
def add_friends(request):
    ss = request.session["u_id"]
    obj = Friends.objects.filter(user_id=ss)
    context = {
        'af': obj
    }
    return render(request, 'Friends/view&add friend.html', context)


@login_required_custom
def accept_friends(request):
    ss = request.session["u_id"]
    obj = Friends.objects.filter(user_id=ss)
    context = {
        'vaf': obj
    }
    return render(request, 'Friends/view accepted friend.html', context)


@login_required_custom
def view_accepted(request):
    ss = request.session["u_id"]
    obj = Friends.objects.filter(status='accepted', user_id=ss)
    context = {
        'vaf': obj
    }
    return render(request, 'Friends/view_accepted.html', context)


@login_required_custom
def accept(request, idd):
    ss = request.session["u_id"]
    obj = Friends.objects.filter(friend_id=idd, user_id=ss).first()
    if obj:
        obj.status = 'accepted'
        obj.save()
    return accept_friends(request)


@login_required_custom
def reject(request, idd):
    ss = request.session["u_id"]
    obj = Friends.objects.filter(friend_id=idd, user_id=ss).first()
    if obj:
        obj.status = 'rejected'
        obj.save()
    return accept_friends(request)