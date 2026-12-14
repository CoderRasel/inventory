
from django.contrib import admin
from .models import Category, Product, StockMovement


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'sku',
        'name',
        'category',
        'unit_price',
        'current_stock',
        'reorder_level',
    )
    search_fields = ('sku', 'name')
    list_filter = ('category',)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        'product',
        'movement_type',
        'quantity',
        'reference_note',
        'created_at',
    )
    list_filter = ('movement_type', 'created_at')
    search_fields = ('product__sku', 'product__name')
