"""
Populates the database with sample users, posts, comments, likes, and
follows for demo/grading purposes.

Usage:
    python manage.py shell < seed_data.py
"""
from django.contrib.auth.models import User
from social.models import Profile, Post, Comment, Like, Follow

if not User.objects.filter(username="admin").exists():
    User.objects.create_superuser("admin", "admin@example.com", "admin12345")
    print("Superuser created -> username: admin, password: admin12345")

USERS = [
    ("alex", "Just here for the memes."),
    ("priya", "Coffee, code, repeat."),
    ("sam", "Photography enthusiast."),
    ("nina", "Building things on weekends."),
]

if not User.objects.filter(username="alex").exists():
    created_users = []
    for username, bio in USERS:
        user = User.objects.create_user(username=username, password="ZxT9mQp2vL")
        Profile.objects.create(user=user, bio=bio)
        created_users.append(user)
    print(f"{len(created_users)} demo users created (password for all: ZxT9mQp2vL).")

    alex, priya, sam, nina = created_users

    # Follows
    Follow.objects.create(follower=alex, following=priya)
    Follow.objects.create(follower=alex, following=sam)
    Follow.objects.create(follower=priya, following=alex)
    Follow.objects.create(follower=priya, following=nina)
    Follow.objects.create(follower=sam, following=alex)
    Follow.objects.create(follower=nina, following=priya)
    print("Follow relationships created.")

    # Posts
    p1 = Post.objects.create(author=priya, content="Shipped a new feature today. Feeling good about it.")
    p2 = Post.objects.create(author=sam, content="Golden hour shots hit different.")
    p3 = Post.objects.create(author=alex, content="Anyone else's Monday going sideways?")
    p4 = Post.objects.create(author=nina, content="Weekend project: built a tiny mechanical keyboard from scratch.")
    print("4 demo posts created.")

    # Likes
    Like.objects.create(user=alex, post=p1)
    Like.objects.create(user=sam, post=p1)
    Like.objects.create(user=priya, post=p2)
    Like.objects.create(user=nina, post=p4)
    Like.objects.create(user=alex, post=p4)
    print("Demo likes created.")

    # Comments
    Comment.objects.create(post=p1, author=alex, content="Nice! What did you ship?")
    Comment.objects.create(post=p2, author=priya, content="Stunning shot.")
    Comment.objects.create(post=p4, author=sam, content="That's awesome, send pics of the build process!")
    print("Demo comments created.")
else:
    print("Demo users already exist, skipping seed.")
