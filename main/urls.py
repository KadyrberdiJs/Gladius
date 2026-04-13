from django.urls import path
from .apis import HomeApi

app_name = 'main'

urlpatterns = [
    path('', HomeApi.as_view(), name='index'),
]