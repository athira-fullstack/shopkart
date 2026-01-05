from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # existing home
    # New URL for category page
    path('category/<str:category_name>/',
         views.category_products, name='category_products'),

    path("search/", views.search, name="search"),



    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/success/", views.checkout_success, name="checkout_success"),

    path("place-order/", views.place_order, name="place_order"),
    path("order-success/", views.order_success, name="order_success"),
    path("orders/", views.orders, name="orders"),
    path("buy-now/<int:product_id>/", views.buy_now, name="buy_now"),
    path("place-buy-now-order/", views.place_buy_now_order, name="place_buy_now_order"),






    # 🛒 Add to cart URL
    path('add-to-cart/<int:product_id>/',
         views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/remove/<int:item_id>/',
         views.remove_from_cart, name='remove_from_cart'),
    path('update-cart-quantity/<int:item_id>/',
         views.update_cart_quantity, name='update_cart_quantity'),




    # ... your other URLs ...
    path("toggle-wishlist/", views.toggle_wishlist, name="toggle_wishlist"),
    path('My-Wishlist/', views.wishlist_view, name='wishlist'),
    path("remove-from-wishlist/", views.remove_from_wishlist,
         name="remove_from_wishlist"),



    # urls.py
    path('login/', views.login_view, name='login'),
    # intermediate new user page
    path('new_user/', views.new_user, name='new_user'),
    path('password_login/', views.password_login, name='password_login'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('password_reset/', views.password_reset, name='password_reset'),
    # register/create account
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout_view, name='logout'),



]
