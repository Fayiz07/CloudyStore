from django.db.models import Q
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render

from chat.models import Chat
from request.models import Request
from user.models import User


def _get_accepted_friend_ids(uid):
    accepted_reqs = Request.objects.filter(
        status='friend'
    ).filter(Q(user_id=uid) | Q(sender_id=uid))
    friend_ids = set()
    for req in accepted_reqs:
        other_id = req.sender_id if req.user_id == uid else req.user_id
        if other_id != uid:
            friend_ids.add(other_id)
    return friend_ids


def chat_home(request, friend_id=None):
    uid = request.session.get("u_id")
    if not uid:
        return HttpResponseRedirect('/login/login/')

    try:
        current_user = User.objects.get(user_id=uid)
    except User.DoesNotExist:
        return HttpResponseRedirect('/login/login/')

    friend_ids = _get_accepted_friend_ids(uid)
    friends = User.objects.filter(user_id__in=friend_ids).order_by('name')

    active_friend = None
    messages = []

    if friend_id is not None:
        if friend_id not in friend_ids:
            return HttpResponseRedirect('/chat/')
        active_friend = User.objects.get(user_id=friend_id)

        if request.method == 'POST':
            msg_text = request.POST.get('message', '').strip()
            if msg_text:
                Chat.objects.create(
                    sender=current_user,
                    receiver=active_friend,
                    message=msg_text,
                )
            return HttpResponseRedirect(f'/chat/{active_friend.user_id}/')

        messages = Chat.objects.filter(
            (Q(sender=current_user) & Q(receiver=active_friend))
            | (Q(sender=active_friend) & Q(receiver=current_user))
        ).order_by('timestamp', 'chat_id')

    context = {
        'current_user': current_user,
        'friends': friends,
        'active_friend': active_friend,
        'messages': messages,
    }
    return render(request, 'chat/chat.html', context)


def chat_messages(request, friend_id):
    uid = request.session.get("u_id")
    if not uid:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    friend_ids = _get_accepted_friend_ids(uid)
    if friend_id not in friend_ids:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    try:
        after_id = int(request.GET.get('after', 0))
    except (TypeError, ValueError):
        after_id = 0

    qs = Chat.objects.filter(
        (Q(sender_id=uid) & Q(receiver_id=friend_id))
        | (Q(sender_id=friend_id) & Q(receiver_id=uid)),
        chat_id__gt=after_id,
    ).order_by('timestamp', 'chat_id')

    data = [
        {
            'id': m.chat_id,
            'sender_id': m.sender_id,
            'message': m.message,
            'timestamp': m.timestamp.strftime('%b %d, %H:%M'),
        }
        for m in qs
    ]
    return JsonResponse({'messages': data})
