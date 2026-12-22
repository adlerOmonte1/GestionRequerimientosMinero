"""Decidir la atención de un ítem · HU04 · CU-04.1, CU-04.4, CU-04.5 y CU-04.6."""

from datetime import date
from decimal import Decimal

import pytest

from apps.atencion.services import decisiones
from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.repositories import ItemRepositorio
from common.excepciones import ConflictoVersion, TransicionNoPermitida, ValidacionNegocio

pytestmark = pytest.mark.django_db


@pytest.fixture
def decidir(oficina, publicador, reloj):
    def _decidir(item, opcion, *, version=None, **cuerpo):
        return decisiones.decidir_atencion(
            item,
            {"opcion": opcion, **cuerpo},
            oficina,
            version=version or item.version,
            publicador=publicador,
            reloj=reloj,
        )

    return _decidir


def motivo(nombre):
    return ItemRepositorio.motivos_de_no_envio().get(nombre=nombre)


def responsables_vigentes(item) -> list[str]:
    vigentes = item.asignaciones.filter(fecha_retiro__isnull=True)
    return [fila.usuario_asignado.username for fila in vigentes]


def test_hu04_ca1_1_comprar_asigna_responsables_y_pasa_a_por_comprar(item, luis, decidir, eventos):
    """CA1.1. Dado un ítem REGISTRADO, cuando se elige Comprar, entonces exige al menos un
    responsable y pasa a POR_COMPRAR."""
    decidido = decidir(item, "COMPRAR", responsables=[luis])

    assert (decidido.estado, decidido.version) == (PedidoItem.POR_COMPRAR, 2)
    assert responsables_vigentes(decidido) == ["luis"]
    assert decidido.historial.get().evento == "comprar"
    assert [evento.nombre for evento in eventos] == ["DecisionTomada"]
    assert eventos[0].valores_nuevos["responsables"] == "Luis Huamán"


def test_hu04_ca1_2_stock_de_almacen_indica_quien_separa(item, fran, decidir):
    """CA1.2. Dado un ítem REGISTRADO, cuando se elige Stock de almacén, entonces indica quién
    lo separa y pasa a EN_ALMACEN."""
    decidido = decidir(item, "STOCK", responsables=[fran])

    assert decidido.estado == PedidoItem.EN_ALMACEN
    assert responsables_vigentes(decidido) == ["fran"]


@pytest.mark.parametrize("forma", ["COMPRAR", "STOCK"])
def test_hu04_ca1_3_reemplazo_describe_el_sustituto(item, luis, decidir, forma):
    """CA1.3. Dado un ítem que se atenderá con otro artículo, cuando se marca Reemplazo con
    Comprar o Stock, entonces describe el sustituto."""
    decidido = decidir(
        item, "REEMPLAZO", forma=forma, sustituto=' Tubo CPVC 2" ', responsables=[luis]
    )

    estado_esperado = PedidoItem.POR_COMPRAR if forma == "COMPRAR" else PedidoItem.EN_ALMACEN
    assert (decidido.estado, decidido.descripcion_reemplazo) == (estado_esperado, 'Tubo CPVC 2"')


def test_hu04_ca1_4_consultar_guarda_la_pregunta_y_espera_respuesta(item, decidir):
    """CA1.4. Dado un ítem REGISTRADO, cuando se elige Consultar, entonces exige la pregunta y
    pasa a EN_CONSULTA."""
    decidido = decidir(item, "CONSULTAR", pregunta="¿De qué clase?")

    consulta = decidido.consultas.get()
    assert decidido.estado == PedidoItem.EN_CONSULTA
    assert (consulta.pregunta, consulta.respuesta) == ("¿De qué clase?", None)


@pytest.mark.parametrize(
    ("opcion", "cuerpo", "campo"),
    [
        ("COMPRAR", {}, "responsables"),
        ("STOCK", {"responsables": []}, "responsables"),
        ("REEMPLAZO", {"forma": "STOCK"}, "sustituto"),
        ("REEMPLAZO", {"sustituto": "Otro tubo"}, "forma"),
        ("CONSULTAR", {"pregunta": "  "}, "pregunta"),
        ("NO_ENVIAR", {}, "motivo_no_envio"),
        ("POSTERGAR", {"fecha_prevista": date(2026, 12, 24)}, "motivo_postergacion"),
        ("POSTERGAR", {"motivo_postergacion": "Sin stock"}, "fecha_prevista"),
    ],
)
def test_hu04_ca1_5_rechaza_la_decision_sin_su_dato(item, decidir, opcion, cuerpo, campo):
    """CA1.5. Dada una decisión sin su dato obligatorio, cuando se guarda, entonces la rechaza
    indicando el dato faltante."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        decidir(item, opcion, **cuerpo)

    item.refresh_from_db()
    assert rechazo.value.campo == campo
    assert (item.estado, item.version) == (PedidoItem.REGISTRADO, 1)


def test_hu04_ca1_5_los_responsables_son_de_la_oficina(item, mina, decidir):
    """CA1.5. Un usuario de la unidad minera no puede ser responsable de compra (RF17)."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        decidir(item, "COMPRAR", responsables=[mina])

    assert rechazo.value.campo == "responsables"


def test_hu04_ca2_4_no_asigna_a_un_usuario_desactivado(item, luis, decidir):
    """CA2.4. Dado un usuario desactivado, cuando se eligen responsables, entonces no es opción."""
    luis.is_active = False
    luis.save(update_fields=["is_active"])

    with pytest.raises(ValidacionNegocio):
        decidir(item, "COMPRAR", responsables=[luis])


def test_hu04_ca1_8_no_pisa_la_decision_de_otro(item, luis, decidir):
    """CA1.8. Dado un ítem que otro acaba de decidir, cuando se guarda sobre la versión anterior,
    entonces se rechaza (RN22)."""
    decidir(item, "COMPRAR", responsables=[luis])

    with pytest.raises(ConflictoVersion):
        decidir(item, "STOCK", responsables=[luis], version=1)


@pytest.mark.parametrize(
    ("estado", "opcion"),
    [
        (PedidoItem.EN_CONSULTA, "COMPRAR"),
        (PedidoItem.POR_COMPRAR, "STOCK"),
        (PedidoItem.POR_COMPRAR, "PARCIAL"),
        (PedidoItem.EN_ALMACEN, "NO_ENVIAR"),
        (PedidoItem.DESPACHADO, "POSTERGAR"),
        (PedidoItem.ANULADO, "COMPRAR"),
    ],
)
def test_hu04_ca1_9_rechaza_la_decision_que_el_estado_no_admite(
    item, luis, decidir, estado, opcion
):
    """CA1.9. Dado un estado que no admite la decisión, cuando se aplica, entonces se rechaza."""
    PedidoItem.objects.filter(pk=item.pk).update(
        estado=estado,
        **(
            {
                "motivo_anulacion": "x",
                "fecha_anulacion": "2026-12-18T10:00Z",
                "usuario_anulacion": luis,
            }
            if estado == PedidoItem.ANULADO
            else {}
        ),
    )

    with pytest.raises(TransicionNoPermitida):
        decidir(item, opcion, responsables=[luis])


def test_hu04_ca5_1_no_enviar_exige_motivo_y_avisa(item, decidir, eventos):
    """CA5.1. Dado un ítem REGISTRADO, cuando se elige No enviar, entonces exige el motivo de la
    lista y pasa a NO_ENVIADO."""
    decidido = decidir(item, "NO_ENVIAR", motivo_no_envio=motivo("Ya enviado"))

    assert decidido.estado == PedidoItem.NO_ENVIADO
    assert decidido.motivo_no_envio.nombre == "Ya enviado"
    assert eventos[-1].motivo == "Ya enviado"


def test_hu04_ca5_1_el_motivo_otro_exige_un_comentario(item, decidir):
    """CA5.1. Con el motivo «otro» el comentario es obligatorio."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        decidir(item, "NO_ENVIAR", motivo_no_envio=motivo("Otro"))

    assert rechazo.value.campo == "comentario"


def test_hu04_ca5_1_lo_que_no_se_consiguio_se_puede_no_enviar(item_por_comprar, decidir):
    """CA5.1. Dado un ítem POR_COMPRAR, cuando no se consigue, entonces pasa a NO_ENVIADO y deja
    de tener responsables."""
    decidido = decidir(
        item_por_comprar, "NO_ENVIAR", motivo_no_envio=motivo("Sin existencia en el mercado")
    )

    assert decidido.estado == PedidoItem.NO_ENVIADO
    assert responsables_vigentes(decidido) == []


def test_hu04_ca6_1_posterga_con_motivo_y_fecha(item_por_comprar, decidir):
    """CA6.1. Dado un ítem REGISTRADO o POR_COMPRAR, cuando se posterga, entonces pasa a
    POSTERGADO con su fecha prevista."""
    decidido = decidir(
        item_por_comprar,
        "POSTERGAR",
        motivo_postergacion="El proveedor lo tiene el lunes",
        fecha_prevista=date(2026, 12, 21),
    )

    assert (decidido.estado, decidido.fecha_prevista) == (PedidoItem.POSTERGADO, date(2026, 12, 21))
    assert responsables_vigentes(decidido) == []


@pytest.mark.parametrize("fecha", [date(2026, 12, 18), date(2026, 12, 17)])
def test_hu04_ca6_2_la_fecha_prevista_es_posterior_a_hoy(item, decidir, fecha):
    """CA6.2. Dada una fecha que no es posterior a la actual, cuando se posterga, entonces se
    rechaza."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        decidir(item, "POSTERGAR", motivo_postergacion="Sin stock", fecha_prevista=fecha)

    assert rechazo.value.campo == "fecha_prevista"


def test_hu04_ca4_1_divide_el_item_en_dos_lineas_con_su_decision(
    item, luis, fran, decidir, eventos
):
    """CA4.1 y CA4.2. Dado un ítem de 10 con 6 en almacén, cuando se atiende en parte, entonces
    quedan 6 EN_ALMACEN y una línea nueva de 4 ligada al original."""
    original = decidir(
        item,
        "PARCIAL",
        partes=[
            {"cantidad": Decimal("6"), "opcion": "STOCK", "responsables": [fran]},
            {"cantidad": Decimal("4"), "opcion": "COMPRAR", "responsables": [luis]},
        ],
    )

    saldo = original.derivados.get()
    assert (original.cantidad, original.estado) == (Decimal("6"), PedidoItem.EN_ALMACEN)
    assert (saldo.cantidad, saldo.estado) == (Decimal("4"), PedidoItem.POR_COMPRAR)
    assert (saldo.item_origen_id, saldo.tipo_origen) == (item.pk, PedidoItem.DIVISION_PARCIAL)
    assert saldo.descripcion == original.descripcion
    assert responsables_vigentes(original) == ["fran"]
    assert responsables_vigentes(saldo) == ["luis"]
    assert "ItemDividido" in [evento.nombre for evento in eventos]


@pytest.mark.parametrize(("primera", "segunda"), [("6", "3"), ("10", "0"), ("12", "-2")])
def test_hu04_ca4_3_las_partes_suman_la_cantidad_y_son_positivas(
    item, luis, decidir, primera, segunda
):
    """CA4.3. Dada una división que no suma o con cero o negativos, cuando se guarda, entonces no
    lo permite."""
    with pytest.raises(ValidacionNegocio):
        decidir(
            item,
            "PARCIAL",
            partes=[
                {"cantidad": Decimal(primera), "opcion": "STOCK", "responsables": [luis]},
                {"cantidad": Decimal(segunda), "opcion": "COMPRAR", "responsables": [luis]},
            ],
        )

    item.refresh_from_db()
    assert (item.cantidad, item.estado) == (Decimal("10"), PedidoItem.REGISTRADO)


def test_hu04_ca4_1_si_la_segunda_parte_falla_no_se_divide(item, luis, decidir):
    """CA4.1. La división es una sola operación: si a una parte le falta un dato, nada cambia."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        decidir(
            item,
            "PARCIAL",
            partes=[
                {"cantidad": Decimal("6"), "opcion": "STOCK", "responsables": [luis]},
                {"cantidad": Decimal("4"), "opcion": "CONSULTAR"},
            ],
        )

    assert rechazo.value.campo == "partes.1.pregunta"
    assert PedidoItem.objects.count() == 1


def test_hu04_ca8_2_el_estado_del_pedido_se_recalcula_al_decidir(item, luis, decidir):
    """CA8.2. Dado un ítem que cambia de estado, cuando se guarda, entonces el estado del pedido
    se recalcula en la misma operación."""
    decidir(item, "COMPRAR", responsables=[luis])

    assert Pedido.objects.get(pk=item.pedido_id).estado == Pedido.EN_ATENCION


def test_hu04_ca6_1_decidir_un_faltante_lo_vuelve_a_atender(item, luis, decidir):
    """CA1.9 y D03 §8.1: un ítem FALTANTE «se decide de nuevo»."""
    PedidoItem.objects.filter(pk=item.pk).update(estado=PedidoItem.FALTANTE)

    decidido = decidir(item, "COMPRAR", responsables=[luis])

    assert decidido.estado == PedidoItem.POR_COMPRAR
    assert [fila.evento for fila in decidido.historial.all()] == ["decidir_de_nuevo", "comprar"]
