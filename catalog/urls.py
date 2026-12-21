from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, SelectionViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")
router.register("selections", SelectionViewSet, basename="selection")

urlpatterns = [
    path("", include(router.urls)),
]
