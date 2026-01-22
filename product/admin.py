from django.contrib import admin
from django.utils.html import format_html
from product.models import Category, Product, ProductImage, FavoriteModel


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'product_count')
    list_display_links = ('name',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Количество товаров'


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    max_num = 5
    fields = ('image', 'is_main', 'image_preview')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="100" />', obj.image.url)
        return 'Нет изображения'
    image_preview.short_description = 'Предпросмотр'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'user', 'price', 'discount', 'get_price', 
                   'quantity', 'is_active', 'is_stock', 'created_at')
    list_display_links = ('name',)
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description', 'user__username', 'category__name')
    list_editable = ('is_active', 'price', 'discount', 'quantity')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at', 'is_stock', 'is_available')
    raw_id_fields = ('user', 'category')
    inlines = (ProductImageInline,)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'user', 'category', 'description')
        }),
        ('Цены и наличие', {
            'fields': ('price', 'discount', 'quantity', 'is_active')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at', 'is_stock', 'is_available')
        }),
    )
    
    def is_stock(self, obj):
        return obj.is_stock
    is_stock.boolean = True
    is_stock.short_description = 'В наличии'
    
    def get_price(self, obj):
        return f'{obj.get_price} ₽'
    get_price.short_description = 'Цена со скидкой'


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'image_preview', 'is_main')
    list_display_links = ('product',)
    list_filter = ('is_main', 'product__category')
    list_editable = ('is_main',)
    raw_id_fields = ('product',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="100" />', obj.image.url)
        return 'Нет изображения'
    image_preview.short_description = 'Изображение'


@admin.register(FavoriteModel)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'product',)
    list_filter = ('user', 'product__category')
    search_fields = ('user__username', 'product__name')
    raw_id_fields = ('user', 'product')
    
