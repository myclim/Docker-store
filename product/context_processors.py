from django.core.cache import cache

from product.models import Category
from cart.utils import Cart


def categories_processor(request):
    categories = cache.get('categories')
    if not categories:
        categories = Category.objects.all()
        cache.set('categories', categories, 60*60)
    return {"categories": categories}


def cart_context(request):
    cart = Cart(request)
    items = cart.get_items()
    total_quantity = sum(item['quantity'] for item in items)
    total_price = cart.total_price()
    
    return {
        'cart_items_count': total_quantity,
        'cart_total_price': total_price,
        'cart_items': items,
    }