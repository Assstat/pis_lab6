from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.http import Http404
from django.shortcuts import redirect, render

from .models import Article


def archive(request):
    posts = Article.objects.select_related('author').order_by('-created_date', '-pk')
    return render(request, 'archive.html', {'posts': posts})


def get_article(request, article_id):
    try:
        post = Article.objects.select_related('author').get(id=article_id)
    except Article.DoesNotExist as exc:
        raise Http404('Статья не найдена') from exc
    return render(request, 'article.html', {'post': post})


def create_post(request):
    if not request.user.is_authenticated:
        raise Http404

    form = {'title': '', 'text': '', 'errors': []}
    if request.method == 'POST':
        form['title'] = request.POST.get('title', '').strip()
        form['text'] = request.POST.get('text', '').strip()

        if not form['title'] or not form['text']:
            form['errors'].append('Заполни название и текст статьи.')
        if form['title'] and Article.objects.filter(title__iexact=form['title']).exists():
            form['errors'].append('Статья с таким названием уже существует.')

        if not form['errors']:
            post = Article.objects.create(
                title=form['title'],
                text=form['text'],
                author=request.user,
            )
            return redirect('get_article', article_id=post.pk)

    return render(request, 'create_post.html', {'form': form})


def register(request):
    form = {'username': '', 'email': '', 'errors': []}
    if request.method == 'POST':
        form['username'] = request.POST.get('username', '').strip()
        form['email'] = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not form['username'] or not form['email'] or not password:
            form['errors'].append('Заполни логин, email и пароль.')
        if form['username'] and User.objects.filter(username__iexact=form['username']).exists():
            form['errors'].append('Пользователь с таким логином уже зарегистрирован.')

        if not form['errors']:
            User.objects.create_user(
                username=form['username'],
                email=form['email'],
                password=password,
            )
            messages.success(request, 'Регистрация прошла успешно. Теперь войди в аккаунт.')
            return redirect('login')

    return render(request, 'register.html', {'form': form})


def login_view(request):
    form = {'username': '', 'errors': []}
    if request.method == 'POST':
        form['username'] = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not form['username'] or not password:
            form['errors'].append('Заполни логин и пароль.')
        else:
            user = authenticate(request, username=form['username'], password=password)
            if user is None:
                form['errors'].append('Не удалось войти: проверь логин и пароль.')
            else:
                login(request, user)
                messages.success(request, 'Вход выполнен.')
                return redirect('archive')

    return render(request, 'login.html', {'form': form})
