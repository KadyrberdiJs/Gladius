from django.db import models
from django.db.models import Sum, F
from django.core.cache import cache

from parfumes.models import ProductVariant
from user.models import User


class Cart(models.Model):
  user = models.ForeignKey(to=User, on_delete=models.CASCADE, blank=True, null=True)
  session_key = models.CharField(max_length=40, blank=True, null=True, db_index=True)  # Added index!
  created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
  updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменение')

  class Meta:
    verbose_name = 'Корзина'
    verbose_name_plural = 'Корзины'
    ordering = ('id',)
    indexes = [
      models.Index(fields=['user']),
      models.Index(fields=['session_key']),
    ]

  def __str__(self):
    if self.user:
      return f"Cart for {self.user.username}"
    return f'Анонимная корзина {self.id}'
  
  def get_total_items(self):
    """Optimized: Uses database aggregation instead of Python loop"""
    result = self.items.aggregate(total=Sum('quantity'))
    return result['total'] or 0

  def get_total_price(self):
    """Optimized: Uses database aggregation instead of Python loop"""
    # First try aggregation (faster for simple cases)
    result = self.items.select_related('product_variant').aggregate(
      total=Sum(F('product_variant__price') * F('quantity'))
    )
    return result['total'] or 0
  
  def invalidate_cache(self):
    """Call this when cart is modified to invalidate cache"""
    if self.user:
      cache.delete(f'cart_count_user_{self.user.id}')
    elif self.session_key:
      cache.delete(f'cart_count_session_{self.session_key}')
  

class CartItem(models.Model):
  cart = models.ForeignKey(to=Cart, on_delete=models.CASCADE, related_name='items')
  product_variant = models.ForeignKey(to=ProductVariant, on_delete=models.CASCADE)
  quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')
  added_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавление')

  class Meta:
    unique_together = ['cart', 'product_variant']

  def __str__(self):
    return f"{self.quantity} x {self.product_variant}"
  
  def get_price(self):
    return self.product_variant.price * self.quantity
  
  class Meta:
        verbose_name = 'Товар в корзинах'
        verbose_name_plural = 'Товары в корзинах'
        ordering = ('id',)
  
