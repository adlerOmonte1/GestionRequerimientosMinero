"""Rutas de mantenimiento (tabla de rutas de la API). Se montan en /api/v1/."""

from rest_framework.routers import SimpleRouter

from apps.mantenimiento.views import EquipoViewSet, OrdenViewSet

router = SimpleRouter()
router.register("ordenes", OrdenViewSet, basename="orden")
router.register("equipos", EquipoViewSet, basename="equipo")

urlpatterns = router.urls
