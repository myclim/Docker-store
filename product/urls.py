from django.urls import path
from product.views import *



app_name = 'product'

urlpatterns = [
    path('detail/<slug:slug>/', ProductDetailView.as_view(), name='detail'),
    path('create/', ProductCreateView.as_view(), name='create'),
    path('update/<slug:slug>/', ProductUpdateView.as_view(), name='update'),
    path('delete/<slug:slug>/', ProductDeleteView.as_view(), name='delete'),
    path('favorite/<int:product_id>/', FavoriteView.as_view(), name='favorite')
]