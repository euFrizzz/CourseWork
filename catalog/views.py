from rest_framework import generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .filters import ProductFilter
from .models import Product, Selection
from .serializers import ProductSerializer, SelectionSerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    filterset_class = ProductFilter
    search_fields = ["name"]

    def get_queryset(self):
        queryset = Product.objects.all().order_by("name", "id")
        # Способ 3 (п. 17): параметр из request.query_params
        min_storage = self.request.query_params.get("min_storage")
        if min_storage and min_storage.isdigit():
            queryset = queryset.filter(storage_gb__gte=int(min_storage))
        return queryset

    @action(methods=["GET"], detail=False, url_path="refurbished")
    def refurbished(self, request):
        """Восстановленные устройства"""
        queryset = self.filter_queryset(self.get_queryset().filter(refurbished=True))
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        methods=["POST"],
        detail=True,
        url_path="create-selections",
        permission_classes=[permissions.IsAuthenticated],
    )
    def create_selections(self, request, **_kwargs):
        """Добавить устройство в подборку (product берётся из URL)"""
        product = self.get_object()
        data = request.data.copy()
        data["product"] = product.pk
        serializer = SelectionSerializer(data=data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# Способ 4 (п. 17): именованный аргумент пути <int:category_id>
class ProductsByCategoryView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        category_id = self.kwargs["category_id"]
        return Product.objects.filter(category_id=category_id).order_by("name", "id")


class SelectionViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = SelectionSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Способ 2 (п. 17): отбор по request.user
    def get_queryset(self):
        return Selection.objects.filter(owner=self.request.user).order_by("id")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
