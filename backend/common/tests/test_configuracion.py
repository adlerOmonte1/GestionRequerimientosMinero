"""Configuración base del proyecto (HT01, D06 §7.4, §9): hora de Lima y esquema pedidos."""

from django.conf import settings


def test_hora_de_lima_y_zonas_horarias_activas():
    assert settings.TIME_ZONE == "America/Lima"
    assert settings.USE_TZ is True


def test_base_usa_el_esquema_pedidos():
    opciones = settings.DATABASES["default"]["OPTIONS"]["options"]
    assert "search_path=pedidos,public" in opciones


def test_paginacion_de_20_y_sesion_de_django():
    assert settings.REST_FRAMEWORK["PAGE_SIZE"] == 20
    # Sesión de Django en cookie (ADR-09); es SessionAuthentication, pero responde 401 sin sesión
    assert settings.REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"] == [
        "common.permisos.SesionConCookie"
    ]


def test_la_clave_secreta_viene_del_entorno_y_no_es_la_de_ejemplo():
    assert settings.SECRET_KEY and not settings.SECRET_KEY.startswith("django-insecure")
