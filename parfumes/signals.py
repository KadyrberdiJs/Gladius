from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache

from parfumes.models import SIZE_MULTIPLIERS, Product, ProductVariant, Category


@receiver(post_save, sender=Product)
def create_variants(sender, instance, created, raw=False, **kwargs):
  if raw:
      return
  if created:
    sizes = [10, 20, 30, 50] # Matches SIZE_CHOICES
    for size in sizes:
      ProductVariant.objects.create(
        product = instance,
        size_ml = size,
        price = round(instance.price * SIZE_MULTIPLIERS[size]),
        stock_quantity = 50,
      ) # Price will auto-calculate in save()


# ============= CACHE INVALIDATION SIGNALS =============

@receiver([post_save, post_delete], sender=Product)
def invalidate_product_cache(sender, instance, **kwargs):
    """
    Invalidate product-related caches when a product is saved or deleted.
    """
    # Clear homepage caches
    cache.delete('home_featured_products')
    cache.delete('home_discount_products')
    cache.delete('home_elite_products')
    cache.delete('home_hero_product')


@receiver([post_save, post_delete], sender=Category)
def invalidate_category_cache(sender, instance, **kwargs):
    """
    Invalidate category-related caches when a category is modified.
    """
    cache.delete('category_titles')


def clear_all_product_caches():
    """
    Utility function to clear all product-related caches.
    Call this from admin or management commands when needed.
    """
    cache_keys = [
        'home_featured_products',
        'home_discount_products', 
        'home_elite_products',
        'home_hero_product',
        'category_titles',
    ]
    for key in cache_keys:
        cache.delete(key)