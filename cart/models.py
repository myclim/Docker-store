from django.db import models

from product.models import Product
from user.models import User



class Cart(models.Model):
    user = models.ForeignKey(
        to=User, 
        on_delete=models.CASCADE, 
        null=True, blank=True,
        related_name='carts'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Cart {self.user.id}"


class CartItem(models.Model):
    cart = models.ForeignKey(to=Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(to=Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    
    class Meta:
        unique_together = ['cart', 'product']

    def __str__(self):
        return f'{self.product.name}: {self.quantity}'
    
    @property
    def total_price(self):
        return self.product.get_price * self.quantity
    
