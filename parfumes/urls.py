from django.urls import path
from .apis import CatalogApi, ProductDetailApi, ProductVariantPriceApi

app_name = 'catalog'

urlpatterns = [
    path('search/', CatalogApi.as_view(), name='search'),
    path('catalog/all/', CatalogApi.as_view(), name='catalog_all'),
    path('<slug:category_slug>/', CatalogApi.as_view(), name='catalog'),
    path('product/<int:product_id>/', ProductDetailApi.as_view(), name='product_detail'),
    path('get-price/<int:product_id>/<int:size_ml>/', ProductVariantPriceApi.as_view(), name='get_variant_price'),
]
