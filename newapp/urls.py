from django.urls import path
from . import views

urlpatterns = [
    # Core pages
    path('', views.index, name='index'),
    path('shop/', views.shop, name='shop'),
    path('contact/', views.contact, name='contact'),
    path('testimonial/', views.testimonial, name='testimonial'),
    path('order-detail/', views.order_detail, name='order_detail'),

    # Shop detail & search
    path('shop_detail/<int:product_id>/', views.shop_detail, name='shop_detail'),
    path('shop_detail/<int:product_id>/add_review/', views.add_user_review, name='add_user_review'),
    path('search_item/', views.search_item, name='search_item'),

    # Auth
    path('register', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout', views.logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('f_password', views.f_password, name='f_password'),
    path('confirm_password', views.confirm_password, name='confirm_password'),

    # Cart
    path('cart/', views.cart, name='cart'),
    path('add_to_cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart_plus/<int:id>/', views.cart_plus, name='cart_plus'),
    path('cart_minus/<int:id>/', views.cart_minus, name='cart_minus'),
    path('delete_cart/<int:id>/', views.delete_cart, name='delete_cart'),

    # Checkout & Payments
    path('chackout/', views.chackout, name='chackout'),
    path('razorpay/callback/', views.razorpay_callback, name='razorpay_callback'),
    path('razorpay/cod/', views.razorpay_cod, name='razorpay_cod'),
    path('payment-success/<int:order_id>/', views.payment_success_view, name='payment_success'),

    # Wishlist
    path('wishlists', views.wishlists, name='wishlists'),
    path('add_wishlist/<int:id>', views.add_wishlist, name='add_wishlist'),
    path('wishlist/remove/<int:id>', views.remove_wishlist, name='remove_wishlist'),
]