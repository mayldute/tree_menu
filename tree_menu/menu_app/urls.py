from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.home, name='products'),  # Stub for testing
    path('products/laptops/', views.home, name='laptops'),  # Stub for testing
    path('products/phones/', views.home, name='phones'),  # Stub for testing
]