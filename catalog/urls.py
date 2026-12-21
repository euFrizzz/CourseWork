from django.urls import include, path
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, SelectionViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")
router.register("selections", SelectionViewSet, basename="selection")

@api_view(["GET"])
def api_root(request):
    return Response({
        "products": reverse("product-list", request=request),
        "selections": reverse("selection-list", request=request),
        "admin": reverse("admin:index", request=request),
    })

urlpatterns = [
    path("", api_root),
    path("", include(router.urls)),
]
