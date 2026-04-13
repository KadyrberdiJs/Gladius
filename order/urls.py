from django.urls import path
from .apis import CreateOrderApi

app_name = 'order'

urlpatterns = [
    path('create-order/', CreateOrderApi.as_view(), name='create_order'),
]
