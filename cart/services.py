from django.shortcuts import get_object_or_404
from django.db import transaction
from cart.models import CartItem
from parfumes.models import Product, ProductVariant

def add_to_cart(*, cart, product_id, size_ml, quantity):
    with transaction.atomic():
        try:
            product_variant = ProductVariant.objects.select_related('product').get(
                product_id=product_id, size_ml=size_ml
            )
            product = product_variant.product
        except ProductVariant.DoesNotExist:
            raise ValueError(f'Bagyşlaň, bu ölçeg elýeterli däl.')

        if product_variant.stock_quantity < quantity:
            raise ValueError(f'Bagyşlaň, bary-ýogy {product_variant.stock_quantity} sany galdy.')

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_variant=product_variant,
            defaults={'quantity': quantity}
        )

        if not created:
            new_quantity = cart_item.quantity + quantity
            if product_variant.stock_quantity < quantity:
                raise ValueError(f'Bagyşlaň, ambarda {product.name} üçin bary-ýogy {product_variant.stock_quantity} sany galdy.')

            cart_item.quantity = new_quantity
            cart_item.save(update_fields=['quantity'])
            product_variant.stock_quantity -= quantity
            product_variant.save(update_fields=['stock_quantity'])
        else:
            product_variant.stock_quantity -= quantity
            product_variant.save(update_fields=['stock_quantity'])
            
        cart.invalidate_cache()
        return cart_item

def remove_from_cart(*, cart, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    cart_item.delete()
    cart.invalidate_cache()
