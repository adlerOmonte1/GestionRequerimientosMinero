from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Documentación de la API; solo el Administrador cuando se activen los permisos (D06 §7.4)
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # Una línea por app, bajo /api/v1/
    path("api/v1/", include("apps.cuentas.urls")),
    path("api/v1/", include("apps.catalogos.urls")),
    path("api/v1/", include("apps.auditoria.urls")),
    path("api/v1/", include("apps.pedidos.urls")),
    path("api/v1/", include("apps.atencion.urls")),
    path("api/v1/", include("apps.despachos.urls")),
    path("api/v1/", include("apps.mantenimiento.urls")),
    path("api/v1/", include("apps.notificaciones.urls")),
    path("api/v1/", include("apps.reportes.urls")),
]
