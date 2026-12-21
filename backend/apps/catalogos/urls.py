"""Rutas de catalogos (tabla de rutas del D08 §6). Se montan en /api/v1/."""

from rest_framework.routers import SimpleRouter

from apps.catalogos.views import (
    CategoriaItemViewSet,
    FrenteAreaViewSet,
    ItemCatalogoViewSet,
    MotivoNoEnvioViewSet,
    ParametroViewSet,
    TallerExternoViewSet,
    TipoEquipoViewSet,
    TipoVehiculoViewSet,
    UnidadMedidaViewSet,
    VehiculoViewSet,
)

router = SimpleRouter()
router.register("catalogos/unidades-medida", UnidadMedidaViewSet, basename="unidad-medida")
router.register("catalogos/categorias-item", CategoriaItemViewSet, basename="categoria-item")
router.register("catalogos/items", ItemCatalogoViewSet, basename="item-catalogo")
router.register("catalogos/motivos-no-envio", MotivoNoEnvioViewSet, basename="motivo-no-envio")
router.register("catalogos/frentes-area", FrenteAreaViewSet, basename="frente-area")
router.register("catalogos/tipos-equipo", TipoEquipoViewSet, basename="tipo-equipo")
router.register("catalogos/tipos-vehiculo", TipoVehiculoViewSet, basename="tipo-vehiculo")
router.register("catalogos/talleres", TallerExternoViewSet, basename="taller")
router.register("catalogos/parametros", ParametroViewSet, basename="parametro")
router.register("vehiculos", VehiculoViewSet, basename="vehiculo")

urlpatterns = router.urls
