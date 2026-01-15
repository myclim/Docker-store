from django.urls import path
from order.views import OrderCreateView, OrderDetailView, OrderListView, OrderCancelView


app_name = 'order'

urlpatterns = [
    path('create/', OrderCreateView.as_view(), name='order_create'),
    path('list/', OrderListView.as_view(), name='order_list'),
    path('detail/<int:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('cancel/<int:order_pk>/', OrderCancelView.as_view(), name='order_cancel')
]