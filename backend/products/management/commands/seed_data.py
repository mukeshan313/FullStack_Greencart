"""
Management command to seed the database with sample grocery data.
Run: python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from products.models import Category, Product, Coupon
from users.models import User


class Command(BaseCommand):
    help = 'Seeds the database with sample categories, products, and coupons'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # Create categories
        categories_data = [
            {'name': 'Vegetables', 'icon': '🥦', 'order': 1},
            {'name': 'Fruits', 'icon': '🍎', 'order': 2},
            {'name': 'Dairy & Eggs', 'icon': '🥛', 'order': 3},
            {'name': 'Bakery', 'icon': '🍞', 'order': 4},
            {'name': 'Beverages', 'icon': '🧃', 'order': 5},
            {'name': 'Snacks', 'icon': '🍿', 'order': 6},
            {'name': 'Grains & Pulses', 'icon': '🌾', 'order': 7},
            {'name': 'Spices', 'icon': '🌶️', 'order': 8},
            {'name': 'Frozen Foods', 'icon': '🧊', 'order': 9},
            {'name': 'Personal Care', 'icon': '🧴', 'order': 10},
        ]

        categories = {}
        for cat_data in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'icon': cat_data['icon'], 'order': cat_data['order']}
            )
            categories[cat_data['name']] = cat
            self.stdout.write(f'  Category: {cat.name}')

        # Create products
        products_data = [
            # Vegetables
            {'name': 'Fresh Tomatoes', 'category': 'Vegetables', 'price': 40, 'discount': 10,
             'unit': 'kg', 'qty': '1 kg', 'stock': 100, 'featured': True, 'organic': True,
             'rating': 4.5, 'reviews': 234,
             'desc': 'Farm-fresh red tomatoes, perfect for cooking and salads.'},
            {'name': 'Onions', 'category': 'Vegetables', 'price': 35, 'discount': 0,
             'unit': 'kg', 'qty': '1 kg', 'stock': 200, 'featured': False, 'organic': False,
             'rating': 4.2, 'reviews': 189,
             'desc': 'Premium quality onions sourced directly from farms.'},
            {'name': 'Potatoes', 'category': 'Vegetables', 'price': 30, 'discount': 5,
             'unit': 'kg', 'qty': '1 kg', 'stock': 150, 'featured': True, 'organic': False,
             'rating': 4.3, 'reviews': 312,
             'desc': 'Fresh potatoes ideal for curries, fries, and more.'},
            {'name': 'Spinach', 'category': 'Vegetables', 'price': 25, 'discount': 0,
             'unit': 'pcs', 'qty': '1 bunch', 'stock': 80, 'featured': False, 'organic': True,
             'rating': 4.6, 'reviews': 98,
             'desc': 'Organic spinach leaves, rich in iron and vitamins.'},
            {'name': 'Capsicum', 'category': 'Vegetables', 'price': 60, 'discount': 15,
             'unit': 'kg', 'qty': '500g', 'stock': 60, 'featured': False, 'organic': False,
             'rating': 4.1, 'reviews': 76,
             'desc': 'Colorful bell peppers - red, yellow, and green mix.'},
            {'name': 'Broccoli', 'category': 'Vegetables', 'price': 80, 'discount': 20,
             'unit': 'pcs', 'qty': '1 head', 'stock': 40, 'featured': True, 'organic': True,
             'rating': 4.7, 'reviews': 145,
             'desc': 'Fresh organic broccoli, great for stir-fries and soups.'},

            # Fruits
            {'name': 'Bananas', 'category': 'Fruits', 'price': 50, 'discount': 0,
             'unit': 'dozen', 'qty': '12 pcs', 'stock': 120, 'featured': True, 'organic': False,
             'rating': 4.4, 'reviews': 267,
             'desc': 'Ripe and sweet bananas, perfect for breakfast.'},
            {'name': 'Apples (Shimla)', 'category': 'Fruits', 'price': 180, 'discount': 10,
             'unit': 'kg', 'qty': '1 kg', 'stock': 90, 'featured': True, 'organic': False,
             'rating': 4.6, 'reviews': 198,
             'desc': 'Crispy Shimla apples, naturally sweet and crunchy.'},
            {'name': 'Mangoes (Alphonso)', 'category': 'Fruits', 'price': 350, 'discount': 5,
             'unit': 'kg', 'qty': '1 kg', 'stock': 50, 'featured': True, 'organic': False,
             'rating': 4.9, 'reviews': 456,
             'desc': 'Premium Alphonso mangoes - the king of fruits.'},
            {'name': 'Grapes (Green)', 'category': 'Fruits', 'price': 120, 'discount': 15,
             'unit': 'kg', 'qty': '500g', 'stock': 70, 'featured': False, 'organic': False,
             'rating': 4.3, 'reviews': 134,
             'desc': 'Seedless green grapes, sweet and juicy.'},

            # Dairy
            {'name': 'Full Cream Milk', 'category': 'Dairy & Eggs', 'price': 60, 'discount': 0,
             'unit': 'l', 'qty': '1 L', 'stock': 200, 'featured': True, 'organic': False,
             'rating': 4.5, 'reviews': 389,
             'desc': 'Fresh full cream milk, pasteurized and homogenized.'},
            {'name': 'Paneer', 'category': 'Dairy & Eggs', 'price': 90, 'discount': 10,
             'unit': 'g', 'qty': '200g', 'stock': 80, 'featured': True, 'organic': False,
             'rating': 4.6, 'reviews': 223,
             'desc': 'Fresh cottage cheese made from pure cow milk.'},
            {'name': 'Eggs (Farm Fresh)', 'category': 'Dairy & Eggs', 'price': 75, 'discount': 0,
             'unit': 'dozen', 'qty': '12 eggs', 'stock': 150, 'featured': False, 'organic': False,
             'rating': 4.4, 'reviews': 312,
             'desc': 'Farm-fresh eggs, rich in protein.'},
            {'name': 'Curd', 'category': 'Dairy & Eggs', 'price': 45, 'discount': 5,
             'unit': 'g', 'qty': '400g', 'stock': 100, 'featured': False, 'organic': False,
             'rating': 4.3, 'reviews': 178,
             'desc': 'Thick and creamy curd made from fresh milk.'},

            # Bakery
            {'name': 'Whole Wheat Bread', 'category': 'Bakery', 'price': 45, 'discount': 0,
             'unit': 'pcs', 'qty': '400g loaf', 'stock': 60, 'featured': False, 'organic': False,
             'rating': 4.2, 'reviews': 145,
             'desc': 'Soft whole wheat bread, baked fresh daily.'},
            {'name': 'Croissants', 'category': 'Bakery', 'price': 80, 'discount': 20,
             'unit': 'pack', 'qty': '4 pcs', 'stock': 30, 'featured': True, 'organic': False,
             'rating': 4.7, 'reviews': 89,
             'desc': 'Buttery, flaky croissants baked to perfection.'},

            # Beverages
            {'name': 'Orange Juice', 'category': 'Beverages', 'price': 120, 'discount': 10,
             'unit': 'l', 'qty': '1 L', 'stock': 80, 'featured': True, 'organic': False,
             'rating': 4.4, 'reviews': 167,
             'desc': '100% natural orange juice, no added sugar.'},
            {'name': 'Green Tea', 'category': 'Beverages', 'price': 150, 'discount': 15,
             'unit': 'pack', 'qty': '25 bags', 'stock': 100, 'featured': False, 'organic': True,
             'rating': 4.5, 'reviews': 234,
             'desc': 'Premium organic green tea for health and wellness.'},

            # Grains
            {'name': 'Basmati Rice', 'category': 'Grains & Pulses', 'price': 180, 'discount': 5,
             'unit': 'kg', 'qty': '1 kg', 'stock': 200, 'featured': True, 'organic': False,
             'rating': 4.7, 'reviews': 456,
             'desc': 'Long-grain aged basmati rice with natural aroma.'},
            {'name': 'Toor Dal', 'category': 'Grains & Pulses', 'price': 140, 'discount': 0,
             'unit': 'kg', 'qty': '1 kg', 'stock': 150, 'featured': False, 'organic': False,
             'rating': 4.3, 'reviews': 198,
             'desc': 'Premium quality toor dal (split pigeon peas).'},
        ]

        for p_data in products_data:
            product, created = Product.objects.get_or_create(
                name=p_data['name'],
                defaults={
                    'category': categories[p_data['category']],
                    'price': p_data['price'],
                    'discount_percent': p_data['discount'],
                    'unit': p_data['unit'],
                    'quantity_per_unit': p_data['qty'],
                    'stock': p_data['stock'],
                    'is_featured': p_data['featured'],
                    'is_organic': p_data['organic'],
                    'rating': p_data['rating'],
                    'review_count': p_data['reviews'],
                    'description': p_data['desc'],
                    'is_available': True,
                }
            )
            if created:
                self.stdout.write(f'  Product: {product.name}')

        # Create coupons
        now = timezone.now()
        coupons_data = [
            {
                'code': 'WELCOME10',
                'discount_type': 'percent',
                'discount_value': 10,
                'min_order_amount': 200,
                'max_discount': 100,
                'valid_from': now,
                'valid_to': now + timedelta(days=365),
                'usage_limit': 1000,
            },
            {
                'code': 'FLAT50',
                'discount_type': 'flat',
                'discount_value': 50,
                'min_order_amount': 500,
                'valid_from': now,
                'valid_to': now + timedelta(days=30),
                'usage_limit': 500,
            },
            {
                'code': 'FRESH20',
                'discount_type': 'percent',
                'discount_value': 20,
                'min_order_amount': 300,
                'max_discount': 150,
                'valid_from': now,
                'valid_to': now + timedelta(days=60),
                'usage_limit': 200,
            },
        ]

        for c_data in coupons_data:
            coupon, created = Coupon.objects.get_or_create(
                code=c_data['code'],
                defaults=c_data
            )
            if created:
                self.stdout.write(f'  Coupon: {coupon.code}')

        # Create admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@greencart.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write('  Admin user created (admin / admin123)')

        # Create test user
        if not User.objects.filter(username='testuser').exists():
            User.objects.create_user(
                username='testuser',
                email='test@greencart.com',
                password='test123',
                first_name='Test',
                last_name='User',
                phone='9876543210'
            )
            self.stdout.write('  Test user created (testuser / test123)')

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
