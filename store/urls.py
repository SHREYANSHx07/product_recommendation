from django.urls import path
from . import views

urlpatterns = [
    # Product views
    path('', views.product_list, name='product_list'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    
    # Cart functionality
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart-item/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('remove-cart-item/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    
    # Checkout and orders
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_list, name='order_list'),
    path('order/<uuid:order_id>/', views.order_detail, name='order_detail'),
    
    # Reviews and feedback
    path('product/<int:product_id>/review/', views.add_review, name='add_review'),
    path('product/<int:product_id>/like/', views.like_product, name='like_product'),
    path('product/<int:product_id>/dislike/', views.dislike_product, name='dislike_product'),
    
    # Recommendations
    path('recommendations/', views.recommendations_view, name='recommendations'),
    
    # Authentication URLs
    path('register/', views.user_register, name='user_register'),
    path('login/', views.user_login, name='user_login'),
    path('logout/', views.user_logout, name='user_logout'),
    path('profile/', views.user_profile, name='user_profile'),
] 