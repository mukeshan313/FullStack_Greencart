"""
Order views - place orders, view history, admin management.
"""

from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from decimal import Decimal
from .models import Order, OrderItem
from .serializers import OrderSerializer, PlaceOrderSerializer, OrderStatusUpdateSerializer
from cart.models import CartItem
from users.models import Address
from products.models import Coupon

FREE_DELIVERY_THRESHOLD = Decimal('499')
DELIVERY_CHARGE = Decimal('40')


class OrderListView(generics.ListAPIView):
    """GET /api/orders/ - List current user's orders."""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


class OrderDetailView(generics.RetrieveAPIView):
    """GET /api/orders/<id>/ - Get a specific order."""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


class PlaceOrderView(APIView):
    """POST /api/orders/place/ - Convert cart to order."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PlaceOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        user = request.user

        # Get cart items
        cart_items = CartItem.objects.filter(user=user).select_related('product')
        if not cart_items.exists():
            return Response({'error': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        # Resolve delivery address
        if data.get('address_id'):
            try:
                addr = Address.objects.get(id=data['address_id'], user=user)
                delivery_address = {
                    'full_name': addr.full_name,
                    'phone': addr.phone,
                    'address_line1': addr.address_line1,
                    'address_line2': addr.address_line2,
                    'city': addr.city,
                    'state': addr.state,
                    'pincode': addr.pincode,
                }
            except Address.DoesNotExist:
                return Response({'error': 'Address not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            delivery_address = data['address']

        # Calculate totals
        subtotal = sum(item.subtotal for item in cart_items)
        delivery_charge = Decimal('0') if subtotal >= FREE_DELIVERY_THRESHOLD else DELIVERY_CHARGE
        discount_amount = Decimal('0')
        coupon_code = ''

        # Apply coupon if provided
        coupon_code_input = data.get('coupon_code', '').upper()
        if coupon_code_input:
            now = timezone.now()
            try:
                coupon = Coupon.objects.get(
                    code=coupon_code_input,
                    is_active=True,
                    valid_from__lte=now,
                    valid_to__gte=now
                )
                if coupon.used_count < coupon.usage_limit and subtotal >= coupon.min_order_amount:
                    if coupon.discount_type == 'percent':
                        discount_amount = (subtotal * coupon.discount_value) / 100
                        if coupon.max_discount:
                            discount_amount = min(discount_amount, coupon.max_discount)
                    else:
                        discount_amount = coupon.discount_value
                    coupon_code = coupon.code
                    coupon.used_count += 1
                    coupon.save()
            except Coupon.DoesNotExist:
                pass

        total_amount = subtotal + delivery_charge - discount_amount

        # Create order
        order = Order.objects.create(
            user=user,
            delivery_address=delivery_address,
            subtotal=subtotal,
            delivery_charge=delivery_charge,
            discount_amount=discount_amount,
            coupon_code=coupon_code,
            total_amount=total_amount,
            payment_method=data['payment_method'],
            notes=data.get('notes', ''),
        )

        # Create order items from cart
        for cart_item in cart_items:
            product = cart_item.product
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                product_image=product.image.url if product.image else '',
                unit_price=product.discounted_price,
                quantity=cart_item.quantity,
                subtotal=cart_item.subtotal,
            )
            # Reduce stock
            product.stock = max(0, product.stock - cart_item.quantity)
            product.save()

        # Clear cart after order
        cart_items.delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class CancelOrderView(APIView):
    """POST /api/orders/<id>/cancel/ - Cancel a pending order."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)

        if order.status not in ['pending', 'confirmed']:
            return Response(
                {'error': 'Only pending or confirmed orders can be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'cancelled'
        order.save()
        return Response({'message': 'Order cancelled successfully.'})


# Admin views
class AdminOrderListView(generics.ListAPIView):
    """GET /api/orders/admin/ - Admin: list all orders."""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Order.objects.all().prefetch_related('items').select_related('user')
    filterset_fields = ['status', 'payment_status', 'payment_method']
    search_fields = ['order_number', 'user__username', 'user__email']
    ordering_fields = ['created_at', 'total_amount']


class AdminOrderUpdateView(generics.UpdateAPIView):
    """PUT /api/orders/admin/<id>/ - Admin: update order status."""
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Order.objects.all()

    def perform_update(self, serializer):
        instance = serializer.save()
        # Auto-set delivered_at timestamp
        if instance.status == 'delivered' and not instance.delivered_at:
            instance.delivered_at = timezone.now()
            instance.save()
