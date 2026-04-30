"""
Serializers for products, categories, wishlist, and coupons.
"""

from rest_framework import serializers
from .models import Category, Product, Wishlist, Coupon


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'icon',
                  'is_active', 'order', 'product_count']

    def get_product_count(self, obj):
        return obj.products.filter(is_available=True).count()


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product grid/listing views."""
    discounted_price = serializers.ReadOnlyField()
    savings = serializers.ReadOnlyField()
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'image', 'price', 'discounted_price',
            'discount_percent', 'savings', 'unit', 'quantity_per_unit',
            'is_available', 'is_featured', 'is_organic', 'rating',
            'review_count', 'category', 'category_name', 'stock'
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full product details including category info."""
    discounted_price = serializers.ReadOnlyField()
    savings = serializers.ReadOnlyField()
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', write_only=True
    )

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'image', 'price',
            'discounted_price', 'discount_percent', 'savings', 'unit',
            'quantity_per_unit', 'stock', 'is_available', 'is_featured',
            'is_organic', 'rating', 'review_count', 'category', 'category_id',
            'created_at', 'updated_at'
        ]


class WishlistSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )

    class Meta:
        model = Wishlist
        fields = ['id', 'product', 'product_id', 'added_at']
        read_only_fields = ['added_at']


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ['id', 'code', 'discount_type', 'discount_value',
                  'min_order_amount', 'max_discount', 'is_active',
                  'valid_from', 'valid_to']


class CouponValidateSerializer(serializers.Serializer):
    """Validates a coupon code against an order amount."""
    code = serializers.CharField()
    order_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
