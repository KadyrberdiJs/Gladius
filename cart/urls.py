from django.urls import path
from .apis import CartApi, AddToCartApi, RemoveFromCartApi

app_name = 'cart'

urlpatterns = [
    path('', CartApi.as_view(), name='cart-detail'),
    path('add/', AddToCartApi.as_view(), name='cart-add'),
    path('remove/<int:item_id>/', RemoveFromCartApi.as_view(), name='cart-remove'),
]
