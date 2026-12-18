from django.urls import path
from .views import OrderView, OrderCancelAPIView, OrderStatusUpdateAPIView

urlpatterns = [
    path('', OrderView.as_view(), name='order-list'),
    path('<int:pk>', OrderView.as_view(), name='order-detail'),
    path("<int:pk>/cancel", OrderCancelAPIView.as_view(), name="order-cancel"),
    path("<int:pk>/status", OrderStatusUpdateAPIView.as_view(), name="order-status-update"),
]