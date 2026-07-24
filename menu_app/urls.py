from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalog/", views.home, name="catalog"),
    path("catalog/books/", views.home, name="books"),
]
