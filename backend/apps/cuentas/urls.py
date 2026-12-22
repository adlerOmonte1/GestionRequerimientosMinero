"""Rutas de cuentas (tabla de rutas del D08 §6). Se montan en /api/v1/.

Plural y barra final; las acciones que no son CRUD van como subruta (`.../desactivar/`).
"""

from django.urls import path

from apps.cuentas.views import (
    CambiarClaveView,
    CerrarSesionView,
    IniciarSesionView,
    SesionActualView,
    TokenCsrfView,
    UsuarioActivarView,
    UsuarioDesactivarView,
    UsuarioDetailView,
    UsuarioListCreateView,
    UsuarioOpcionesView,
    UsuarioRestablecerClaveView,
)

urlpatterns = [
    path("sesion/csrf/", TokenCsrfView.as_view(), name="sesion-csrf"),
    path("sesion/iniciar/", IniciarSesionView.as_view(), name="sesion-iniciar"),
    path("sesion/cerrar/", CerrarSesionView.as_view(), name="sesion-cerrar"),
    path("sesion/actual/", SesionActualView.as_view(), name="sesion-actual"),
    path("sesion/cambiar-clave/", CambiarClaveView.as_view(), name="sesion-cambiar-clave"),
    path("usuarios/", UsuarioListCreateView.as_view(), name="usuarios"),
    path("usuarios/opciones/", UsuarioOpcionesView.as_view(), name="usuario-opciones"),
    path("usuarios/<int:pk>/", UsuarioDetailView.as_view(), name="usuario-detalle"),
    path(
        "usuarios/<int:pk>/desactivar/", UsuarioDesactivarView.as_view(), name="usuario-desactivar"
    ),
    path("usuarios/<int:pk>/activar/", UsuarioActivarView.as_view(), name="usuario-activar"),
    path(
        "usuarios/<int:pk>/restablecer-clave/",
        UsuarioRestablecerClaveView.as_view(),
        name="usuario-restablecer-clave",
    ),
]
