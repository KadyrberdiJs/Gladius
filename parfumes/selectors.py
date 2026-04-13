from django.db.models import Q
from .models import Product

def product_list(*, category_slug=None, sort_by=None, search=None):
    queryset = Product.objects.select_related('category').prefetch_related('variants').only(
        'id', 'name', 'slug', 'brand_name', 'price', 
        'discount', 'image', 'is_active', 'category__name', 'category__slug'
    )
    
    if category_slug and category_slug != 'all':
        queryset = queryset.filter(category__slug=category_slug)
        
    if sort_by == 'relevant':
        queryset = queryset.order_by('brand_name')
    elif sort_by == 'HighestPrice':
        queryset = queryset.order_by('-price')
    elif sort_by == 'LowestPrice':
        queryset = queryset.order_by('price')
    elif sort_by == 'on_sale':
        queryset = queryset.filter(discount__gt=0).order_by('-discount')
    else:
        if category_slug and category_slug != 'all':
             queryset = queryset.order_by('brand_name')
            
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) |
            Q(brand_name__icontains=search) |
            Q(category__name__icontains=search)
        )
        
    return queryset


def product_detail(*, product_id: int):
    return Product.objects.select_related('category').prefetch_related('variants').get(id=product_id)


def get_product_variant(*, product_id: int, size_ml: int):
    from .models import ProductVariant
    return ProductVariant.objects.select_related('product').get(product_id=product_id, size_ml=size_ml)

