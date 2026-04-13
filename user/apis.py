from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers, status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .services import register_user, update_user_profile
from .selectors import get_user_orders

class UserRegisterApi(APIView):
    authentication_classes = ()
    class InputSerializer(serializers.Serializer):
        username = serializers.CharField(max_length=150)
        password = serializers.CharField(write_only=True)
        first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
        last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
        email = serializers.EmailField(required=False, allow_blank=True)
        phone_number = serializers.CharField(max_length=11, required=False, allow_blank=True)

    def post(self, request):
        serializer = self.InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = register_user(**serializer.validated_data)
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'id': user.id, 
            'username': user.username,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)





class UserProfileApi(APIView):
    class OutSerializer(serializers.ModelSerializer):
        class Meta:
            model = User
            fields = ['id', 'username', 'first_name', 'last_name', 'email', 'phone_number', 'image']

    class InputSerializer(serializers.Serializer):
        first_name = serializers.CharField(max_length=150, required=False)
        last_name = serializers.CharField(max_length=150, required=False)
        email = serializers.EmailField(required=False)
        phone_number = serializers.CharField(max_length=11, required=False)
        image = serializers.ImageField(required=False)

    def get(self, request):
        if not request.user.is_authenticated:
            return Response({'detail': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
            
        user_data = self.OutSerializer(request.user).data
        orders = get_user_orders(user=request.user)
        user_data['orders'] = orders
        
        return Response(user_data)

    def put(self, request):
        if not request.user.is_authenticated:
            return Response({'detail': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
            
        serializer = self.InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        update_user_profile(user=request.user, **serializer.validated_data)
        
        return Response(self.OutSerializer(request.user).data)
