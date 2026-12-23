"""Rutas de despachos (tabla de rutas de la API). Se montan en /api/v1/."""

from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.despachos.views import DespachoViewSet, HistorialDeVehiculoView

router = SimpleRouter()
router.register("despachos", DespachoViewSet, basename="despacho")

urlpatterns = [
    path(
        "vehiculos/<int:pk>/historial/",
        HistorialDeVehiculoView.as_view(),
        name="vehiculo-historial",
    ),
    *router.urls,
]
