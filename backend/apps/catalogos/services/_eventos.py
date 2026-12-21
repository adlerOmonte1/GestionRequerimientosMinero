"""Eventos de auditoría de los catálogos base · CU-01.4 y CU-01.5 (los guardará el módulo 3).

Agregar, editar, desactivar y activar un valor publican `CatalogoModificado`; la desactivación y
la reactivación llevan el cambio del campo `activo`.
"""

from common.eventos import Accion, EventoDominio, PublicadorEventos, diferencias


def _publicar(
    publicador: PublicadorEventos, accion, registro, autor, *, anteriores=None, nuevos=None
):
    publicador.publicar(
        EventoDominio(
            nombre="CatalogoModificado",
            accion=accion,
            entidad=registro._meta.db_table,
            entidad_id=registro.pk,
            usuario_id=autor.pk,
            valores_anteriores=anteriores,
            valores_nuevos=nuevos,
        )
    )


def registrar_creacion(registro, autor, nuevos: dict, publicador: PublicadorEventos) -> None:
    """CU-01.4 CA4.2: el valor nuevo, con todos sus datos."""
    _publicar(publicador, Accion.CREAR, registro, autor, nuevos=nuevos)


def registrar_edicion(registro, autor, antes: dict, despues: dict, publicador: PublicadorEventos):
    """CU-01.4 CA4.2: solo los campos que cambiaron, con ambos valores, más el nombre para saber
    de qué registro se trata (CU-09.4). Sin cambios no hay evento."""
    anteriores, nuevos = diferencias(antes, despues)
    if nuevos:
        anteriores = {"nombre": antes["nombre"], **anteriores}
        nuevos = {"nombre": despues["nombre"], **nuevos}
        _publicar(
            publicador, Accion.MODIFICAR, registro, autor, anteriores=anteriores, nuevos=nuevos
        )


def cambiar_estado(registro, autor, activo: bool, publicador: PublicadorEventos) -> None:
    """CU-01.4 CA4.4: baja lógica o reactivación (RN19); nunca se borra la fila."""
    registro.activo = activo
    registro.save(update_fields=["activo"])
    accion = Accion.MODIFICAR if activo else Accion.DESACTIVAR
    _publicar(
        publicador,
        accion,
        registro,
        autor,
        anteriores={"nombre": registro.nombre, "activo": not activo},
        nuevos={"nombre": registro.nombre, "activo": activo},
    )
