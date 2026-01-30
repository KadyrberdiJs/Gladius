from django.core.cache import cache
from django.db.models import Sum

from cart.models import Cart


def cart_context(request):
    """
    Optimized cart context processor with caching.
    Cache key is invalidated when cart is modified.
    """
    total_items = 0
    cart_id = None
    
    # Determine cache key based on user type
    if request.user.is_authenticated:
        cache_key = f'cart_count_user_{request.user.id}'
        cart_lookup = {'user': request.user}
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cache_key = f'cart_count_session_{session_key}'
        cart_lookup = {'session_key': session_key}
    
    # Try to get from cache first
    cached_data = cache.get(cache_key)
    
    if cached_data is not None:
        return {'total_items': cached_data}
    
    # Cache miss - query database with optimized aggregation
    # Using aggregate instead of iterating through items (much faster!)
    cart = Cart.objects.filter(**cart_lookup).first()
    
    if cart:
        # Use database aggregation instead of Python loop
        result = cart.items.aggregate(total=Sum('quantity'))
        total_items = result['total'] or 0
        cart_id = cart.id
    
    # Cache for 60 seconds (cart updates should invalidate this)
    cache.set(cache_key, total_items, 60)
    
    return {
        'total_items': total_items,
        'cart_id': cart_id,
    }