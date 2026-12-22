"""Poner y retirar responsables · HU04 · CU-04.2 · RF17, RN05. Se llama dentro de la transacción
del caso de uso que cambia el ítem."""

from apps.atencion.models import AsignacionItem
from apps.atencion.repositories import AsignacionRepositorio


def escribir_nombres(usuarios) -> str:
    """HU04 CA2.3: 'Luis Huamán, Fran Soto'."""
    return ", ".join(usuario.nombre_completo for usuario in usuarios)


def dejar_como_responsables(item, usuarios: list, autor, momento) -> None:
    """HU04 CA2.1 y CA2.2: retira a quien ya no está y agrega a quien faltaba."""
    vigentes = list(AsignacionRepositorio.vigentes_del_item(item))
    for asignacion in vigentes:
        if asignacion.usuario_asignado not in usuarios:
            _retirar(asignacion, autor, momento)
    ya_asignados = [asignacion.usuario_asignado for asignacion in vigentes]
    for usuario in usuarios:
        if usuario not in ya_asignados:
            AsignacionItem.objects.create(
                pedido_item=item,
                usuario_asignado=usuario,
                usuario_asigna=autor,
                fecha_asignacion=momento,
            )


def retirar_responsables(item, autor, momento) -> None:
    """HU04 CA2.2: el ítem deja de estar por comprar o en almacén y nadie queda a cargo."""
    for asignacion in AsignacionRepositorio.vigentes_del_item(item):
        _retirar(asignacion, autor, momento)


def _retirar(asignacion, autor, momento) -> None:
    asignacion.fecha_retiro = momento
    asignacion.usuario_retiro = autor
    asignacion.save(update_fields=["fecha_retiro", "usuario_retiro"])
