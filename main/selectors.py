from django.core.cache import cache
from parfumes.models import Product
from main.models import Banner, InDemandProduct

def get_home_data():
    featured_products = cache.get('home_featured_products')
    if featured_products is None:
        featured_products = list(Product.objects.filter(is_featured=True).select_related(
            'category'
            ).only(
            'id', 'name', 'slug', 'brand_name', 'price', 'discount', 'image', 'is_active', 'category__name', 'category__slug'
        ))
        cache.set('home_featured_products', featured_products, 300)
    
    discount_products = cache.get('home_discount_products')
    if discount_products is None:
        discount_products = list(Product.objects.filter(discount__gt=0).select_related(
            'category'
            ).only(
            'id', 'name', 'slug', 'brand_name', 'price', 'discount', 'image', 'is_active', 'category__name', 'category__slug'
        ))
        cache.set('home_discount_products', discount_products, 300)
    
    banners = cache.get('home_banners')
    if banners is None:
        banners = list(Banner.objects.select_related(
            'product', 'product__category'
        ).only(
            'id', 'text', 'product__id', 'product__name', 'product__slug', 'product__brand_name', 
            'product__price', 'product__discount', 'product__image', 'product__is_active', 
            'product__category__name', 'product__category__slug'
        ))
        cache.set('home_banners', banners, 300)
    
    in_demand_products = cache.get('home_in_demand_products')
    if in_demand_products is None:
        in_demand_products = list(InDemandProduct.objects.select_related(
            'product', 'product__category'
        ).only(
            'id', 'text', 'product__id', 'product__name', 'product__slug', 'product__brand_name', 
            'product__price', 'product__discount', 'product__image', 'product__is_active', 
            'product__category__name', 'product__category__slug'
        ))
        cache.set('home_in_demand_products', in_demand_products, 300)
    
    return {
        'featured_parfumes': featured_products,
        'discount_parfumes': discount_products,
        'banners': banners,
        'in_demand_products': in_demand_products,
    }
