from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from abc import ABC, abstractmethod

from product.models import Product
from cart.models import Cart, CartItem
from product.models import ProductImage


class CartBackend(ABC):

    @abstractmethod
    def add(self, product_pk, quantity=1, update_quantity=False):
        pass

    @abstractmethod
    def remove(self, product_pk):
        pass

    @abstractmethod
    def clear(self):
        pass

    @abstractmethod
    def get_items(self):
        pass

    @abstractmethod
    def total_price(self):
        pass


class SessionCartBackend(CartBackend):
    def __init__(self, session):
        self.session = session
        self.cart = self.session.get("cart", {})

    def save(self):
        self.session["cart"] = self.cart
        self.session.modified = True

    def add(self, product_pk, quantity=1, update_quantity=False):
        product = get_object_or_404(Product, pk=product_pk, is_active=True)
        cart_key = str(product.pk)

        if cart_key not in self.cart:
            product_image = product.main_image
            self.cart[cart_key] = {
                "product_pk": product.pk,
                "quantity": 0,
                "product_price": float(product.get_price),
                "product_name": product.name,
                "product_image": product_image.image.url if product_image else None,
                "product_cart_price": 0,
            }

        if update_quantity:
            new_quantity = quantity
        else:
            new_quantity = self.cart[cart_key]["quantity"] + quantity

        if new_quantity > product.quantity:
            new_quantity = product.quantity

        if new_quantity <= 0:
            self.remove(product_pk)
            return None

        self.cart[cart_key]["quantity"] = new_quantity
        self.cart[cart_key]["product_cart_price"] = round(
            float(product.get_price * new_quantity), 2
        )
        self.save()

        return self.cart[cart_key]

    def remove(self, product_pk):
        cart_key = str(product_pk)
        if cart_key in self.cart:
            del self.cart[cart_key]
            self.save()
            return True
        else:
            return False

    def clear(self):
        self.cart = {}
        self.save()

    def get_items(self):
        return list(self.cart.values())

    def total_price(self):
        return round(sum(item["product_cart_price"] for item in self.cart.values()), 2)


class DBCartBackend(CartBackend):
    def __init__(self, user):
        self.user = user
        self.cart, _ = Cart.objects.get_or_create(user=user)

    def add(self, product_pk, quantity=1, update_quantity=False):
        product = get_object_or_404(Product, pk=product_pk, is_active=True)
        product_image = product.main_image
        cart_item, created = CartItem.objects.get_or_create(
            cart=self.cart, product=product, defaults={"quantity": 0}
        )

        if update_quantity:
            cart_item.quantity = quantity
        else:
            cart_item.quantity += quantity

        if cart_item.quantity > product.quantity:
            cart_item.quantity = product.quantity

        if cart_item.quantity <= 0:
            cart_item.delete()
            return None

        cart_item.save()

        return {
            "product_pk": product.pk,
            "quantity": int(cart_item.quantity),
            "product_price": float(product.get_price),
            "product_name": product.name,
            "product_image": product_image.image.url if product_image else None,
            "product_cart_price": round(
                float(float(product.get_price) * int(cart_item.quantity)), 2
            ),
        }

    def remove(self, product_pk):
        cart = CartItem.objects.get(cart=self.cart, product_id=product_pk)
        if cart:
            cart.delete()
            return True
        return False

    def clear(self):
        CartItem.objects.filter(cart=self.cart).delete()


    def get_items(self):
        items = (
            CartItem.objects.filter(cart=self.cart)
            .select_related("product")
            .prefetch_related(
                Prefetch(
                    'product__images',
                    queryset=ProductImage.objects.filter(is_main=True),
                    to_attr='prefetched_main_images'
                )
            )
        )
        
        cart_items = []
        for item in items:
            main_image = None
            if item.product.prefetched_main_images:
                main_image = item.product.prefetched_main_images[0]

            cart_items.append({
                "product_pk": item.product.pk,
                "quantity": int(item.quantity),
                "product_price": float(item.product.get_price),
                "product_name": item.product.name,
                "product_image": main_image.image.url if main_image else None,
                "product_cart_price": float(item.product.get_price) * int(item.quantity),
            })
        
        return cart_items


    def total_price(self):
        return round(sum(item["product_cart_price"] for item in self.get_items()), 2)
