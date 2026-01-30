from urllib.parse import urlencode
from django import template
from django.core.cache import cache

from parfumes.models import Category

register = template.Library()


@register.simple_tag()
def tag_categories():
    """
    Cached categories for navigation menu.
    Called on every page - cache for 10 minutes to avoid repeated DB queries.
    """
    cache_key = 'nav_categories'
    categories = cache.get(cache_key)
    
    if categories is None:
        categories = list(Category.objects.filter(is_active=True).only('id', 'name', 'slug'))
        cache.set(cache_key, categories, 600)  # 10 minutes
    
    return categories


@register.simple_tag()
def tag_all_categories():
    """
    Cached 'all' category for "Show All" button.
    """
    cache_key = 'all_category'
    category = cache.get(cache_key)
    
    if category is None:
        category = list(Category.objects.filter(slug='all').only('id', 'name', 'slug'))
        cache.set(cache_key, category, 600)  # 10 minutes
    
    return category


@register.simple_tag(takes_context=True)
def change_params(context, **kwargs):
    query = context['request'].GET.dict()
    query.update(kwargs)
    return urlencode(query)
