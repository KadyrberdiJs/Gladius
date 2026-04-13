from .models import Cart

def get_cart(user, session_key):
    if user and user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=user)
    else:
        cart, _ = Cart.objects.get_or_create(session_key=session_key)
    return cart
