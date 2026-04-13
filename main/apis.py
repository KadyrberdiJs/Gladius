from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers

from .selectors import get_home_data
from parfumes.apis import CatalogApi
from main.models import Banner, InDemandProduct

class HomeApi(APIView):
    class BannerSerializer(serializers.ModelSerializer):
        product = CatalogApi.OutSerializer()
        class Meta:
            model = Banner
            fields = ['id', 'text', 'product']

    class InDemandProductSerializer(serializers.ModelSerializer):
        product = CatalogApi.OutSerializer()
        class Meta:
            model = InDemandProduct
            fields = ['id', 'text', 'product']

    def get(self, request):
        data = get_home_data()
        
        serializer = CatalogApi.OutSerializer
        
        return Response({
            'hero_parfume': self.BannerSerializer(data['banners'], many=True).data,
            'featured_parfumes': serializer(data['featured_parfumes'], many=True).data,
            'discount_parfumes': serializer(data['discount_parfumes'], many=True).data,
            'elite_parfumes': self.InDemandProductSerializer(data['in_demand_products'], many=True).data,
        })
