from decimal import Decimal

import stripe
from django.conf import settings
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import Item, Order


def _keys_for_currency(currency: str) -> dict[str, str]:
    currency = currency.lower()
    if currency == "eur":
        return {
            "secret": settings.STRIPE_SECRET_KEY_EUR,
            "publishable": settings.STRIPE_PUBLISHABLE_KEY_EUR,
        }
    return {
        "secret": settings.STRIPE_SECRET_KEY_USD,
        "publishable": settings.STRIPE_PUBLISHABLE_KEY_USD,
    }


def _amount_to_cents(price: Decimal) -> int:
    return int((price * 100).quantize(Decimal("1")))


def item_page(request, id):
    item = get_object_or_404(Item, pk=id)
    keys = _keys_for_currency(item.currency)
    return render(
        request,
        "payments/item.html",
        {
            "item": item,
            "stripe_public_key": keys["publishable"],
        },
    )


def buy_item(request, id):
    item = get_object_or_404(Item, pk=id)
    keys = _keys_for_currency(item.currency)
    if not keys["secret"]:
        raise Http404("Stripe secret key is not configured")
    stripe.api_key = keys["secret"]
    session = stripe.checkout.Session.create(
        mode="payment",
        success_url=f"{settings.BASE_DOMAIN}/item/{item.id}?status=success",
        cancel_url=f"{settings.BASE_DOMAIN}/item/{item.id}?status=cancel",
        line_items=[
            {
                "price_data": {
                    "currency": item.currency,
                    "product_data": {"name": item.name, "description": item.description},
                    "unit_amount": _amount_to_cents(item.price),
                },
                "quantity": 1,
            }
        ],
    )
    return JsonResponse({"id": session.id})


def order_page(request, id):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=id)
    items = list(order.items.all())
    if not items:
        raise Http404("Order has no items")
    keys = _keys_for_currency(items[0].currency)
    return render(
        request,
        "payments/order.html",
        {"order": order, "items": items, "stripe_public_key": keys["publishable"]},
    )


def buy_order(request, id):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=id)
    items = list(order.items.all())
    if not items:
        raise Http404("Order has no items")
    order_currency = items[0].currency
    if any(item.currency != order_currency for item in items):
        raise Http404("All order items must use one currency")
    keys = _keys_for_currency(order_currency)
    if not keys["secret"]:
        raise Http404("Stripe secret key is not configured")
    stripe.api_key = keys["secret"]
    tax_rate_ids = [order.tax.stripe_tax_rate_id] if order.tax else []
    line_items = []
    for item in items:
        line_items.append(
            {
                "price_data": {
                    "currency": item.currency,
                    "product_data": {"name": item.name, "description": item.description},
                    "unit_amount": _amount_to_cents(item.price),
                },
                "quantity": 1,
                "tax_rates": tax_rate_ids,
            }
        )
    checkout_kwargs = {
        "mode": "payment",
        "success_url": f"{settings.BASE_DOMAIN}/order/{order.id}?status=success",
        "cancel_url": f"{settings.BASE_DOMAIN}/order/{order.id}?status=cancel",
        "line_items": line_items,
    }
    if order.discount:
        checkout_kwargs["discounts"] = [{"coupon": order.discount.stripe_coupon_id}]
    session = stripe.checkout.Session.create(**checkout_kwargs)
    return JsonResponse({"id": session.id})


def buy_item_payment_intent(request, id):
    item = get_object_or_404(Item, pk=id)
    keys = _keys_for_currency(item.currency)
    if not keys["secret"]:
        raise Http404("Stripe secret key is not configured")
    stripe.api_key = keys["secret"]
    intent = stripe.PaymentIntent.create(
        amount=_amount_to_cents(item.price),
        currency=item.currency,
        automatic_payment_methods={"enabled": True},
        metadata={"item_id": str(item.id), "item_name": item.name},
    )
    return JsonResponse({"client_secret": intent.client_secret})
