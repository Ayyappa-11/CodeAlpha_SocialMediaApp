from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.http import JsonResponse, HttpResponseNotAllowed
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Profile, Post, Comment, Like, Follow


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            messages.success(request, "Account created successfully.")
            return redirect("feed")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def feed(request):
    """
    Shows posts from people the current user follows, plus their own posts.
    Uses select_related/prefetch_related to avoid N+1 queries as the
    platform grows -- this is the kind of thing that's invisible with 5
    test posts and crippling with 5,000.
    """
    following_ids = Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    posts = (
        Post.objects.filter(author_id__in=list(following_ids) + [request.user.id])
        .select_related("author", "author__profile")
        .prefetch_related("likes")
    )
    liked_post_ids = set(
        Like.objects.filter(user=request.user, post__in=posts).values_list("post_id", flat=True)
    )
    for post in posts:
        post.liked_by_user = post.id in liked_post_ids

    return render(request, "social/feed.html", {"posts": posts})


def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = profile_user.posts.select_related("author").prefetch_related("likes")

    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()

    if request.user.is_authenticated:
        liked_post_ids = set(
            Like.objects.filter(user=request.user, post__in=posts).values_list("post_id", flat=True)
        )
    else:
        liked_post_ids = set()
    for post in posts:
        post.liked_by_user = post.id in liked_post_ids

    return render(request, "social/profile.html", {
        "profile_user": profile_user,
        "posts": posts,
        "is_following": is_following,
    })


@login_required
def people_list(request):
    """Lists all users except the current one, so there's a way to
    discover accounts to follow without already knowing a username."""
    following_ids = set(
        Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    )
    users = User.objects.exclude(pk=request.user.pk).select_related("profile")
    for u in users:
        u.is_followed = u.id in following_ids

    return render(request, "social/people_list.html", {"people": users})


@login_required
def post_create(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    content = request.POST.get("content", "").strip()
    image = request.FILES.get("image")

    if not content and not image:
        messages.error(request, "Post can't be empty.")
        return redirect("feed")

    if len(content) > 2000:
        messages.error(request, "Post is too long (max 2000 characters).")
        return redirect("feed")

    Post.objects.create(author=request.user, content=content, image=image)
    messages.success(request, "Posted!")
    return redirect("feed")


def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related("author"), pk=pk)
    comments = post.comments.select_related("author")
    post.liked_by_user = post.is_liked_by(request.user)
    return render(request, "social/post_detail.html", {"post": post, "comments": comments})


@login_required
@require_POST
def post_delete(request, pk):
    # Ownership check: only the author can delete their own post.
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.info(request, "Post deleted.")
    return redirect("feed")


@login_required
@require_POST
def comment_create(request, pk):
    post = get_object_or_404(Post, pk=pk)
    content = request.POST.get("content", "").strip()

    if not content:
        messages.error(request, "Comment can't be empty.")
        return redirect("post_detail", pk=pk)
    if len(content) > 500:
        messages.error(request, "Comment is too long (max 500 characters).")
        return redirect("post_detail", pk=pk)

    Comment.objects.create(post=post, author=request.user, content=content)
    return redirect("post_detail", pk=pk)


@login_required
@require_POST
def comment_delete(request, pk):
    # Ownership check: only the comment's author can delete it.
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    post_pk = comment.post_id
    comment.delete()
    return redirect("post_detail", pk=post_pk)


@login_required
@require_POST
def like_toggle(request, pk):
    """
    Toggle like/unlike. Relies on the DB-level unique_together constraint
    as the source of truth -- if a duplicate request somehow slips through
    application logic, the database itself rejects the second insert
    rather than silently double-counting.
    """
    post = get_object_or_404(Post, pk=pk)
    like = Like.objects.filter(user=request.user, post=post).first()

    if like:
        like.delete()
        liked = False
    else:
        try:
            with transaction.atomic():
                Like.objects.create(user=request.user, post=post)
            liked = True
        except IntegrityError:
            # Another request beat us to it -- already liked, treat as success.
            liked = True

    return JsonResponse({"liked": liked, "like_count": post.like_count()})


@login_required
@require_POST
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)

    if target == request.user:
        return JsonResponse({"error": "You can't follow yourself."}, status=400)

    follow = Follow.objects.filter(follower=request.user, following=target).first()

    if follow:
        follow.delete()
        following = False
    else:
        try:
            with transaction.atomic():
                Follow.objects.create(follower=request.user, following=target)
            following = True
        except IntegrityError:
            following = True

    return JsonResponse({
        "following": following,
        "follower_count": target.profile.follower_count(),
    })
