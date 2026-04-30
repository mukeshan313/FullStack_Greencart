"""Cart model - persists cart items in the database per user."""

from django.db import models
from users.models import User
from products.models import Product


class CartItem(models.Model):
    """A single product line in a user's cart."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'product']
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name} x{self.quantity}"

    @property
    def subtotal(self):
        """Line total using discounted price."""
        return round(self.product.discounted_price * self.quantity, 2)
