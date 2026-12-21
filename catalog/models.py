from django.conf import settings
from django.db import models
from simple_history.models import HistoricalRecords

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=150, verbose_name="Название устройства")
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Категория",
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    refurbished = models.BooleanField(default=False, verbose_name="Восстановленное")
    storage_gb = models.PositiveIntegerField(verbose_name="Объём памяти (ГБ)")
    archived = models.BooleanField(default=False, verbose_name="В архиве")
    history = HistoricalRecords()

    def __str__(self):
        return self.name


class Accessory(models.Model):
    name = models.CharField(max_length=150, verbose_name="Название аксессуара")
    products = models.ManyToManyField(
        Product,
        related_name="accessories",
        blank=True,
        verbose_name="Совместимые устройства",
    )

    def __str__(self):
        return self.name


class Selection(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="selections",
        verbose_name="Устройство",
    )
    accessory = models.ForeignKey(
        Accessory,
        on_delete=models.PROTECT,
        related_name="selections",
        verbose_name="Аксессуар",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="selections",
        verbose_name="Пользователь",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "product", "accessory"],
                name="unique_owner_product_accessory",
            )
        ]

    def __str__(self):
        return f"{self.owner} — {self.product} + {self.accessory}"
