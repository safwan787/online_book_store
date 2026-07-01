from django.shortcuts import render , redirect
from. forms import *
from. models import*
from django.db.models import Q
from django.contrib.auth import authenticate, login
from django.contrib import messages
from user_app.views import*
# Create your views here.
def add_book(request):
    categories = Category.objects.all()

    if request.method == "POST":
        title = request.POST.get('title')
        author = request.POST.get('author')
        category_id = request.POST.get('category')
        price = request.POST.get('price')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        cat_obj = Category.objects.get(id=category_id)

        Book.objects.create(
            title=title,
            author=author,
            category=cat_obj,
            price=price,
            description=description,
            image=image
        )

        return redirect('book_list')

    return render(request,'add_book.html', {'categories': categories})


def add_category(request):
    if request.method=="POST":
        form=Categoryforms(request.POST)
        if form.is_valid():
            form.save()
        return render(request,'add_category.html',{'form':form})
    else:
        form=Categoryforms
    return render(request,'add_category.html',{'form':form})



def edit_book(request, id): 
    book = Book.objects.get(id=id)
    if request.method == 'POST': 
        form = BookForm(request.POST) 
        if form.is_valid(): 
            book.title = form.cleaned_data['title']
            book.author = form.cleaned_data['author']
            book.category = form.cleaned_data['category']
            book.price = form.cleaned_data['price']
            book.description = form.cleaned_data['description']
            book.save()
            return redirect('book_list')
    else: 
        form = BookForm(initial={
            'title': book.title,
            'author': book.author,
            'category': book.category,
            'price': book.price,
            'description': book.description
        })

    return render(request, 'edit_book.html', {'form': form}) 

def delete_book(request, id):
    book = Book.objects.get(id=id)
    book.delete()
    return redirect('book_list')




def book_list(request):
    q = request.GET.get('q', '').strip()           # search string
    cat = request.GET.get('category', '').strip()  # category name (optional)

    books = Book.objects.all()

    # filter by category name if provided
    if cat:
        books = books.filter(category__category_name__iexact=cat)

    # filter by search string on title or author
    if q:
        books = books.filter(Q(title__icontains=q) | Q(author__icontains=q))

    # order by title
    books = books.order_by('title')

    total_books = Book.objects.count()  # total overall (for admin dashboard)
    context = {
        'books': books,
        'total_books': total_books,
        'q': q,
        'selected_category': cat,
        'categories': Category.objects.all(),  # used in template
    }
    return render(request, 'book_list.html', context)


def dashboard_admin(request):
    # Simple dashboard view that shows total books (and other stats if you want)
    total_books = Book.objects.count()
    total_categories = Category.objects.count()
    total_users = 0
    try:
        from django.contrib.auth.models import User
        total_users = User.objects.count()
    except:
        pass

    context = {
        'total_books': total_books,
        'total_categories': total_categories,
        'total_users': total_users,
    }
    return render(request, 'admin_dashboard.html', context)


def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_superuser:
            login(request, user)
            return redirect('admin_choice_page')   # your admin dashboard url
        else:
            messages.error(request, "Invalid admin credentials!")

    return render(request, "admin_login.html")
