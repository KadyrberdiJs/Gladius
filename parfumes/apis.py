from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers
from rest_framework.pagination import PageNumberPagination

from .selectors import product_list, product_detail, get_product_variant
from .models import Product, ProductVariant

class CatalogPagination(PageNumberPagination):
    page_size = 12

class CatalogApi(APIView):
    class Pagination(CatalogPagination):
        pass

    class FilterSerializer(serializers.Serializer):
        search = serializers.CharField(required=False)
        sort_by = serializers.ChoiceField(choices=['relevant', 'HighestPrice', 'LowestPrice', 'on_sale'], required=False)

    class OutSerializer(serializers.ModelSerializer):
        category_name = serializers.CharField(source='category.name', read_only=True)
        category_slug = serializers.CharField(source='category.slug', read_only=True)
        sell_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
        
        class Meta:
            model = Product
            fields = ['id', 'name', 'slug', 'brand_name', 'price', 'discount', 
                      'image', 'is_active', 'category_name', 'category_slug', 'sell_price']

    def get(self, request, category_slug='all'):
        filters_serializer = self.FilterSerializer(data=request.query_params)
        filters_serializer.is_valid(raise_exception=True)
        
        qs = product_list(
            category_slug=category_slug,
            **filters_serializer.validated_data
        )
        
        paginator = self.Pagination()
        paginated_qs = paginator.paginate_queryset(qs, request, view=self)

        serializer = self.OutSerializer(paginated_qs, many=True)
        return paginator.get_paginated_response(serializer.data)


class ProductDetailApi(APIView):
    class OutSerializer(serializers.ModelSerializer):
        class VariantSerializer(serializers.ModelSerializer):
            sell_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
            class Meta:
                model = ProductVariant
                fields = ['id', 'size_ml', 'price', 'stock_quantity', 'sell_price']

        variants = VariantSerializer(many=True, read_only=True)
        category_name = serializers.CharField(source='category.name', read_only=True)
        
        class Meta:
            model = Product
            fields = ['id', 'name', 'slug', 'brand_name', 'price', 'discount', 
                      'description', 'image', 'is_active', 'category_name', 'variants']

    def get(self, request, product_id):
        try:
            product = product_detail(product_id=product_id)
        except Product.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)
            
        serializer = self.OutSerializer(product)
        return Response(serializer.data)


class ProductVariantPriceApi(APIView):
    def get(self, request, product_id, size_ml):
        try:
            variant = get_product_variant(product_id=product_id, size_ml=size_ml)
            product = variant.product
            sell_price = variant.sell_price()
            has_discount = bool(product.discount)
            return Response({
                'price': float(sell_price),
                'original_price': float(variant.price) if has_discount else None,
                'has_discount': has_discount
            })
        except Exception as e:
            return Response({'error': str(e)}, status=400)
