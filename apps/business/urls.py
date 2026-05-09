from django.urls import path
from .views import ProductListView, CreateProductView, OrderListView, AdminOnlyView, CreateOrderView

urlpatterns = [
    path('products/', ProductListView.as_view(), name='product-list'),
    path('products/create/', CreateProductView.as_view(), name='create-product'),
    path('orders/', OrderListView.as_view(), name='order-list'),
    path('orders/create/', CreateOrderView.as_view(), name='create-order'),
    path('admin-only/', AdminOnlyView.as_view(), name='admin-only'),
]
