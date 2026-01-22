from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    raw_id_fields = ('product',)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'item_count', 'total_price', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    raw_id_fields = ('user',)
    inlines = (CartItemInline,)
    readonly_fields = ('created_at', 'updated_at')
    
    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Количество товаров'
    
    def total_price(self, obj):
        total = sum(item.total_price for item in obj.items.all())
        return f'{total} ₽'
    total_price.short_description = 'Общая стоимость'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'total_price')
    list_filter = ('product__category',)
    search_fields = ('cart__user__username', 'product__name')
    raw_id_fields = ('cart', 'product')
    
    def total_price(self, obj):
        return f'{obj.total_price} ₽'
    total_price.short_description = 'Стоимость'