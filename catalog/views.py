from rest_framework import permissions, viewsets, mixins
from .filters import ProductFilter
from .models import Product, Selection
from .serializers import ProductSerializer, SelectionSerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.all().order_by("name", "id")
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    filterset_class = ProductFilter
    search_fields = ["name"]

class SelectionViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = SelectionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Selection.objects.filter(owner=self.request.user).order_by("id")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)