from django.contrib.auth.hashers import check_password, make_password
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponseRedirect
from django.shortcuts import render
from cloudystore.decorators import admin_required_custom, login_required_custom
from login.models import Login
from user.models import User
from File.models import File


@admin_required_custom
def admin_home(request):
    return render(request, 'temp/admin_home.html')


def index(request):
    return render(request, 'temp/index.html')


@login_required_custom
def user_home(request):
    return render(request, 'temp/user_home.html')


def logout_view(request):
    request.session.flush()
    return HttpResponseRedirect('/temp/index/')


def signup(request):
    return render(request, 'temp/signup.html')


@login_required_custom
def search_file(request):
    ss = request.session.get("u_id")
    if request.method == 'POST':
        vv = request.POST.get('lop', '')
        obj = File.objects.filter(file_name__icontains=vv, type__iexact='Public')
        context = {
            'fsea': obj
        }
        return render(request, 'File/Search file.html', context)
    return render(request, 'File/Search file.html')


def user(request):
    if request.method == 'POST':
        raw_pass = request.POST.get('pass', '')
        hashed_pass = make_password(raw_pass)
        obj = User()
        obj.status = 'pending'
        obj.address = 'pending'
        obj.age = request.POST.get('age')
        obj.gender = 'pending'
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
        return HttpResponseRedirect('/temp/log/')
    return render(request, 'temp/signup.html')


def login(request):
    if request.method == "POST":
        if 'register' in request.POST:
            raw_pass = request.POST.get('pass', '')
            hashed_pass = make_password(raw_pass)
            obj = User()
            obj.status = 'pending'
            obj.address = 'pending'
            obj.age = request.POST.get('age')
            obj.gender = 'pending'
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
            return HttpResponseRedirect('/temp/log/')
        elif 'log' in request.POST:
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
            return render(request, 'temp/signup.html', context)
    return render(request, 'temp/signup.html')