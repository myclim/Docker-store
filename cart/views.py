from django.template.loader import render_to_string
from django.views import View
from django.views.generic import TemplateView
from cart.utils import Cart

from django.http import JsonResponse
import json


class CartModalContentView(View):
    def get(self, request):
        cart = Cart(request)
        cart_items_data = cart.get_items()

        total_items_count = sum(item["quantity"] for item in cart_items_data)
        unique_items_count = len(cart_items_data)

        html = render_to_string(
            "cart/includes/cart_items.html",
            {
                "cart_items": cart_items_data,
                "cart_total_price": cart.total_price(),
                "cart_total_quantity": total_items_count,
            },
            request=request,
        )

        return JsonResponse(
            {
                "success": True,
                "html": html,
                "total_quantity": total_items_count,
                "unique_quantity": unique_items_count,
                "cart_total_price": float(cart.total_price()),
            }
        )


class CartDetailView(TemplateView):
    template_name = "cart/detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Cart -page"
        return context


class CartRemoveView(View):
    def post(self, request, product_id):
        cart = Cart(request)
        answer = cart.remove(product_id)
        return JsonResponse(
            {
                "success": answer,
                "total_quantity": len(cart),
                "cart_total_price": cart.total_price(),
            }
        )


class CartClearView(View):
    def post(self, request):
        cart = Cart(request)
        cart.clear()
        return JsonResponse({"success": True})


class CartAddView(View):
    def post(self, request, product_id):
        cart = Cart(request)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            try:
                data = json.loads(request.body)
                quantity = int(data.get("quantity", 1))
            except (json.JSONDecodeError, ValueError):
                quantity = 1
        else:

            quantity = int(request.POST.get("quantity", 1))

        item = cart.add(product_id, quantity=quantity, update_quantity=False)

        if not item:
            return JsonResponse({"success": False, "error": "Товар не найден"})

        return JsonResponse(
            {
                "success": True,
                "message": f"{item['product_name']} добавлен в корзину",
                "total_quantity": len(cart),
                "cart_total_price": float(cart.total_price()),
                "cart_count": len(cart),
                "item_total": item["product_cart_price"],
            }
        )


class CartUpdateView(View):
    def post(self, request, product_id):
        cart = Cart(request)
        quantity = int(request.POST.get("quantity", 1))
        item = cart.add(product_id, quantity=quantity, update_quantity=True)

        return JsonResponse(
            {
                "success": True,
                "message": f"{item['product_name']} продукт обновлен",
                "total_quantity": len(cart),
                "cart_total_price": str(cart.total_price()),
                "cart_count": len(cart),
                "item_total": item["product_cart_price"],
            }
        )
