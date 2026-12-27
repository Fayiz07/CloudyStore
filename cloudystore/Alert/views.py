from django.shortcuts import render
from Alert.models import Alert
from datetime import datetime
from cloudystore.decorators import admin_required_custom, login_required_custom


@admin_required_custom
def alert(request):
    if request.method == 'POST':
        obj = Alert()
        obj.alert = request.POST.get('mn')
        obj.date = datetime.now()
        obj.time = datetime.now()
        obj.save()
    return render(request, 'Alert/alert.html')


@login_required_custom
def view_alert(request):
    obj = Alert.objects.all()
    context = {
        'a': obj
    }
    return render(request, 'Alert/view_alert.html', context)