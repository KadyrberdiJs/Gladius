from parfumes.models import Product
from django.db import models

from django.db import models

class Banner(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='banners',
        verbose_name='Товар',
        help_text='Выберите товар для баннера'
    )

    text = models.TextField()

    class Meta:
        verbose_name = 'Баннер'
        verbose_name_plural = 'Баннеры'

    def __str__(self):
        return f"Banner: {self.product.name}"


# We need this to show one Exclusive product in the main page
class InDemandProduct(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='exclusive',
        verbose_name='Товар',
        help_text='Выберите товар для баннера'
    )

    text = models.TextField()

    class Meta:
        verbose_name = 'Эксклюзивный продукт'

    def __str__(self):
        return f"Banner: {self.product.name}"