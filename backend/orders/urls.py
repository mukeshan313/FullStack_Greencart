"""URL routes for order management."""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.OrderListView.as_view(), name='order-list'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('place/', views.PlaceOrderView.as_view(), name='place-order'),
    path('<int:pk>/cancel/', views.CancelOrderView.as_view(), name='cancel-order'),
    # Admin endpoints
    path('admin/', views.AdminOrderListView.as_view(), name='admin-order-list'),
    path('admin/<int:pk>/', views.AdminOrderUpdateView.as_view(), name='admin-order-update'),
]
