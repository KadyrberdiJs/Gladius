from django.db import transaction
from cart.models import Cart
from order.models import Order, OrderItem

def create_order(*, user, phone_number, requires_delivery, delivery_address):
    cart = Cart.objects.filter(user=user).first()
    if not cart:
        raise ValueError('Sebet boş!')
    
    cart_items = cart.items.select_related('product_variant__product').all()
    if not cart_items.exists():
        raise ValueError('Sebet boş!')

    with transaction.atomic():
        order = Order.objects.create(
            user=user,
            phone_number=phone_number,
            requires_delivery=requires_delivery,
            delivery_address=delivery_address,
        )

        order_items = []
        for cart_item in cart_items:
            product = cart_item.product_variant.product
            name = f"{product.name} - {cart_item.product_variant.get_size_ml_display()}"
            price = cart_item.product_variant.sell_price()
            quantity = cart_item.quantity

            order_items.append(OrderItem(
                order=order,
                product=product,
                name=name,
                price=price,
                quantity=quantity,
            ))
        
        OrderItem.objects.bulk_create(order_items)
        cart.invalidate_cache()
        cart.delete()

    return order
