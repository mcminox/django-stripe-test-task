from django.urls import re_path

from .views import buy_item, buy_item_payment_intent, buy_order, item_page, order_page

urlpatterns = [
    re_path(r"^item/(?P<id>\d+)/?$", item_page, name="item-page"),
    re_path(r"^buy/(?P<id>\d+)/?$", buy_item, name="buy-item"),
    re_path(r"^order/(?P<id>\d+)/?$", order_page, name="order-page"),
    re_path(r"^buy-order/(?P<id>\d+)/?$", buy_order, name="buy-order"),
    re_path(r"^buy-intent/(?P<id>\d+)/?$", buy_item_payment_intent, name="buy-item-intent"),
]
