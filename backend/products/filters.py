"""Custom filters for product listing."""

import django_filters
from .models import Product


class ProductFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    category = django_filters.NumberFilter(field_name='category__id')
    category_slug = django_filters.CharFilter(field_name='category__slug')
    is_featured = django_filters.BooleanFilter()
    is_organic = django_filters.BooleanFilter()
    is_available = django_filters.BooleanFilter()

    class Meta:
        model = Product
        fields = ['category', 'category_slug', 'is_featured', 'is_organic',
                  'is_available', 'min_price', 'max_price']
