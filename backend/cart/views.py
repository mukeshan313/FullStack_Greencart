"""
Cart views - add, update, remove items and get cart summary.
"""

from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import generics
from .models import CartItem
from .serializers import CartItemSerializer
from products.models import Product
from decimal import Decimal

FREE_DELIVERY_THRESHOLD = Decimal('499')
DELIVERY_CHARGE = Decimal('40')


class CartView(APIView):
    """
    GET  /api/cart/  - Get all cart items with totals
    POST /api/cart/  - Add item to cart (or update quantity if exists)
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = CartItem.objects.filter(user=request.user).select_related('product__category')
        serializer = CartItemSerializer(items, many=True)

        subtotal = sum(item.subtotal for item in items)
        delivery = Decimal('0') if subtotal >= FREE_DELIVERY_THRESHOLD else DELIVERY_CHARGE
        total = subtotal + delivery

        return Response({
            'items': serializer.data,
            'total_items': sum(item.quantity for item in items),
            'subtotal': str(subtotal),
            'delivery_charge': str(delivery),
            'free_delivery_threshold': str(FREE_DELIVERY_THRESHOLD),
            'total': str(total),
        })

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))

        if quantity < 1:
            return Response({'error': 'Quantity must be at least 1.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            product = Product.objects.get(id=product_id, is_available=True)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)

        if product.stock < quantity:
            return Response({'error': f'Only {product.stock} units available.'}, status=status.HTTP_400_BAD_REQUEST)

        cart_item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        serializer = CartItemSerializer(cart_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CartItemView(APIView):
    """
    PUT    /api/cart/<id>/ - Update item quantity
    DELETE /api/cart/<id>/ - Remove item from cart
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return CartItem.objects.get(pk=pk, user=user)
        except CartItem.DoesNotExist:
            return None

    def put(self, request, pk):
        item = self.get_object(pk, request.user)
        if not item:
            return Response({'error': 'Cart item not found.'}, status=status.HTTP_404_NOT_FOUND)

        quantity = int(request.data.get('quantity', 1))
        if quantity < 1:
            item.delete()
            return Response({'message': 'Item removed from cart.'})

        if item.product.stock < quantity:
            return Response({'error': f'Only {item.product.stock} units available.'}, status=status.HTTP_400_BAD_REQUEST)

        item.quantity = quantity
        item.save()
        return Response(CartItemSerializer(item).data)

    def delete(self, request, pk):
        item = self.get_object(pk, request.user)
        if not item:
            return Response({'error': 'Cart item not found.'}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response({'message': 'Item removed from cart.'}, status=status.HTTP_204_NO_CONTENT)


class ClearCartView(APIView):
    """DELETE /api/cart/clear/ - Remove all items from cart."""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        CartItem.objects.filter(user=request.user).delete()
        return Response({'message': 'Cart cleared.'})
