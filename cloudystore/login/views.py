from django.contrib.auth.hashers import check_password, make_password
from django.http import HttpResponseRedirect
from django.shortcuts import render
from login.models import Login


def login(request):
    if request.method == "POST":
        username = request.POST.get("un", "")
        password = request.POST.get("ps", "")
        for ob in Login.objects.filter(username=username):
            matched = check_password(password, ob.password)
            if not matched and not ob.password.startswith(('pbkdf2_', 'argon2$', 'bcrypt$')) and ob.password == password:
                ob.password = make_password(password)
                ob.save()
                matched = True
            if matched:
                request.session["u_id"] = ob.u_id
                request.session["u_type"] = ob.type
                if ob.type == "admin":
                    return HttpResponseRedirect('/temp/admin_home/')
                elif ob.type == "user":
                    return HttpResponseRedirect('/temp/user_home/')
        context = {
            'msg': "username or password incorrect.....please try again.....!",
        }
        return render(request, 'login/login.html', context)
    return render(request, 'login/login.html')