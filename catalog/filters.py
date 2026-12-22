import django_filters
from .models import Product

class ProductFilter(django_filters.FilterSet):
    price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte") #меньше или равно
    storage_min = (django_filters.NumberFilter
                   (field_name="storage_gb", lookup_expr="gte")) #больше или равно

    class Meta:
        model = Product
        fields = ["category", "price_max", "refurbished", "storage_min", "archived"]
