from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm, ProfileForm, TagForm
from .models import Post, Profile, Tag

def home(request):
    return render(request, "eleeeh/home.html")

def user_list(request):
    # select_related("profile") loads each user's profile
    # in the same database query
    users = User.objects.select_related("profile")
    users = users.order_by("username")
    return render(request, "eleeeh/user_list.html", {"users": users})

def post_list(request):
    posts = Post.objects.select_related("author").prefetch_related("tags")
    return render(request, "eleeeh/post_list.html", {"posts": posts})

def user_posts(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    posts = user.posts.select_related("author").prefetch_related("tags")
    return render(
        request,
        "eleeeh/post_list.html",
        {"posts": posts, "author": user},
    )

def post_create(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = user
            post.save()
            form.save_m2m()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm()

    return render(
        request,
        "eleeeh/post_form.html",
        {"form": form, "action": "Create", "author": user},
    )

def post_detail(request, pk):
    post = get_object_or_404(
        Post.objects.select_related("author").prefetch_related("tags"),
        pk=pk,
    )
    return render(request, "eleeeh/post_detail.html", {"post": post})

def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(
        request,
        "eleeeh/post_form.html",
        {"form": form, "action": "Update", "author": post.author},
    )

def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        post.delete()
        return redirect("post_list")
    return render(request, "eleeeh/post_delete.html", {"post": post})

def tag_list(request):
    tags = Tag.objects.all()
    return render(request, "eleeeh/tag_list.html", {"tags": tags})

def tag_create(request):
    if request.method == "POST":
        form = TagForm(request.POST)
        if form.is_valid():
            tag = form.save()
            return redirect("tag_detail", pk=tag.pk)
    else:
        form = TagForm()
    return render(request, "eleeeh/tag_form.html", {"form": form})

def tag_detail(request, pk):
    tag = get_object_or_404(
        Tag.objects.prefetch_related("posts__author"),
        pk=pk,
    )
    return render(request, "eleeeh/tag_detail.html", {"tag": tag})

def profile_create(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if hasattr(user, "profile"):  # one user, one profile only
        return redirect("profile_detail", pk=user.profile.pk)

    if request.method == "POST":
        form = ProfileForm(request.POST)
        if form.is_valid():
            profile = form.save(commit=False)  # not saved yet
            profile.user = user                # link to the user
            profile.save()
            return redirect("profile_detail", pk=profile.pk)
    else:
        form = ProfileForm()

    context = {"form": form, "action": "Create", "owner": user}
    return render(request, "eleeeh/profile_form.html", context)

def profile_detail(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    context = {"profile": profile}
    return render(request, "eleeeh/profile_detail.html", context)

def profile_update(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("profile_detail", pk=profile.pk)
    else:
        form = ProfileForm(instance=profile)

    context = {"form": form, "action": "Update",
               "owner": profile.user}
    return render(request, "eleeeh/profile_form.html", context)

def profile_delete(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    if request.method == "POST":
        profile.delete()
        return redirect("user_list")
    context = {"profile": profile}
    return render(request, "eleeeh/profile_delete.html", context)
