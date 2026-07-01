from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required 
from django.contrib import messages 
from django.http import HttpResponse
from admin_app.models import *
from .models import UserProfile

# Create your views here.
def Register_user(request):
    if request.method=="POST":
        username=request.POST['username']
        email = request.POST['email'] 
        password = request.POST['password'] 
        confirm_password = request.POST['confirm_password']  
        if password != confirm_password: 
           return render(request, 'register.html', {'error': 'Passwords do not match!'}) 
        if User.objects.filter(username=username).exists(): 
          return render(request, 'register.html', {'error': 'Username already taken!'})
        user=User.objects.create_user(username=username,email=email,password=password)
        user.save()
        return redirect(login_user)
    return render(request, 'register.html')
def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            if user.is_superuser:
                return redirect('admin_choice_page')
            else:
                return redirect('userindex')   # FIXED HERE

        else:
            messages.error(request, "Invalid username or password!")
            return render(request, 'login.html')

    return render(request, 'login.html')

@login_required(login_url='login_user')
def dashboard1(request):
    return render(request,'dashboard.html')

def logout_user(request):
    logout(request) 
    return redirect('login_user')


def userindex(request):
    cat = Category.objects.all()
    books = Book.objects.all()

    selected = request.GET.get("category", "")

    if selected:
        books = books.filter(category__category_name__iexact=selected)

    return render(request, 'user_page.html', {
        'books': books,
        'cat': cat,
        'selected_category': selected
    })


def welcome(request):
    return render(request, 'welcome.html')


def admin_choice_page(request):
    return render(request, 'admin_choice.html')



def Register_user(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            return render(request, 'register.html', {'error': 'Passwords do not match!'})

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        # Create empty profile
        UserProfile.objects.create(user=user)

        return redirect('login_user')
    return render(request, 'register.html')
@login_required(login_url='login_user')
def edit_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        # UPDATE USER FIELDS
        request.user.username = request.POST.get('username')
        request.user.email = request.POST.get('email')
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.save()

        # UPDATE PROFILE FIELDS
        profile.age = request.POST.get('age')
        profile.gender = request.POST.get('gender')
        profile.phone = request.POST.get('phone')
        profile.address = request.POST.get('address')
        profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('dashboard1')

    return render(request, 'edit_profile.html', {
        'user': request.user,
        'profile': profile
    })
