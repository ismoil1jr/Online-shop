from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('category/<slug:slug>/', views.category_products, name='category_products'),
    path('search/', views.search_products, name='search'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('add-review/<int:product_id>/', views.add_review, name='add_review'),
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),
    path('order/', views.order, name='order'),
    path('place-order/', views.place_order, name='place_order'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('like/<int:product_id>/', views.toggle_like, name='toggle_like'),
    path('debug/likes/', views.debug_likes, name='debug_likes'),
    path('test/likes/', views.test_likes, name='test_likes'),
    
]
