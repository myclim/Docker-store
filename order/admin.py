from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price', 'total_price')
    raw_id_fields = ('product',)
    
    def has_add_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'total_amount', 
                   'payment_status', 'created_at')
    list_display_links = ('order_number',)
    list_filter = ('status', 'payment_status', 'created_at', 'payment_method')
    search_fields = ('order_number', 'user__username', 'user__email', 'phone')
    list_editable = ('status', 'payment_status')
    readonly_fields = ('order_number', 'created_at', 'updated_at', 'total_amount')
    raw_id_fields = ('user',)
    inlines = (OrderItemInline,)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('order_number', 'user', 'status', 'total_amount')
        }),
        ('Информация о доставке', {
            'fields': ('shipping_address', 'billing_address', 'phone', 'email')
        }),
        ('Информация об оплате', {
            'fields': ('payment_method', 'payment_status')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered']
    
    def mark_as_processing(self, request, queryset):
        queryset.update(status=Order.Status.PROCESSING)
    mark_as_processing.short_description = "Перевести в обработку"
    
    def mark_as_shipped(self, request, queryset):
        queryset.update(status=Order.Status.SHIPPED)
    mark_as_shipped.short_description = "Отметить как отправленные"
    
    def mark_as_delivered(self, request, queryset):
        queryset.update(status=Order.Status.DELIVERED)
    mark_as_delivered.short_description = "Отметить как доставленные"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price', 'total_price')
    list_filter = ('order__status', 'product__category')
    search_fields = ('order__order_number', 'product__name')
    raw_id_fields = ('order', 'product')
    readonly_fields = ('total_price',)
    
    def has_add_permission(self, request):
        return False