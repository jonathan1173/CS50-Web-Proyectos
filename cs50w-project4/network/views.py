from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import JsonResponse
from django.core.paginator import Paginator

from .models import User
from .models import (Post as PostModel, User)
from datetime import datetime
import json


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password.",
                "update": False
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match.",
                "update": False
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken.",
                "update": False
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


def paginar_posts(request, queryset):
    paginator = Paginator(queryset.order_by('-timestamp'), 10)  
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def index(request):
    posts = PostModel.objects.all()
    page_obj = paginar_posts(request, posts)
    return render(request, "network/index.html", {"page_obj": page_obj})


def post(request):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return render(request, "network/login.html", {
                "message": "Debes iniciar sesión para publicar.",
                "update": False
            })
        content = request.POST.get("post", "").strip()
        if not content:
            return render(request, "network/index.html", {
                "message": "El post no puede estar vacío.",
                "page_obj": paginar_posts(request, PostModel.objects.all()),
                "update": False
            })
        nuevo_post = PostModel(user=request.user, content=content, timestamp=datetime.now())
        nuevo_post.save()
        return render(request, "network/index.html", {
            "message": "Post creado exitosamente.",
            "page_obj": paginar_posts(request, PostModel.objects.all()),
            "update": True
        })
    else:
        return render(request, "network/index.html", {
            "page_obj": paginar_posts(request, PostModel.objects.all())
        })


def profile(request, username):
    user_profile = get_object_or_404(User, username=username)
    posts = PostModel.objects.filter(user=user_profile)
    page_obj = paginar_posts(request, posts)
    
    context = {
        "user_profile": user_profile,
        "page_obj": page_obj,
        "followers": user_profile.followers.count(),
        "following": user_profile.following.count(),
        "is_following": request.user in user_profile.followers.all(),
    }
    return render(request, "network/profile.html", context)


def follow(request, username):

    if request.method == "POST":
        user_profile = get_object_or_404(User, username=username)
        user_current = request.user

        if user_current in user_profile.followers.all():
            user_profile.followers.remove(user_current)
            user_current.following.remove(user_profile)
        else:
            user_profile.followers.add(user_current)
            user_current.following.add(user_profile)

        return redirect('profile', username=username)
    else:
        return render(request, "network/profile.html", {"message": "Método de solicitud no válido."})


def edit_post(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            post_id = data.get("post_id")
            new_content = data.get("content")

            post = PostModel.objects.get(id=post_id)
            post.content = new_content
            post.save()

            return JsonResponse({"success": True})
        except PostModel.DoesNotExist:
            return JsonResponse({"success": False, "error": "Post no encontrado"}, status=404)
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

    return JsonResponse({"success": False, "error": "Método no permitido"}, status=405)


@login_required
def post_like(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            post_id = data.get("post_id")
            post = PostModel.objects.get(id=post_id)

            if post.likes.filter(id=request.user.id).exists():
                post.likes.remove(request.user)
                is_liked = False
            else:
                post.likes.add(request.user)
                is_liked = True

            return JsonResponse({
                "success": True,
                "likes_count": post.likes.count(),
                "is_liked": is_liked
            })

        except PostModel.DoesNotExist:
            return JsonResponse({"success": False, "error": "Post no encontrado"}, status=404)
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

    return JsonResponse({"success": False, "error": "Método no permitido"}, status=405)


def following(request):
    if not request.user.is_authenticated:
        return render(request, "network/login.html", {
            "message": "Debes iniciar sesión para ver esta página.",
            "update": False
        })

    following = request.user.following.all()
    posts = PostModel.objects.filter(user__in=following)
    page_obj = paginar_posts(request, posts)
    return render(request, "network/following.html", {"page_obj": page_obj})
    