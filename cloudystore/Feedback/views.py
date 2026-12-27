from django.shortcuts import render
from Feedback.models import Feedback
from datetime import datetime
from cloudystore.decorators import admin_required_custom, login_required_custom


@login_required_custom
def feedback(request):
    ss = request.session["u_id"]
    if request.method == 'POST':
        obj = Feedback()
        obj.feedback = request.POST.get('feedback')
        obj.date = datetime.today()
        obj.time = datetime.now()
        obj.user_id = ss
        obj.save()
    return render(request, 'Feedback/feedback1.html')


@admin_required_custom
def view_feedback(request):
    obj = Feedback.objects.all()
    context = {
        'feed': obj
    }
    return render(request, 'Feedback/view feedback.html', context)