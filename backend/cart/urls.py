"""URL routes for cart management."""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.CartView.as_view(), name='cart'),
    path('<int:pk>/', views.CartItemView.as_view(), name='cart-item'),
    path('clear/', views.ClearCartView.as_view(), name='cart-clear'),
]
