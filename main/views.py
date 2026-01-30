from django.db.models import Q
from django.shortcuts import render
from django.views.generic import TemplateView
from django.core.cache import cache

from parfumes.models import Product


class HomeView(TemplateView):
  template_name = 'base.html'


  def get_context_data(self, **kwargs):
      context = super().get_context_data(**kwargs)
      
      # ============= CACHED QUERIES =============
      # These products rarely change, so cache them for 5 minutes
      
      # Featured products - cached
      featured_products = cache.get('home_featured_products')
      if featured_products is None:
          featured_products = list(
              Product.objects.filter(is_featured=True)
              .select_related('category')
              .prefetch_related('variants')
              .only('id', 'name', 'slug', 'brand_name', 'price', 'discount', 'image', 'category__name')
          )
          cache.set('home_featured_products', featured_products, 300)  # 5 minutes
      
      # Discount products - cached
      discount_products = cache.get('home_discount_products')
      if discount_products is None:
          discount_products = list(
              Product.objects.filter(discount__gt=0)
              .select_related('category')
              .prefetch_related('variants')
              .only('id', 'name', 'slug', 'brand_name', 'price', 'discount', 'image', 'category__name')
          )
          cache.set('home_discount_products', discount_products, 300)
      
      # Elite products - cached
      elite_products = cache.get('home_elite_products')
      if elite_products is None:
          elite_products = list(
              Product.objects.filter(slug='isola-blu')
              .select_related('category')
              .prefetch_related('variants')
          )
          cache.set('home_elite_products', elite_products, 300)
      
      # Hero product - cached
      hero_product = cache.get('home_hero_product')
      if hero_product is None:
          hero_product = list(
              Product.objects.filter(slug='tygar')
              .select_related('category')
              .prefetch_related('variants')
          )
          cache.set('home_hero_product', hero_product, 300)
      
      context['title'] = 'Gladius'
      context['hero_parfume'] = hero_product
      context['featured_parfumes'] = featured_products
      context['discount_parfumes'] = discount_products
      context['elite_parfumes'] = elite_products

      return context

  
  
