from django.contrib import admin
from .models import Category, Product, Wishlist, Coupon


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'order']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active', 'order']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'discount_percent', 'stock',
                    'is_available', 'is_featured']
    list_filter = ['category', 'is_available', 'is_featured', 'is_organic']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['price', 'discount_percent', 'stock', 'is_available', 'is_featured']


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount_value', 'is_active',
                    'valid_from', 'valid_to', 'used_count']
    list_editable = ['is_active']
