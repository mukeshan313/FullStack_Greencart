"""
Management command to download real product images from Unsplash Source API.
Run: python manage.py download_images

Uses the free Unsplash Source endpoint (no API key needed).
Images are saved to media/products/ and linked to each product.
"""

import os
import urllib.request
import urllib.error
from django.core.management.base import BaseCommand
from django.core.files import File
from django.conf import settings
from products.models import Product, Category

# Map product name keywords → Unsplash search query
# Format: (search_query, unsplash_photo_id)
# Using direct Unsplash photo IDs for reliable, relevant images
PRODUCT_IMAGES = {
    'Fresh Tomatoes':       'https://images.unsplash.com/photo-1546094096-0df4bcaaa337?w=400&h=400&fit=crop',
    'Onions':               'https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400&h=400&fit=crop',
    'Potatoes':             'https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400&h=400&fit=crop',
    'Spinach':              'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400&h=400&fit=crop',
    'Capsicum':             'https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?w=400&h=400&fit=crop',
    'Broccoli':             'https://images.unsplash.com/photo-1459411621453-7b03977f4bfc?w=400&h=400&fit=crop',
    'Bananas':              'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&h=400&fit=crop',
    'Apples (Shimla)':      'https://images.unsplash.com/photo-1567306226416-28f0efdc88ce?w=400&h=400&fit=crop',
    'Mangoes (Alphonso)':   'https://images.unsplash.com/photo-1553279768-865429fa0078?w=400&h=400&fit=crop',
    'Grapes (Green)':       'https://images.unsplash.com/photo-1537640538966-79f369143f8f?w=400&h=400&fit=crop',
    'Full Cream Milk':      'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400&h=400&fit=crop',
    'Paneer':               'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&h=400&fit=crop',
    'Eggs (Farm Fresh)':    'https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&h=400&fit=crop',
    'Curd':                 'https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400&h=400&fit=crop',
    'Whole Wheat Bread':    'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&h=400&fit=crop',
    'Croissants':           'https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=400&h=400&fit=crop',
    'Orange Juice':         'https://images.unsplash.com/photo-1621506289937-a8e4df240d0b?w=400&h=400&fit=crop',
    'Green Tea':            'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=400&h=400&fit=crop',
    'Basmati Rice':         'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&h=400&fit=crop',
    'Toor Dal':             'https://images.unsplash.com/photo-1585032226651-759b368d7246?w=400&h=400&fit=crop',
}

# Category images
CATEGORY_IMAGES = {
    'Vegetables':    'https://images.unsplash.com/photo-1540420773420-3366772f4999?w=300&h=300&fit=crop',
    'Fruits':        'https://images.unsplash.com/photo-1619566636858-adf3ef46400b?w=300&h=300&fit=crop',
    'Dairy & Eggs':  'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=300&h=300&fit=crop',
    'Bakery':        'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=300&h=300&fit=crop',
    'Beverages':     'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=300&h=300&fit=crop',
    'Snacks':        'https://images.unsplash.com/photo-1621939514649-280e2ee25f60?w=300&h=300&fit=crop',
    'Grains & Pulses': 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=300&h=300&fit=crop',
    'Spices':        'https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=300&h=300&fit=crop',
    'Frozen Foods':  'https://images.unsplash.com/photo-1584568694244-14fbdf83bd30?w=300&h=300&fit=crop',
    'Personal Care': 'https://images.unsplash.com/photo-1556228578-8c89e6adf883?w=300&h=300&fit=crop',
}


def download_image(url, save_path):
    """Download an image from URL and save to disk. Returns True on success."""
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 GreenCart/1.0'
        })
        with urllib.request.urlopen(req, timeout=15) as response:
            with open(save_path, 'wb') as f:
                f.write(response.read())
        return True
    except Exception as e:
        return False


class Command(BaseCommand):
    help = 'Downloads product and category images from Unsplash'

    def handle(self, *args, **kwargs):
        # Ensure media directories exist
        products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
        categories_dir = os.path.join(settings.MEDIA_ROOT, 'categories')
        os.makedirs(products_dir, exist_ok=True)
        os.makedirs(categories_dir, exist_ok=True)

        self.stdout.write('Downloading product images...')
        success = 0
        failed = 0

        for product in Product.objects.all():
            if product.name not in PRODUCT_IMAGES:
                self.stdout.write(f'  ⚠ No image URL for: {product.name}')
                continue

            url = PRODUCT_IMAGES[product.name]
            filename = f"product_{product.id}_{product.slug[:20]}.jpg"
            save_path = os.path.join(products_dir, filename)

            self.stdout.write(f'  Downloading: {product.name}...', ending=' ')

            if download_image(url, save_path):
                # Attach to model
                with open(save_path, 'rb') as f:
                    product.image.save(f'products/{filename}', File(f), save=True)
                self.stdout.write(self.style.SUCCESS('✓'))
                success += 1
            else:
                self.stdout.write(self.style.ERROR('✗ failed'))
                failed += 1

        self.stdout.write(f'\nDownloading category images...')

        for category in Category.objects.all():
            if category.name not in CATEGORY_IMAGES:
                continue

            url = CATEGORY_IMAGES[category.name]
            filename = f"category_{category.id}_{category.slug[:20]}.jpg"
            save_path = os.path.join(categories_dir, filename)

            self.stdout.write(f'  Downloading: {category.name}...', ending=' ')

            if download_image(url, save_path):
                with open(save_path, 'rb') as f:
                    category.image.save(f'categories/{filename}', File(f), save=True)
                self.stdout.write(self.style.SUCCESS('✓'))
            else:
                self.stdout.write(self.style.ERROR('✗ failed'))

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! {success} product images downloaded, {failed} failed.'
        ))
