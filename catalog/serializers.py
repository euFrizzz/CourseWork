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

    def validate(self, attrs):
        product = attrs["product"]
        accessory = attrs["accessory"]
        user = self.context["request"].user

        if product.archived:
            raise serializers.ValidationError(
                {"product": "Нельзя добавить в подборку устройство из архива."}
            )

        if not accessory.products.filter(id=product.id).exists():
            raise serializers.ValidationError(
                {"accessory": "Выбранный аксессуар не совместим с этим устройством."}
            )

        if (Selection.objects.filter(
                owner=user, product=product, accessory=accessory
        ).exists()):
            raise serializers.ValidationError(
                {"non_field_errors": "Такая пара устройства и аксессуара уже есть в вашей подборке."}
            )

        return attrs