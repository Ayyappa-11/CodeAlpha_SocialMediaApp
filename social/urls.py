from django.urls import path
from . import views

urlpatterns = [
    path("", views.feed, name="feed"),
    path("people/", views.people_list, name="people_list"),
    path("register/", views.register, name="register"),

    path("post/create/", views.post_create, name="post_create"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
    path("post/<int:pk>/delete/", views.post_delete, name="post_delete"),
    path("post/<int:pk>/like/", views.like_toggle, name="like_toggle"),
    path("post/<int:pk>/comment/", views.comment_create, name="comment_create"),

    path("comment/<int:pk>/delete/", views.comment_delete, name="comment_delete"),

    path("u/<str:username>/", views.profile_view, name="profile_view"),
    path("u/<str:username>/follow/", views.follow_toggle, name="follow_toggle"),
]
