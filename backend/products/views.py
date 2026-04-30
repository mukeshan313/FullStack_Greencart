"""
Views for products, categories, wishlist, and coupon validation.
"""

from rest_framework import generics, status, permissions, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q
from .models import Category, Product, Wishlist, Coupon
from .serializers import (
    CategorySerializer, ProductListSerializer, ProductDetailSerializer,
    WishlistSerializer, CouponSerializer, CouponValidateSerializer
)
from .filters import ProductFilter


class CategoryListView(generics.ListCreateAPIView):
    """GET /api/products/categories/ - List all active categories."""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/DELETE /api/products/categories/<id>/"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class ProductListView(generics.ListCreateAPIView):
    """
    GET /api/products/ - List products with filtering, search, and pagination.
    Supports: ?category=1 ?search=tomato ?min_price=10 ?max_price=100
              ?is_available=true ?is_featured=true ?ordering=price
    """
    queryset = Product.objects.select_related('category').filter(is_available=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name', 'description', 'category__name']
    ordering_fields = ['price', 'rating', 'created_at', 'name']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProductDetailSerializer
        return ProductListSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        queryset = Product.objects.select_related('category')
        # Include unavailable products for admin
        if not (self.request.user.is_authenticated and self.request.user.is_staff):
            queryset = queryset.filter(is_available=True)
        return queryset


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/DELETE /api/products/<id>/"""
    queryset = Product.objects.select_related('category')
    serializer_class = ProductDetailSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class FeaturedProductsView(generics.ListAPIView):
    """GET /api/products/featured/ - Products marked as featured."""
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Product.objects.filter(is_featured=True, is_available=True)[:12]


class SearchSuggestionsView(APIView):
    """GET /api/products/search-suggestions/?q=tom - Live search suggestions."""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get('q', '').strip()
        if len(query) < 2:
            return Response([])

        products = Product.objects.filter(
            Q(name__icontains=query) | Q(category__name__icontains=query),
            is_available=True
        ).values('id', 'name', 'image', 'price', 'discounted_price')[:8]

        # Build suggestion list
        suggestions = []
        for p in products:
            suggestions.append({
                'id': p['id'],
                'name': p['name'],
                'price': str(p['price']),
            })
        return Response(suggestions)


class WishlistView(generics.ListCreateAPIView):
    """GET/POST /api/products/wishlist/ - View and add to wishlist."""
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user).select_related('product')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        # Toggle: remove if already in wishlist
        product_id = request.data.get('product_id')
        existing = Wishlist.objects.filter(user=request.user, product_id=product_id).first()
        if existing:
            existing.delete()
            return Response({'message': 'Removed from wishlist'}, status=status.HTTP_200_OK)
        return super().create(request, *args, **kwargs)


class WishlistDeleteView(generics.DestroyAPIView):
    """DELETE /api/products/wishlist/<id>/"""
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)


class ValidateCouponView(APIView):
    """POST /api/products/coupons/validate/ - Validate a coupon code."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CouponValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        code = serializer.validated_data['code'].upper()
        order_amount = serializer.validated_data['order_amount']
        now = timezone.now()

        try:
            coupon = Coupon.objects.get(
                code=code,
                is_active=True,
                valid_from__lte=now,
                valid_to__gte=now
            )
        except Coupon.DoesNotExist:
            return Response({'error': 'Invalid or expired coupon.'}, status=status.HTTP_400_BAD_REQUEST)

        if coupon.used_count >= coupon.usage_limit:
            return Response({'error': 'Coupon usage limit reached.'}, status=status.HTTP_400_BAD_REQUEST)

        if order_amount < coupon.min_order_amount:
            return Response({
                'error': f'Minimum order amount is ₹{coupon.min_order_amount}'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Calculate discount
        if coupon.discount_type == 'percent':
            discount = (order_amount * coupon.discount_value) / 100
            if coupon.max_discount:
                discount = min(discount, coupon.max_discount)
        else:
            discount = coupon.discount_value

        return Response({
            'valid': True,
            'code': coupon.code,
            'discount_type': coupon.discount_type,
            'discount_value': str(coupon.discount_value),
            'discount_amount': str(round(discount, 2)),
            'final_amount': str(round(order_amount - discount, 2)),
        })
