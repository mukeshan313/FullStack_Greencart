"""Serializers for order creation and retrieval."""

from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'product_image',
                  'unit_price', 'quantity', 'subtotal']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'delivery_address', 'subtotal',
            'delivery_charge', 'discount_amount', 'coupon_code',
            'total_amount', 'payment_method', 'payment_status',
            'transaction_id', 'status', 'notes', 'items',
            'created_at', 'updated_at', 'delivered_at'
        ]
        read_only_fields = ['order_number', 'created_at', 'updated_at']


class PlaceOrderSerializer(serializers.Serializer):
    """Input serializer for placing a new order from cart."""
    address_id = serializers.IntegerField(required=False)
    address = serializers.DictField(required=False)  # Manual address input
    payment_method = serializers.ChoiceField(choices=['cod', 'card', 'upi', 'wallet'])
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        if not data.get('address_id') and not data.get('address'):
            raise serializers.ValidationError('Provide either address_id or address details.')
        return data


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    """Admin-only serializer to update order status."""
    class Meta:
        model = Order
        fields = ['status', 'payment_status', 'transaction_id', 'notes']
