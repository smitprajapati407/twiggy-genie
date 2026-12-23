"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from accounts.views import health, signup, login, me, eval_token
from restaurants.views import restaurant_list, restaurant_menu

from orders.views import cart, cart_add, order_preview, orders, order_detail, order_cancel
from genie.views import chat, tts

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health", health),
    path("api/restaurants", restaurant_list),
    path("api/restaurants/<str:restaurant_id>/menu", restaurant_menu),
    path("api/auth/signup", signup),
    path("api/auth/login", login),
    path("api/me", me),
    path("api/eval/token", eval_token),
    path("api/cart", cart),
    path("api/cart/items", cart_add),
    path("api/orders/preview", order_preview),
    path("api/orders", orders),
    path("api/orders/<int:order_id>", order_detail),
    path("api/orders/<int:order_id>/cancel", order_cancel),
    path("api/chat", chat),
    path("api/tts", tts),
]