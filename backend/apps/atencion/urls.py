"""Rutas de la atención (tabla de rutas de la API). Se montan en /api/v1/."""

from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.atencion.views import (
    AtencionDeItemViewSet,
    BandejaView,
    ItemsAtendidosView,
    MarcarLeidoView,
    ProveedoresView,
)

router = SimpleRouter()
router.register("items", AtencionDeItemViewSet, basename="atencion-item")

urlpatterns = [
    path("pedidos/bandeja/", BandejaView.as_view(), name="pedidos-bandeja"),
    path("pedidos/<str:codigo>/leido/", MarcarLeidoView.as_view(), name="pedido-leido"),
    path("items/", ItemsAtendidosView.as_view(), name="items-atendidos"),
    path("items/proveedores/", ProveedoresView.as_view(), name="items-proveedores"),
    *router.urls,
]
