"""Rutas de cuentas bajo /api/v1/: sesión y usuarios (D08 §6)."""

from rest_framework.routers import SimpleRouter

from .views import SesionViewSet, UsuarioViewSet

router = SimpleRouter()
router.register("sesion", SesionViewSet, basename="sesion")
router.register("usuarios", UsuarioViewSet, basename="usuario")

urlpatterns = router.urls
