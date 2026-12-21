from rest_framework import serializers
from .models import Product, Selection


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "category",
            "price",
            "refurbished",
            "storage_gb",
            "archived",
        ]

class SelectionSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Selection
        fields = ["id", "product", "accessory", "owner"]