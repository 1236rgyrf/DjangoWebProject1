from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import BootstrapAuthenticationForm


urlpatterns = [
    path("", views.home, name="home"),
    path("links/", views.links, name="links"),
    path("blog/", views.blog, name="blog"),
    path("blog/<int:id>/", views.blogpost, name="blogpost"),
    path("newpost/", views.newpost, name="newpost"),
    path("videos/", views.videopost, name="videopost"),
    path("pool/", views.pool, name="pool"),
    path("registration/", views.registration, name="registration"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="app/login.html",
            authentication_form=BootstrapAuthenticationForm,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
