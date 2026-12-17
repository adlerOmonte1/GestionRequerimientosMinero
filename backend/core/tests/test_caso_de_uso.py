"""Template Method (D08 §3.2): validar → aplicar → eventos → después de confirmar."""

import pytest
from django.db import connection

from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio, PublicadorEventos

pytestmark = pytest.mark.django_db


class _CasoDePrueba(CasoDeUso):
    def __init__(self, *args, falla=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.pasos = []
        self.falla = falla

    def validar(self):
        self.pasos.append("validar")

    def aplicar(self):
        self.pasos.append(f"aplicar (en transacción: {connection.in_atomic_block})")
        if self.falla:
            raise ValidacionNegocio("Falló a propósito.")
        return "resultado"

    def eventos(self, resultado):
        return [EventoDominio("Prueba", "CREAR", "usuario", 1)]

    def despues_de_confirmar(self, resultado):
        self.pasos.append("después de confirmar")


def test_ejecuta_los_pasos_en_orden_y_publica_los_eventos(django_capture_on_commit_callbacks):
    recibidos = []
    publicador = PublicadorEventos()
    publicador.suscribir(recibidos.append)
    caso = _CasoDePrueba(None, None, publicador=publicador)

    with django_capture_on_commit_callbacks(execute=True):
        resultado = caso.ejecutar()

    assert resultado == "resultado"
    assert caso.pasos == ["validar", "aplicar (en transacción: True)", "después de confirmar"]
    assert [e.nombre for e in recibidos] == ["Prueba"]


def test_si_aplicar_falla_no_se_publica_nada_ni_se_ejecuta_lo_posterior(
    django_capture_on_commit_callbacks,
):
    recibidos = []
    publicador = PublicadorEventos()
    publicador.suscribir(recibidos.append)
    caso = _CasoDePrueba(None, None, publicador=publicador, falla=True)

    with django_capture_on_commit_callbacks(execute=True), pytest.raises(ValidacionNegocio):
        caso.ejecutar()

    assert recibidos == []
    assert "después de confirmar" not in caso.pasos
