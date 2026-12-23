"""Reglas de mantenimiento, sin HTTP: una prueba por criterio de la HU07."""

from datetime import date, timedelta

import pytest

from apps.mantenimiento.models import Equipo, OrdenMantenimiento
from apps.mantenimiento.services import consultas, equipos, ordenes, tiempos
from common.excepciones import (
    ConflictoVersion,
    SinPermiso,
    TransicionNoPermitida,
    ValidacionNegocio,
)


def test_hu07_ca1_1_reportar_crea_la_orden_y_avisa_a_la_oficina(orden, eventos, mina):
    """CA1.1: MAN-AAAA-NNNNN en REPORTADO, con su historial y el aviso."""
    assert orden.codigo == "MAN-2026-00001"
    assert orden.estado == OrdenMantenimiento.REPORTADO
    assert list(orden.historial.values_list("estado_nuevo", flat=True)) == ["REPORTADO"]
    assert eventos[-1].nombre == "FallaReportada"
    assert eventos[-1].para_avisar["orden_mantenimiento_id"] == orden.pk


def test_hu07_ca1_2_un_equipo_nuevo_se_registra_con_su_tipo(crear_equipo, mina, publicador):
    """CA1.2: el tipo es obligatorio; marca, modelo, código y serie son opcionales."""
    tipo = crear_equipo().tipo_equipo

    equipo = equipos.registrar_equipo({"tipo_equipo": tipo}, mina, publicador=publicador)

    assert equipo.activo is True
    assert equipo.codigo_interno is None


def test_hu07_ca1_2_no_se_repite_el_codigo_interno(equipo, mina, publicador):
    """CA1.2: dos equipos no comparten código, aunque cambien las mayúsculas."""
    repetido = {"tipo_equipo": equipo.tipo_equipo, "codigo_interno": equipo.codigo_interno.lower()}

    with pytest.raises(ValidacionNegocio) as error:
        equipos.registrar_equipo(repetido, mina, publicador=publicador)

    assert error.value.campo == "codigo_interno"


def test_hu07_ca1_3_con_una_orden_abierta_no_se_reporta_otra(
    orden, datos_de_falla, mina, reloj, publicador
):
    """CA1.3 (RN26): el rechazo dice cuál es la orden vigente."""
    with pytest.raises(ValidacionNegocio) as error:
        ordenes.reportar_falla(datos_de_falla(), mina, publicador=publicador, reloj=reloj)

    assert orden.codigo in error.value.mensaje


def test_hu07_ca1_4_las_que_detienen_la_operacion_salen_primero(
    datos_de_falla, crear_equipo, mina, reloj, publicador
):
    """CA1.4: la prioridad en la oficina."""
    primera = ordenes.reportar_falla(
        datos_de_falla(detiene_operacion=True), mina, publicador=publicador, reloj=reloj
    )
    reloj.adelantar(hours=1)
    ordenes.reportar_falla(
        datos_de_falla(equipo=crear_equipo(), detiene_operacion=False),
        mina,
        publicador=publicador,
        reloj=reloj,
    )

    assert consultas.listar_ordenes().first() == primera


def test_hu07_ca1_5_la_fecha_de_la_falla_no_puede_ser_futura(
    datos_de_falla, mina, reloj, publicador
):
    """CA1.5."""
    de_manana = datos_de_falla(fecha_falla=date(2026, 12, 19))

    with pytest.raises(ValidacionNegocio) as error:
        ordenes.reportar_falla(de_manana, mina, publicador=publicador, reloj=reloj)

    assert error.value.campo == "fecha_falla"


def test_hu07_ca2_1_el_cambio_guarda_quien_y_avisa(
    orden_en_oficina, cambiar, taller, oficina, eventos
):
    """CA2.1: fecha, usuario, responsable y comentario."""
    orden = cambiar(
        orden_en_oficina,
        "entregar_al_taller",
        taller_externo=taller,
        responsable=oficina,
        comentario="Se deja con guía",
    )

    anotado = orden.historial.order_by("id").last()
    assert orden.estado == OrdenMantenimiento.EN_TALLER
    assert (anotado.usuario, anotado.usuario_responsable) == (oficina, oficina)
    assert anotado.comentario == "Se deja con guía"
    assert eventos[-1].nombre == "EtapaCambiada"


def test_hu07_ca2_2_de_reportado_no_se_pasa_al_taller(orden, cambiar, taller, oficina):
    """CA2.2: la transición no existe."""
    with pytest.raises(TransicionNoPermitida):
        cambiar(orden, "entregar_al_taller", taller_externo=taller, responsable=oficina)


def test_hu07_ca2_3_sin_taller_pasa_al_almacen_con_comentario(orden_en_oficina, cambiar):
    """CA2.3: sin comentario se rechaza."""
    with pytest.raises(ValidacionNegocio):
        cambiar(orden_en_oficina, "no_requiere_taller")

    orden = cambiar(orden_en_oficina, "no_requiere_taller", comentario="Solo era el cable")

    assert orden.estado == OrdenMantenimiento.EN_ALMACEN


def test_hu07_ca2_4_resuelta_en_la_mina_se_cierra(orden, cambiar, mina):
    """CA2.4: la registra la unidad minera, con comentario, y la orden se cierra."""
    orden = cambiar(orden, "resolver_en_mina", autor=mina, comentario="Se cambió el fusible")

    assert orden.estado == OrdenMantenimiento.EN_OPERACION
    assert orden.fecha_cierre is not None


def test_hu07_ca2_4_la_oficina_no_resuelve_en_la_mina(orden, cambiar):
    """CA2.4: cada etapa tiene su perfil."""
    with pytest.raises(SinPermiso):
        cambiar(orden, "resolver_en_mina", comentario="Se cambió el fusible")


def test_hu07_ca2_1_otra_persona_la_cambio_antes(orden_en_oficina, oficina, reloj, publicador):
    """CA2.1 · RN22: con la versión vieja, 409."""
    with pytest.raises(ConflictoVersion):
        ordenes.cambiar_etapa(
            orden_en_oficina,
            {"evento": "no_requiere_taller", "comentario": "x"},
            oficina,
            version=orden_en_oficina.version - 1,
            publicador=publicador,
            reloj=reloj,
        )


def test_hu07_ca3_1_el_responsable_puede_ser_un_usuario(orden_en_oficina, cambiar, taller, oficina):
    """CA3.1."""
    orden = cambiar(
        orden_en_oficina, "entregar_al_taller", taller_externo=taller, responsable=oficina
    )

    assert orden.historial.order_by("id").last().usuario_responsable == oficina


def test_hu07_ca3_2_o_un_tercero_por_su_nombre(orden_en_oficina, cambiar, taller, oficina):
    """CA3.2: queda el nombre del tercero y quién lo encargó."""
    orden = cambiar(
        orden_en_oficina,
        "entregar_al_taller",
        taller_externo=taller,
        responsable_tercero="  Juan   Pérez ",
    )

    anotado = orden.historial.order_by("id").last()
    assert anotado.responsable_tercero == "Juan Pérez"
    assert anotado.usuario == oficina


def test_hu07_ca3_3_entregar_o_recoger_exige_responsable(orden_en_oficina, cambiar, taller):
    """CA3.3."""
    with pytest.raises(ValidacionNegocio) as error:
        cambiar(orden_en_oficina, "entregar_al_taller", taller_externo=taller)

    assert error.value.campo == "responsable"


def test_hu07_ca5_2_en_taller_exige_el_taller(orden_en_oficina, cambiar, oficina):
    """CA5.2."""
    with pytest.raises(ValidacionNegocio) as error:
        cambiar(orden_en_oficina, "entregar_al_taller", responsable=oficina)

    assert error.value.campo == "taller_externo"


def test_hu07_ca6_1_la_baja_cierra_la_orden_y_desactiva_el_equipo(
    orden_en_oficina, oficina, reloj, publicador, eventos
):
    """CA6.1: equipo inactivo, con fecha y motivo."""
    ordenes.dar_de_baja(
        orden_en_oficina,
        {"motivo": "No tiene repuestos", "responsable": oficina},
        oficina,
        version=orden_en_oficina.version,
        publicador=publicador,
        reloj=reloj,
    )

    orden_en_oficina.refresh_from_db()
    equipo = Equipo.objects.get(pk=orden_en_oficina.equipo_id)
    assert orden_en_oficina.estado == OrdenMantenimiento.DADO_DE_BAJA
    assert orden_en_oficina.fecha_cierre is not None
    assert (equipo.activo, equipo.motivo_baja) == (False, "No tiene repuestos")
    assert equipo.fecha_baja == reloj.ahora()
    assert eventos[-1].nombre == "EquipoDadoDeBaja"


def test_hu07_ca6_2_la_baja_exige_motivo(orden_en_oficina, oficina, reloj, publicador):
    """CA6.2."""
    with pytest.raises(ValidacionNegocio) as error:
        ordenes.dar_de_baja(
            orden_en_oficina,
            {"motivo": " ", "responsable": oficina},
            oficina,
            version=orden_en_oficina.version,
            publicador=publicador,
            reloj=reloj,
        )

    assert error.value.campo == "motivo"


def test_hu07_ca6_3_un_equipo_de_baja_no_admite_reportes(
    orden_en_oficina, datos_de_falla, oficina, mina, reloj, publicador
):
    """CA6.3 (RN26)."""
    ordenes.dar_de_baja(
        orden_en_oficina,
        {"motivo": "Sin reparación", "responsable": oficina},
        oficina,
        version=orden_en_oficina.version,
        publicador=publicador,
        reloj=reloj,
    )

    with pytest.raises(ValidacionNegocio) as error:
        ordenes.reportar_falla(datos_de_falla(), mina, publicador=publicador, reloj=reloj)

    assert error.value.campo == "equipo"


def test_hu07_ca7_1_una_orden_cerrada_suma_cada_etapa(orden, cambiar, mina, reloj):
    """CA7.1: el total fuera de operación y el de cada etapa recorrida."""
    reloj.adelantar(hours=3)
    cambiar(orden, "resolver_en_mina", autor=mina, comentario="Fusible")
    reloj.adelantar(days=2)

    medidos = tiempos.medir_tiempos_de_la_orden(orden, reloj.ahora())

    assert medidos["total"] == timedelta(hours=3)
    assert medidos["etapas"][0] == {
        "etapa": "ESPERA_EN_MINA",
        "duracion": timedelta(hours=3),
        "en_curso": False,
    }


def test_hu07_ca7_2_una_abierta_cuenta_hasta_ahora(orden_en_oficina, reloj):
    """CA7.2: la etapa actual está en curso."""
    reloj.adelantar(hours=5)

    medidos = tiempos.medir_tiempos_de_la_orden(orden_en_oficina, reloj.ahora())

    espera = medidos["etapas"][2]
    assert medidos["en_curso"] is True
    assert medidos["total"] == timedelta(hours=5)
    assert (espera["etapa"], espera["duracion"], espera["en_curso"]) == (
        "ESPERA_EN_OFICINA",
        timedelta(hours=5),
        True,
    )


def test_hu07_ca7_3_una_etapa_no_recorrida_no_tiene_tiempo(orden):
    """CA7.3: sin tiempo, no cero."""
    medidos = tiempos.medir_tiempos_de_la_orden(orden, orden.fecha_reporte)

    taller = medidos["etapas"][3]
    assert (taller["etapa"], taller["duracion"]) == ("TALLER", None)


def test_hu07_ca8_1_las_abiertas_dicen_donde_estan(orden_en_oficina, oficina, reloj):
    """CA8.1: ubicación, responsable y tiempo transcurrido."""
    reloj.adelantar(hours=2)

    fila = consultas.ubicar_equipos(consultas.listar_ordenes(), reloj.ahora())[0]

    assert fila["ubicacion"] == "OFICINA"
    assert fila["orden"] == orden_en_oficina
    assert fila["fuera_de_operacion"] == timedelta(hours=2)


def test_hu07_ca8_3_el_historial_del_equipo_tiene_todas_sus_ordenes(
    orden, cambiar, datos_de_falla, mina, reloj, publicador
):
    """CA8.3."""
    cambiar(orden, "resolver_en_mina", autor=mina, comentario="Fusible")
    reloj.adelantar(days=1)
    segunda = ordenes.reportar_falla(
        datos_de_falla(fecha_falla=date(2026, 12, 19)), mina, publicador=publicador, reloj=reloj
    )

    del_equipo = consultas.listar_ordenes_del_equipo(orden.equipo)

    assert list(del_equipo) == [segunda, orden]
