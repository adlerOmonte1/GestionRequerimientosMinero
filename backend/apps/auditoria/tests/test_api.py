"""Pruebas de la API de auditoría (CU-09.1 y CU-09.4).

Las operaciones de otras apps se provocan por sus rutas, sin importar su código.
"""

from datetime import UTC, datetime

import pytest

from apps.auditoria.models import EventoAuditoria
from apps.auditoria.tests.factories import EventoAuditoriaFactory

pytestmark = pytest.mark.django_db

CLAVE_DE_LAS_FABRICAS = "Clave-segura-123"  # la de UsuarioFactory
AUDITORIA = "/api/v1/auditoria/"


def listar_eventos(cliente, **filtros) -> list:
    respuesta = cliente.get(AUDITORIA, filtros)
    assert respuesta.status_code == 200, respuesta.data
    return respuesta.data["results"]


def test_hu09_ca1_1_agregar_editar_y_desactivar_quedan_auditados(api_como, administrador):
    """HU09 CA1.1 · Dada una creación, una modificación y una desactivación, cuando se realizan,
    entonces cada una queda con su usuario y sus valores."""
    cliente = api_como(administrador)
    creado = cliente.post(
        "/api/v1/catalogos/frentes-area/", {"nombre": "Bocamina 3"}, format="json"
    )
    ruta = f"/api/v1/catalogos/frentes-area/{creado.data['id']}/"

    cliente.patch(ruta, {"nombre": "Bocamina tres"}, format="json")
    cliente.post(f"{ruta}desactivar/")

    eventos = list(EventoAuditoria.objects.order_by("id"))
    assert [evento.accion for evento in eventos] == ["CREAR", "MODIFICAR", "DESACTIVAR"]
    assert {evento.usuario for evento in eventos} == {administrador}
    assert eventos[1].valores_anteriores == {"nombre": "Bocamina 3"}
    assert eventos[1].valores_nuevos == {"nombre": "Bocamina tres"}


def test_hu09_ca1_3_un_valor_rechazado_no_deja_auditoria(api_como, administrador):
    """HU09 CA1.3 · Dada una operación que se rechaza, cuando se consulta la auditoría, entonces
    no figura."""
    cliente = api_como(administrador)
    cliente.post("/api/v1/catalogos/frentes-area/", {"nombre": "Bocamina 3"}, format="json")

    repetido = cliente.post(
        "/api/v1/catalogos/frentes-area/", {"nombre": "BOCAMINA 3"}, format="json"
    )

    assert repetido.status_code == 400
    assert EventoAuditoria.objects.count() == 1


@pytest.mark.parametrize(
    "clave",
    [
        "plazo_alerta_urgente_min",
        "plazo_alerta_regular_min",
        "sesion_inactividad_min",
        "intentos_fallidos_bloqueo",
        "bloqueo_duracion_min",
        "foto_tamano_max_kb",
    ],
)
def test_hu09_ca1_1_cada_parametro_se_puede_cambiar_con_la_auditoria_activa(
    api_como, administrador, clave
):
    """HU09 CA1.1 · Dado el cambio de cualquier parámetro, cuando se guarda, entonces queda
    auditado con el valor anterior y el nuevo, sin que la clave exceda el código."""
    respuesta = api_como(administrador).patch(
        f"/api/v1/catalogos/parametros/{clave}/", {"valor": "7"}, format="json"
    )

    assert respuesta.status_code == 200, respuesta.data
    (evento,) = EventoAuditoria.objects.all()
    assert evento.valores_nuevos == {"parametro": clave, "valor": "7"}
    assert evento.codigo_entidad is None


def test_hu09_ca1_4_quedan_los_ingresos_correctos_y_los_fallidos(api, oficina):
    """HU09 CA1.4 · Dados inicios de sesión exitosos y fallidos, cuando ocurren, entonces quedan
    en la auditoría (también el de un usuario que no existe)."""
    url = "/api/v1/sesion/iniciar/"

    api.post(url, {"username": "oficina1", "clave": "mala"}, format="json")
    api.post(url, {"username": "nadie", "clave": "mala"}, format="json")
    api.post(url, {"username": "oficina1", "clave": CLAVE_DE_LAS_FABRICAS}, format="json")

    eventos = list(EventoAuditoria.objects.order_by("id"))
    assert [(evento.accion, evento.entidad_id) for evento in eventos] == [
        ("SESION_FALLIDA", oficina.pk),
        ("SESION_FALLIDA", 0),
        ("INICIAR_SESION", oficina.pk),
    ]
    assert eventos[1].valores_nuevos == {"username": "nadie"}


def test_hu09_ca1_2_la_api_no_permite_escribir_en_la_auditoria(api_como, administrador):
    """HU09 CA1.2 · Dado el Administrador, cuando intenta crear, modificar o borrar un registro
    por la API, entonces no existe la operación."""
    cliente = api_como(administrador)
    evento = EventoAuditoriaFactory()

    assert cliente.post(AUDITORIA, {}).status_code == 405
    assert cliente.patch(f"{AUDITORIA}{evento.pk}/", {}).status_code == 405
    assert cliente.delete(f"{AUDITORIA}{evento.pk}/").status_code == 405


def test_hu09_ca4_1_filtra_por_usuario_accion_entidad_y_fechas(api_como, administrador, oficina):
    """HU09 CA4.1 · Dados registros de auditoría, cuando el Administrador filtra por usuario,
    rango de fechas y tipo de operación, entonces se listan los que cumplen."""
    del_dia_10 = EventoAuditoriaFactory(
        usuario=administrador, accion="CREAR", fecha_hora=datetime(2026, 12, 10, 15, tzinfo=UTC)
    )
    del_dia_12 = EventoAuditoriaFactory(
        usuario=oficina,
        accion="MODIFICAR",
        entidad="vehiculo",
        fecha_hora=datetime(2026, 12, 12, 15, tzinfo=UTC),
    )
    cliente = api_como(administrador)

    def ids(**filtros):
        return [evento["id"] for evento in listar_eventos(cliente, **filtros)]

    assert ids() == [del_dia_12.pk, del_dia_10.pk]  # el más reciente primero
    assert ids(usuario=oficina.pk) == [del_dia_12.pk]
    assert ids(accion="CREAR") == [del_dia_10.pk]
    assert ids(entidad="vehiculo") == [del_dia_12.pk]
    assert ids(desde="2026-12-11") == [del_dia_12.pk]
    assert ids(hasta="2026-12-11") == [del_dia_10.pk]
    assert ids(desde="2026-12-12", hasta="2026-12-12", usuario=oficina.pk) == [del_dia_12.pk]


def test_hu09_ca4_1_el_rango_de_fechas_usa_la_hora_de_lima(api_como, administrador):
    """HU09 CA4.1 · Dado un registro de las 23:30 de Lima (ya es el día siguiente en UTC), cuando
    se filtra por el día de Lima, entonces aparece en ese día."""
    de_noche = EventoAuditoriaFactory(fecha_hora=datetime(2026, 12, 11, 4, 30, tzinfo=UTC))

    eventos = listar_eventos(api_como(administrador), desde="2026-12-10", hasta="2026-12-10")

    assert [evento["id"] for evento in eventos] == [de_noche.pk]


def test_hu09_ca4_1_buscar_encuentra_por_codigo_usuario_motivo_o_valores(
    api_como, administrador, oficina
):
    """HU09 CA4.1 · Dado el texto buscado, cuando coincide con el código, el usuario, el motivo o
    un valor, entonces se lista."""
    por_codigo = EventoAuditoriaFactory(codigo_entidad="ABC123")
    por_usuario = EventoAuditoriaFactory(usuario=oficina)
    por_motivo = EventoAuditoriaFactory(motivo="Cuenta bloqueada")
    por_valor = EventoAuditoriaFactory(valores_nuevos={"nombre": "Bocamina"})
    cliente = api_como(administrador)

    def ids(texto):
        return [evento["id"] for evento in listar_eventos(cliente, buscar=texto)]

    assert ids("abc1") == [por_codigo.pk]
    assert ids("oficina1") == [por_usuario.pk]
    assert ids("bloqueada") == [por_motivo.pk]
    assert ids("bocamina") == [por_valor.pk]


def test_hu09_ca4_2_un_registro_muestra_el_valor_anterior_y_el_nuevo(api_como, administrador):
    """HU09 CA4.2 · Dado un registro, cuando se abre, entonces muestra los valores anterior y
    posterior de cada dato modificado."""
    evento = EventoAuditoriaFactory(
        usuario=administrador,
        accion="MODIFICAR",
        valores_anteriores={"cargo": None, "rol": "OFICINA"},
        valores_nuevos={"cargo": "Jefa de compras", "rol": "OFICINA"},
    )

    respuesta = api_como(administrador).get(f"{AUDITORIA}{evento.pk}/")

    assert respuesta.status_code == 200
    assert respuesta.data["cambios"] == [
        {"campo": "cargo", "anterior": None, "nuevo": "Jefa de compras"},
        {"campo": "rol", "anterior": "OFICINA", "nuevo": "OFICINA"},
    ]
    assert respuesta.data["usuario_nombre"] == administrador.nombre_completo
    assert respuesta.data["fecha_hora"].endswith("-05:00")  # hora de Lima (CG7)


@pytest.mark.parametrize(
    ("valores", "codigo", "entidad_id", "referencia"),
    [
        (None, "ABC123", 4, "ABC123"),
        ({"username": "jperez"}, None, 0, "jperez"),
        ({"parametro": "plazo_alerta_urgente_min"}, None, 2, "plazo_alerta_urgente_min"),
        ({"activo": False}, None, 9, "#9"),
    ],
)
def test_hu09_ca4_2_cada_registro_dice_a_que_se_refiere(
    api_como, administrador, valores, codigo, entidad_id, referencia
):
    """HU09 CA4.2 · Dado un registro, cuando se lista, entonces muestra el código, el nombre o el
    número del dato afectado."""
    EventoAuditoriaFactory(valores_nuevos=valores, codigo_entidad=codigo, entidad_id=entidad_id)

    (evento,) = listar_eventos(api_como(administrador))

    assert evento["referencia"] == referencia


def test_hu09_ca4_2_el_usuario_se_muestra_con_su_inicial_y_primer_apellido(
    api_como, administrador, oficina
):
    """HU09 CA4.2 · Dado un registro con usuario, cuando se consulta, entonces trae además su
    nombre corto, como lo muestra la pantalla: «M. Vásquez»."""
    oficina.nombres, oficina.apellidos = "Milagros Rosa", "Vásquez Soto"
    oficina.save()
    EventoAuditoriaFactory(usuario=oficina)
    EventoAuditoriaFactory(usuario=None, accion="SESION_FALLIDA")

    eventos = listar_eventos(api_como(administrador))

    assert sorted(evento["usuario_nombre_corto"] or "" for evento in eventos) == ["", "M. Vásquez"]


def test_hu09_ca4_2_un_registro_de_usuario_o_catalogo_dice_cual_es(api_como, administrador):
    """HU09 CA4.2 · Dado el cambio de un usuario o de un catálogo, cuando se lista, entonces se
    ve cuál es: el nombre de usuario o el nombre del valor."""
    cliente = api_como(administrador)
    creado = cliente.post(
        "/api/v1/catalogos/frentes-area/", {"nombre": "Bocamina 3"}, format="json"
    )
    cliente.post(f"/api/v1/catalogos/frentes-area/{creado.data['id']}/desactivar/")
    EventoAuditoriaFactory(accion="INICIAR_SESION", entidad_id=administrador.pk)

    referencias = [evento["referencia"] for evento in listar_eventos(cliente)]

    assert sorted(referencias) == ["Bocamina 3", "Bocamina 3", "admin"]


def test_hu09_ca4_3_solo_el_administrador_consulta_la_auditoria(api, api_como, oficina, mina):
    """HU09 CA4.3 · Dado un usuario que no es Administrador, cuando intenta acceder a la
    auditoría, entonces el sistema se lo impide."""
    evento = EventoAuditoriaFactory()

    assert api.get(AUDITORIA).status_code == 401
    for usuario in (oficina, mina):
        assert api_como(usuario).get(AUDITORIA).status_code == 403
        assert api_como(usuario).get(f"{AUDITORIA}{evento.pk}/").status_code == 403


def test_hu09_ca4_1_con_una_fecha_mal_escrita_responde_400(api_como, administrador):
    """HU09 CA4.1 · Dado un filtro de fecha mal escrito, cuando se consulta, entonces se rechaza
    con un mensaje en español (CG2)."""
    respuesta = api_como(administrador).get(AUDITORIA, {"desde": "ayer"})

    assert respuesta.status_code == 400
    assert respuesta.data["error"] == "ValidacionNegocio"
