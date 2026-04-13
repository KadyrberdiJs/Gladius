from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers

from .services import create_order

class CreateOrderApi(APIView):
    class InputSerializer(serializers.Serializer):
        phone_number = serializers.CharField(max_length=20)
        requires_delivery = serializers.BooleanField(default=False)
        delivery_address = serializers.CharField(required=False, allow_blank=True)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=401)
             
        serializer = self.InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            order = create_order(user=request.user, **serializer.validated_data)
        except ValueError as e:
            return Response({'error': str(e)}, status=400)
            
        return Response({'message': 'Sargyt kabul edildi!', 'order_id': order.id})
