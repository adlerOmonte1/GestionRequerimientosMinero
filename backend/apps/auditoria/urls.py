"""Rutas de auditoria (tabla de rutas del D08 §6). Se montan en /api/v1/."""

from rest_framework.routers import SimpleRouter

from apps.auditoria.views import EventoAuditoriaViewSet

router = SimpleRouter()
router.register("auditoria", EventoAuditoriaViewSet, basename="auditoria")

urlpatterns = router.urls
