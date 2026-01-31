from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views import View
from django.views.generic import TemplateView
from django.db import transaction

from cart.mixins import CartMixin
from cart.models import Cart, CartItem
from parfumes.models import Product, ProductVariant



class AddToCartView(CartMixin, View):
    def post(self, request, product_id):
        # Get the product with select_related for efficiency
        product = get_object_or_404(
            Product.objects.select_related('category'),
            id=product_id
        )

        # Get size and quantity from the form
        size_ml = request.POST.get('size_ml')
        quantity = int(request.POST.get('quantity', 1))

        # Find the product variant with select_related
        try:
            product_variant = ProductVariant.objects.select_related('product').get(
                product=product,
                size_ml=size_ml
            )
        except ProductVariant.DoesNotExist:
            product_variant.delete()
            return self.handle_response(
                request, product, success=False,
                message=f'Bagyşlaň, {product.name} ({size_ml} ml) elýeterli däl.'
            )

        # Check stock (allow adding up to the available stock)
        if product_variant.stock_quantity < quantity:
            return self.handle_response(
                request, product, success=False,
                message=f'Bagyşlaň, bary-ýogy {product_variant.stock_quantity} sany galdy.'
            )

        # Use transaction to ensure data consistency
        with transaction.atomic():
            # Get or create cart
            cart = self.get_or_create_cart(request)

            # Add or update cart item
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product_variant=product_variant,
                defaults={'quantity': quantity}
            )

            if not created:
                # Item already existed, so update the quantity
                new_quantity = cart_item.quantity + quantity
            
                if product_variant.stock_quantity < quantity:
                    return self.handle_response(
                        request, product, success=False,
                        message=f'Bagyşlaň, ambarda {product.name} üçin bary-ýogy {product_variant.stock_quantity} sany galdy.'
                    )

                cart_item.quantity = new_quantity
                cart_item.save(update_fields=['quantity'])
                product_variant.stock_quantity -= quantity
                product_variant.save(update_fields=['stock_quantity'])
                
                # Invalidate cart cache after modification
                cart.invalidate_cache()
                
                return self.handle_response(
                    request, product, success=True,
                    message=f"Haryt täzelendi."
                )
            else:
                product_variant.stock_quantity -= quantity
                product_variant.save(update_fields=['stock_quantity'])
                
                # Invalidate cart cache after modification
                cart.invalidate_cache()
                
                return self.handle_response(
                    request, product, success=True,
                    message=f"Haryt goşuldy."
                )

    




class CartDetailView(CartMixin, TemplateView):
  template_name = 'cart/cart_detail.html'

  def get_context_data(self, **kwargs):
      context = super().get_context_data(**kwargs)
      context["title"] = 'Gladius - Sebet'
      
      cart = self.get_or_create_cart(self.request)
      # Optimized: fetch all needed data in one query
      cart_items = cart.items.select_related(
          'product_variant__product'
      ).only(
          'id', 'quantity', 'added_at',
          'product_variant__id', 'product_variant__size_ml', 'product_variant__price',
          'product_variant__product__id', 'product_variant__product__name',
          'product_variant__product__brand_name', 'product_variant__product__image',
          'product_variant__product__discount'
      )
      
      # Calculate totals once (not in loop!)
      total_price = cart.get_total_price()
      total_items = cart.get_total_items()
      
      items_data = []
      for item in cart_items:
        items_data.append({
          'product_name': item.product_variant.product.name,
          'brand': item.product_variant.product.brand_name,
          'image': item.product_variant.product.image,
          'size_ml': item.product_variant.size_ml,
          'size_display': item.product_variant.get_size_ml_display(),
          'quantity': item.quantity,
          'unit_price': item.get_price(),
          'item_id': item.id,
        })
      
      context.update({
        'cart': cart,
        'cart_items': cart_items,
        'items_data': items_data,
        'total_price': total_price,
        'total_items': total_items,
      })

      return context


class CartRemoveView(CartMixin, View):
    def get(self, request, item_id):
        cart = self.get_or_create_cart(request)

        # Optimized: use select_related to avoid extra query
        cart_item = get_object_or_404(
            CartItem.objects.select_related('product_variant__product'),
            id=item_id, 
            cart=cart
        )

        product_name = str(cart_item.product_variant)

        cart_item.delete()
        
        # Invalidate cart cache after removal
        cart.invalidate_cache()

        message = f'{product_name} sebediňizden aýyryldy.'

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # AJAX? Send JSON back to JS with updated totals
            return JsonResponse({
                'success': True,
                'message': message,
                'total_price': cart.get_total_price(),
                'cart_count': cart.get_total_items(),
            })
        else:
            # Regular request? Show message and redirect to cart
            messages.success(request, message)
            return redirect('cart:cart-detail') 