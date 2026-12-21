from django.db.models import Q
from .models import Product

def get_refurbished_or_affordable(category_id: int, max_price: int = 50000):
    """
    Запрос 1: Восстановленные или недорогие устройства выбранной категории,
    кроме архивных. """
    # | (ИЛИ), & (И), ~ (НЕ).
    return Product.objects.filter(
        Q(category_id=category_id)
        & (Q(refurbished=True) | Q(price__lte=max_price))
        & ~Q(archived=True)
    )


def get_high_storage_or_cheap_new(
    category_id: int, min_storage: int = 512, max_price: int = 70000
):
    """
    Запрос 2: Устройства с большой памятью или низкой ценой в выбранной категории,
    кроме восстановленных.
    """
    # | (ИЛИ), & (И), ~ (НЕ).
    return Product.objects.filter(
        Q(category_id=category_id)
        & (Q(storage_gb__gte=min_storage) | Q(price__lte=max_price))
        & ~Q(refurbished=True)
    )
