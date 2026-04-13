from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers

from .selectors import get_cart
from .services import add_to_cart, remove_from_cart

class CartApi(APIView):
    def get(self, request):
        if not request.session.session_key:
            request.session.create()
        cart = get_cart(request.user, request.session.session_key)
        
        cart_items = cart.items.select_related('product_variant', 'product_variant__product').all()
        
        items_data = []
        for item in cart_items:
            items_data.append({
                'item_id': item.id,
                'product_name': item.product_variant.product.name,
                'brand': item.product_variant.product.brand_name,
                'image': item.product_variant.product.image.url if item.product_variant.product.image else None,
                'size_ml': item.product_variant.size_ml,
                'size_display': item.product_variant.get_size_ml_display(),
                'quantity': item.quantity,
                'unit_price': float(item.get_price()),
            })
            
        return Response({
            'total_price': float(cart.get_total_price()),
            'total_items': cart.get_total_items(),
            'items': items_data
        })

class AddToCartApi(APIView):
    class InputSerializer(serializers.Serializer):
        product_id = serializers.IntegerField()
        size_ml = serializers.IntegerField()
        quantity = serializers.IntegerField(default=1)

    def post(self, request):
        if not request.session.session_key:
            request.session.create()
        cart = get_cart(request.user, request.session.session_key)
        
        serializer = self.InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            add_to_cart(cart=cart, **serializer.validated_data)
        except ValueError as e:
            return Response({'error': str(e)}, status=400)
            
        return Response({
            'message': 'Successfully added to cart',
            'cart_count': cart.get_total_items()
        })

class RemoveFromCartApi(APIView):
    def delete(self, request, item_id):
        if not request.session.session_key:
            request.session.create()
        cart = get_cart(request.user, request.session.session_key)
        
        remove_from_cart(cart=cart, item_id=item_id)
        
        return Response({
            'success': True,
            'total_price': float(cart.get_total_price()),
            'cart_count': cart.get_total_items()
        })
