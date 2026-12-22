"""Rutas de pedidos (tabla de rutas del D08 §6). Se montan en /api/v1/."""

from rest_framework.routers import SimpleRouter

from apps.pedidos.views import ItemViewSet, PedidoViewSet

router = SimpleRouter()
router.register("pedidos", PedidoViewSet, basename="pedido")
router.register("items", ItemViewSet, basename="item")

urlpatterns = router.urls
