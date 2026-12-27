from django.shortcuts import render
from Comment.models import Comment
from datetime import datetime
from cloudystore.decorators import login_required_custom


@login_required_custom
def comment(request):
    ss = request.session["u_id"]
    if request.method == 'POST':
        obj = Comment()
        obj.date = datetime.now()
        obj.time = datetime.now()
        obj.comment = request.POST.get('Comment')
        obj.user_id = ss
        obj.save()
    return render(request, 'Comment/comment.html')
