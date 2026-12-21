"""leer_cuerpo: el cuerpo de la petición se valida con un serializer y se devuelve limpio."""

from types import SimpleNamespace

import pytest
from rest_framework import exceptions, serializers

from common.serializadores import leer_cuerpo


class _SerializerDePrueba(serializers.Serializer):
    nombre = serializers.CharField()
    cargo = serializers.CharField(required=False)


def test_devuelve_los_datos_validados_como_diccionario():
    peticion = SimpleNamespace(data={"nombre": "Ana", "campo_ajeno": "se ignora"})

    assert leer_cuerpo(_SerializerDePrueba, peticion) == {"nombre": "Ana"}


def test_un_cuerpo_con_formato_invalido_lanza_validation_error():
    peticion = SimpleNamespace(data={})

    with pytest.raises(exceptions.ValidationError) as error:
        leer_cuerpo(_SerializerDePrueba, peticion)

    assert "nombre" in error.value.detail


def test_una_edicion_parcial_no_exige_todos_los_campos():
    peticion = SimpleNamespace(data={"cargo": "Jefa"})

    assert leer_cuerpo(_SerializerDePrueba, peticion, partial=True) == {"cargo": "Jefa"}
