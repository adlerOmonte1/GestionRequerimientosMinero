"""Casos de uso de catalogos sin pasar por HTTP: catálogos base (CU-01.4), ítems (CU-01.5),
parámetros (CU-01.6), vehículos (CU-05.1) y talleres (CU-07.5)."""

import pytest

from apps.catalogos.models import (
    CategoriaItem,
    Chofer,
    FrenteArea,
    ItemCatalogo,
    MotivoNoEnvio,
    ParametroSistema,
    TallerExterno,
    TipoEquipo,
    TipoVehiculo,
    UnidadMedida,
    Vehiculo,
)
from apps.catalogos.repositories import (
    FrenteAreaRepositorio,
    ItemCatalogoRepositorio,
    MotivoNoEnvioRepositorio,
    TallerExternoRepositorio,
    TipoEquipoRepositorio,
    UnidadMedidaRepositorio,
)
from apps.catalogos.services import catalogos, items, parametros, vehiculos
from common.eventos import PublicadorEventos
from common.excepciones import ValidacionNegocio

from .factories import ItemCatalogoFactory

pytestmark = pytest.mark.django_db

PLAZO_URGENTE = "plazo_alerta_urgente_min"


def _rechazo(funcion, *args, **kwargs) -> ValidacionNegocio:
    with pytest.raises(ValidacionNegocio) as error:
        funcion(*args, **kwargs)
    return error.value


@pytest.fixture
def caja(db):
    return UnidadMedida.objects.get(nombre="caja")


@pytest.fixture
def vehiculo_nuevo(db):
    return {
        "placa": "ABC-123",
        "tipo_vehiculo": TipoVehiculo.objects.get(nombre="Camioneta"),
        "titularidad": Vehiculo.PROPIO,
        "conductor": {"nombres": "Luis", "apellidos": "Quispe Rojas"},
    }


# --- CU-01.4 · Gestionar los catálogos base --------------------------------------------------


@pytest.mark.parametrize(
    ("modelo", "cantidad"),
    [
        (UnidadMedida, 33),
        (CategoriaItem, 10),
        (MotivoNoEnvio, 8),
        (TipoEquipo, 6),
        (TipoVehiculo, 4),
        (FrenteArea, 4),
        (ParametroSistema, 6),
    ],
)
def test_hu01_ca4_1_el_sistema_recien_instalado_trae_los_valores_iniciales(modelo, cantidad):
    """CA4.1. Dado el sistema recién instalado, cuando se consulta cualquier catálogo, entonces
    contiene los valores iniciales del numeral 9.8 de la especificación de requerimientos.
    """

    assert modelo.objects.count() == cantidad


def test_hu01_ca4_1_los_tipos_de_vehiculo_traen_su_clase_y_las_unidades_su_grupo():
    """CA4.1. Dado el sistema recién instalado, cuando se consulta cualquier catálogo, entonces
    contiene los valores iniciales del numeral 9.8 de la especificación de requerimientos.
    """

    clases = dict(TipoVehiculo.objects.values_list("nombre", "clase"))

    assert clases == {"Camioneta": "MENOR", "Volquete": "MAYOR", "Camión": "MAYOR", "Otro": "MENOR"}
    assert UnidadMedida.objects.get(nombre="galón").grupo == UnidadMedida.VOLUMEN


def test_hu01_ca4_2_agregar_un_valor_lo_deja_vigente_y_publica_el_evento(
    administrador, publicador, eventos
):
    """CA4.2. Dado el Administrador en un catálogo, cuando agrega o desactiva un valor, entonces el
    cambio se refleja en los formularios sin alterar los registros anteriores que lo usan.
    """

    frente = catalogos.crear_valor(
        FrenteAreaRepositorio, {"nombre": "Laboratorio"}, administrador, publicador=publicador
    )

    assert frente in FrenteAreaRepositorio.vigentes()
    (evento,) = eventos
    assert (evento.nombre, evento.accion, evento.entidad) == (
        "CatalogoModificado",
        "CREAR",
        "frente_area",
    )
    assert evento.entidad_id == frente.pk
    assert evento.usuario_id == administrador.pk
    assert evento.valores_nuevos == {"nombre": "Laboratorio", "activo": True}


def test_hu01_ca4_2_desactivar_un_valor_no_altera_los_registros_que_lo_usan(
    administrador, publicador, eventos, caja
):
    """CA4.2. Dado el Administrador en un catálogo, cuando agrega o desactiva un valor, entonces el
    cambio se refleja en los formularios sin alterar los registros anteriores que lo usan.
    """
    item = ItemCatalogoFactory(nombre="Clavos de 3 pulgadas", unidad_medida=caja)

    catalogos.desactivar_valor(caja, administrador, publicador=publicador)

    item.refresh_from_db()
    assert caja not in UnidadMedidaRepositorio.vigentes()
    assert item.unidad_medida == caja
    assert eventos[0].valores_anteriores == {"nombre": caja.nombre, "activo": True}
    assert eventos[0].valores_nuevos == {"nombre": caja.nombre, "activo": False}


def test_hu01_ca4_2_un_valor_desactivado_se_puede_volver_a_activar(
    administrador, publicador, eventos, caja
):
    """CA4.2. Dado el Administrador en un catálogo, cuando agrega o desactiva un valor, entonces el
    cambio se refleja en los formularios sin alterar los registros anteriores que lo usan.
    """
    catalogos.desactivar_valor(caja, administrador, publicador=publicador)

    catalogos.activar_valor(caja, administrador, publicador=publicador)

    assert caja in UnidadMedidaRepositorio.vigentes()
    assert [evento.valores_nuevos["activo"] for evento in eventos] == [False, True]
    assert _rechazo(catalogos.activar_valor, caja, administrador, publicador=publicador)


def test_hu01_ca4_2_editar_publica_solo_lo_que_cambio(administrador, publicador, eventos):
    """CA4.2. Dado el Administrador en un catálogo, cuando agrega o desactiva un valor, entonces el
    cambio se refleja en los formularios sin alterar los registros anteriores que lo usan.
    """
    motivo = MotivoNoEnvio.objects.get(nombre="Mal pedido")

    catalogos.actualizar_valor(
        MotivoNoEnvioRepositorio, motivo, {"nombre": "Pedido mal hecho"}, administrador,
        publicador=publicador,
    )  # fmt: skip

    motivo.refresh_from_db()
    assert motivo.nombre == "Pedido mal hecho"
    assert eventos[0].valores_anteriores == {"nombre": "Mal pedido"}
    assert eventos[0].valores_nuevos == {"nombre": "Pedido mal hecho"}


@pytest.mark.parametrize("escrito", ["CAJA", "caja", "  caja  ", "Cája", "CAJA "])
def test_hu01_ca4_3_un_valor_existente_con_otras_mayusculas_o_tildes_se_impide(
    escrito, administrador, publicador, eventos
):
    """CA4.3. Dado un valor ya existente, escrito con otras mayúsculas o tildes, cuando se intenta
    agregarlo de nuevo, entonces el sistema lo impide.
    """
    unidad_repetida = {"nombre": escrito, "grupo": UnidadMedida.EMPAQUE}

    error = _rechazo(
        catalogos.crear_valor,
        UnidadMedidaRepositorio,
        unidad_repetida,
        administrador,
        publicador=publicador,
    )

    assert error.campo == "nombre"
    assert error.mensaje == "Ya existe un valor con ese nombre en unidades de medida."
    assert eventos == []


def test_hu01_ca4_3_editar_un_valor_con_el_nombre_de_otro_se_impide_pero_no_consigo_mismo(
    administrador, publicador
):
    """CA4.3. Dado un valor ya existente, escrito con otras mayúsculas o tildes, cuando se intenta
    agregarlo de nuevo, entonces el sistema lo impide. (El propio valor no cuenta como repetido.)
    """
    motivo = MotivoNoEnvio.objects.get(nombre="Mal pedido")
    bomba = TipoEquipo.objects.get(nombre="Bomba")

    assert _rechazo(
        catalogos.actualizar_valor, MotivoNoEnvioRepositorio, motivo, {"nombre": "NO NECESARIO"},
        administrador, publicador=publicador,
    )  # fmt: skip
    catalogos.actualizar_valor(
        TipoEquipoRepositorio, bomba, {"nombre": "BOMBA"}, administrador, publicador=publicador
    )
    assert TipoEquipo.objects.get(pk=bomba.pk).nombre == "BOMBA"


def test_hu07_ca5_3_un_taller_con_el_nombre_de_otro_se_advierte_antes_de_guardar(
    oficina, publicador
):
    """CU-07.5 CA5.3. Dado un nombre de taller igual a uno existente, cuando se intenta registrar,
    entonces el sistema advierte la posible duplicidad antes de guardar.
    """
    catalogos.crear_valor(
        TallerExternoRepositorio, {"nombre": "Taller Mecánico Andino", "telefono": "054-123456"},
        oficina, publicador=publicador,
    )  # fmt: skip

    error = _rechazo(
        catalogos.crear_valor, TallerExternoRepositorio, {"nombre": "TALLER MECANICO ANDINO"},
        oficina, publicador=publicador,
    )  # fmt: skip

    assert error.mensaje == "Ya existe un valor con ese nombre en talleres externos."
    assert TallerExterno.objects.count() == 1


# --- CU-01.5 · Alimentar el catálogo de ítems con el uso ------------------------------------


def test_hu01_ca5_1_una_descripcion_nueva_se_incorpora_al_catalogo(oficina, publicador, caja):
    """CA5.1. Dado un pedido con una descripción que no existe en el catálogo, cuando se envía,
    entonces la descripción se incorpora al catálogo de ítems.
    """

    item, incorporado = items.incorporar_item(
        "Clavos de 3 pulgadas", oficina, unidad_medida=caja, publicador=publicador
    )

    assert incorporado is True
    assert (item.activo, item.unidad_medida, item.usuario_creacion) == (True, caja, oficina)


@pytest.mark.parametrize(
    "escrita", ["clavos de 3 PULGADAS", "  Clavos  de 3 pulgadas ", "Clávos de 3 pulgadas"]
)
def test_hu01_ca5_2_una_descripcion_existente_con_otra_escritura_no_se_duplica(
    escrita, oficina, publicador, caja
):
    """CA5.2. Dada una descripción ya existente, escrita con otras mayúsculas, tildes o espacios,
    cuando se envía en otro pedido, entonces no se duplica en el catálogo.
    """
    original, _ = items.incorporar_item("Clavos de 3 pulgadas", oficina, publicador=publicador)

    item, incorporado = items.incorporar_item(
        escrita, oficina, unidad_medida=caja, publicador=publicador
    )

    assert (incorporado, item.pk, ItemCatalogo.objects.count()) == (False, original.pk, 1)
    assert ItemCatalogo.objects.get(pk=original.pk).unidad_medida == caja  # la última usada


def test_hu01_ca5_3_un_item_desactivado_deja_de_sugerirse_sin_alterar_los_pedidos(
    administrador, oficina, publicador
):
    """CA5.3. Dada una descripción incorporada por error, cuando el Administrador la desactiva,
    entonces deja de sugerirse sin alterar los pedidos que la usaron.
    """
    error, _ = items.incorporar_item("Clavos de 3 pulgadsa", oficina, publicador=publicador)
    items.incorporar_item("Clavos de 3 pulgadas", oficina, publicador=publicador)

    catalogos.desactivar_valor(error, administrador, publicador=publicador)

    sugeridos = ItemCatalogoRepositorio.buscar(ItemCatalogoRepositorio.vigentes(), "CLÁVOS")
    assert [item.nombre for item in sugeridos] == ["Clavos de 3 pulgadas"]
    repetido, incorporado = items.incorporar_item("clavos de 3 pulgadsa", oficina)
    assert (repetido.pk, repetido.activo, incorporado) == (error.pk, False, False)


# --- CU-01.6 · Configurar los parámetros de operación ----------------------------------------


def test_hu01_ca6_1_el_plazo_nuevo_se_lee_en_el_siguiente_uso(administrador, publicador):
    """CA6.1. Dado el Administrador en los parámetros, cuando modifica el plazo de alerta de los
    pedidos urgentes o de los regulares, entonces las alertas posteriores usan el nuevo plazo.
    """
    assert parametros.leer_parametro(PLAZO_URGENTE) == 30
    plazo = ParametroSistema.objects.get(clave=PLAZO_URGENTE)

    parametros.configurar_parametro(plazo, "45", administrador, publicador=publicador)

    assert parametros.leer_parametro(PLAZO_URGENTE) == 45


@pytest.mark.parametrize("valor_enviado", ["", "0", "-30", "treinta"])
def test_hu01_ca6_2_un_valor_vacio_cero_o_negativo_se_rechaza_y_no_cambia_nada(
    valor_enviado, administrador, publicador, eventos
):
    """CA6.2. Dado un valor vacío, cero o negativo, cuando se intenta guardar, entonces el sistema
    lo rechaza con un mensaje claro.
    """
    plazo = ParametroSistema.objects.get(clave=PLAZO_URGENTE)

    error = _rechazo(
        parametros.configurar_parametro, plazo, valor_enviado, administrador, publicador=publicador
    )

    assert error.campo == "valor"
    assert parametros.leer_parametro(PLAZO_URGENTE) == 30
    assert eventos == []


def test_hu01_ca6_3_el_cambio_queda_con_el_valor_anterior_y_el_nuevo(
    administrador, publicador, eventos, reloj
):
    """CA6.3. Dado un cambio de parámetro, cuando se guarda, entonces queda en la auditoría con el
    valor anterior y el nuevo.
    """
    plazo = ParametroSistema.objects.get(clave=PLAZO_URGENTE)

    parametros.configurar_parametro(plazo, "45", administrador, publicador=publicador, reloj=reloj)

    (evento,) = eventos
    assert (evento.nombre, evento.accion, evento.codigo_entidad) == (
        "ParametroModificado",
        "MODIFICAR",
        None,
    )
    assert evento.valores_anteriores == {"parametro": PLAZO_URGENTE, "valor": "30"}
    assert evento.valores_nuevos == {"parametro": PLAZO_URGENTE, "valor": "45"}
    plazo.refresh_from_db()
    assert (plazo.usuario_actualizacion, plazo.fecha_actualizacion) == (
        administrador,
        reloj.ahora(),
    )


def test_hu01_ca6_3_sin_cambio_no_hay_evento_y_si_el_evento_falla_nada_cambia(
    administrador, publicador, eventos
):
    """CA6.3. Dado un cambio de parámetro, cuando se guarda, entonces queda en la auditoría con el
    valor anterior y el nuevo. (Sin cambio no hay nada que auditar; sin auditoría no hay cambio.)
    """
    plazo = ParametroSistema.objects.get(clave=PLAZO_URGENTE)
    parametros.configurar_parametro(plazo, "30", administrador, publicador=publicador)
    assert eventos == []

    def auditoria_que_falla(evento):
        raise RuntimeError("la auditoría no pudo guardar")

    publicador_con_falla = PublicadorEventos()
    publicador_con_falla.suscribir(auditoria_que_falla)
    with pytest.raises(RuntimeError):
        parametros.configurar_parametro(plazo, "45", administrador, publicador=publicador_con_falla)

    assert ParametroSistema.objects.get(clave=PLAZO_URGENTE).valor == "30"


# --- CU-05.1 · Registrar vehículos con su conductor habitual ---------------------------------


def test_hu05_ca1_1_el_vehiculo_queda_con_su_conductor_y_su_clase(
    oficina, publicador, eventos, vehiculo_nuevo
):
    """CA1.1. Dado un usuario de oficina, cuando registra placa, tipo, titularidad y nombres y
    apellidos del conductor, entonces el vehículo queda en el catálogo con su clase (menor o
    mayor) calculada según el tipo.
    """
    vehiculo_nuevo["conductor"].update({"dni": "45678912", "telefono": "987654321"})

    vehiculo = vehiculos.registrar_vehiculo(vehiculo_nuevo, oficina, publicador=publicador)

    assert (vehiculo.placa, vehiculo.clase, vehiculo.activo) == ("ABC123", "MENOR", True)
    assert vehiculo.chofer_habitual.nombre_completo == "Luis Quispe Rojas"
    (evento,) = eventos
    assert (evento.nombre, evento.codigo_entidad) == ("VehiculoRegistrado", "ABC123")
    assert "45678912" not in str(evento) and "987654321" not in str(evento)  # RNF13


def test_hu05_ca1_1_un_volquete_es_de_clase_mayor(oficina, publicador, vehiculo_nuevo):
    """CA1.1. Dado un usuario de oficina, cuando registra placa, tipo, titularidad y nombres y
    apellidos del conductor, entonces el vehículo queda en el catálogo con su clase (menor o
    mayor) calculada según el tipo.
    """
    vehiculo_nuevo["tipo_vehiculo"] = TipoVehiculo.objects.get(nombre="Volquete")

    vehiculo = vehiculos.registrar_vehiculo(vehiculo_nuevo, oficina, publicador=publicador)

    assert vehiculo.clase == TipoVehiculo.MAYOR


@pytest.mark.parametrize("campo", ["nombres", "apellidos"])
def test_hu05_ca1_1_el_conductor_exige_nombres_y_apellidos(
    campo, oficina, publicador, vehiculo_nuevo
):
    """CA1.1. Dado un usuario de oficina, cuando registra placa, tipo, titularidad y nombres y
    apellidos del conductor, entonces el vehículo queda en el catálogo con su clase (menor o
    mayor) calculada según el tipo.
    """
    vehiculo_nuevo["conductor"][campo] = "  "

    error = _rechazo(vehiculos.registrar_vehiculo, vehiculo_nuevo, oficina, publicador=publicador)

    assert error.campo == f"conductor.{campo}"
    assert not Chofer.objects.exists()


def test_hu05_ca1_1_un_dni_ya_registrado_en_otro_conductor_se_impide(
    oficina, publicador, vehiculo_nuevo
):
    """CA1.1. Dado un usuario de oficina, cuando registra placa, tipo, titularidad y nombres y
    apellidos del conductor, entonces el vehículo queda en el catálogo con su clase (menor o
    mayor) calculada según el tipo. (Un mismo DNI no identifica a dos conductores.)
    """
    vehiculo_nuevo["conductor"]["dni"] = "45678912"
    vehiculos.registrar_vehiculo(vehiculo_nuevo, oficina, publicador=publicador)

    otro = {**vehiculo_nuevo, "placa": "XYZ-987"}
    error = _rechazo(vehiculos.registrar_vehiculo, otro, oficina, publicador=publicador)

    assert error.mensaje == "Ya existe un conductor con ese DNI."


@pytest.mark.parametrize("repetida", ["abc123", "ABC-123", " abc 123 ", "Abc-123"])
def test_hu05_ca1_2_una_placa_repetida_con_otra_escritura_se_impide(
    repetida, oficina, publicador, eventos, vehiculo_nuevo
):
    """CA1.2. Dada una placa ya registrada, escrita con otras mayúsculas, espacios o guiones,
    cuando se intenta registrar de nuevo, entonces el sistema lo impide.
    """
    vehiculos.registrar_vehiculo(vehiculo_nuevo, oficina, publicador=publicador)
    eventos.clear()

    otro = {**vehiculo_nuevo, "placa": repetida}
    error = _rechazo(vehiculos.registrar_vehiculo, otro, oficina, publicador=publicador)

    assert (error.campo, error.mensaje) == ("placa", "Ya existe un vehículo con esa placa.")
    assert (Vehiculo.objects.count(), Chofer.objects.count(), eventos) == (1, 1, [])


@pytest.mark.parametrize("titularidad", [Vehiculo.ALQUILADO, Vehiculo.TERCEROS])
@pytest.mark.parametrize("propietario", [None, "", "   "])
def test_hu05_ca1_3_un_vehiculo_que_no_es_propio_exige_propietario_o_empresa(
    titularidad, propietario, oficina, publicador, vehiculo_nuevo
):
    """CA1.3. Dado un vehículo que no es propio, cuando se registra sin propietario o empresa,
    entonces el sistema exige ese dato.
    """
    vehiculo_nuevo.update({"titularidad": titularidad, "propietario": propietario})

    error = _rechazo(vehiculos.registrar_vehiculo, vehiculo_nuevo, oficina, publicador=publicador)

    assert (error.campo, error.mensaje) == (
        "propietario",
        "Indique el propietario o la empresa del vehículo.",
    )


def test_hu05_ca1_3_con_su_empresa_se_registra_y_uno_propio_no_la_necesita(
    oficina, publicador, vehiculo_nuevo
):
    """CA1.3. Dado un vehículo que no es propio, cuando se registra sin propietario o empresa,
    entonces el sistema exige ese dato. (Con la empresa sí se registra; si es propio, no se pide.)
    """
    propio = vehiculos.registrar_vehiculo(vehiculo_nuevo, oficina, publicador=publicador)
    alquilado = {
        **vehiculo_nuevo,
        "placa": "XYZ-987",
        "titularidad": Vehiculo.ALQUILADO,
        "propietario": "Transportes Misti SAC",
    }

    vehiculo = vehiculos.registrar_vehiculo(alquilado, oficina, publicador=publicador)

    assert propio.propietario is None
    assert vehiculo.propietario == "Transportes Misti SAC"
