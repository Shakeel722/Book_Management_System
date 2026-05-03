
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login,logout
from .forms import BookForm
from django.contrib.auth.decorators import login_required
from .models import Book

def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('/login/')
    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})




def user_logout(request):
    logout(request)
    return redirect('/')




@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user   # 🔥 IMPORTANT
            book.save()
            return redirect('/')
    else:
        form = BookForm()

    return render(request, 'add_book.html', {'form': form})




def view_books(request):
    books = Book.objects.all().order_by('-id')
    return render(request, 'view_books.html', {'books': books})

from django.shortcuts import get_object_or_404

@login_required
def edit_book(request, id):
    book = get_object_or_404(Book, id=id)

    # 🔒 Only owner can edit
    if book.owner != request.user:
        return redirect('/books/')

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('/books/')
    else:
        form = BookForm(instance=book)

    return render(request, 'edit_book.html', {'form': form})


@login_required
def delete_book(request, id):
    book = get_object_or_404(Book, id=id)

    # 🔒 Only owner can delete
    if book.owner != request.user:
        return redirect('/books/')

    book.delete()
    return redirect('/books/')


from django.db.models import Q

def view_books(request):
    query = request.GET.get('q')

    if query:
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query)
        )
    else:
        books = Book.objects.all()

    return render(request, 'view_books.html', {
        'books': books,
        'query': query
    })

def my_books(request):
    books = Book.objects.filter(owner=request.user)
    return render(request, 'view_books.html', {'books': books})