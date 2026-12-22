"""Rutas de notificaciones (tabla de rutas de la API). Se montan en /api/v1/."""

from rest_framework.routers import SimpleRouter

from apps.notificaciones.views import NotificacionViewSet, SuscripcionPushViewSet

router = SimpleRouter()
router.register("notificaciones", NotificacionViewSet, basename="notificacion")
router.register("suscripciones-push", SuscripcionPushViewSet, basename="suscripcion-push")

urlpatterns = router.urls
