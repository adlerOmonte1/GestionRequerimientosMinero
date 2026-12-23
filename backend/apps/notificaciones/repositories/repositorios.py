"""Consultas de la bandeja, las suscripciones y los destinatarios. No guardan: guardar lo hacen
los servicios."""

from django.contrib.auth import get_user_model

from apps.notificaciones.models import Notificacion, SuscripcionPush


class NotificacionRepositorio:
    @staticmethod
    def del_usuario(usuario_id: int):
        """La bandeja: de la más reciente a la más antigua (CA2.1)."""
        return Notificacion.objects.filter(usuario_destino_id=usuario_id).order_by(
            "-fecha_creacion", "-id"
        )

    @staticmethod
    def no_leidas_del_usuario(usuario_id: int):
        return Notificacion.objects.filter(
            usuario_destino_id=usuario_id, fecha_lectura__isnull=True
        )

    @staticmethod
    def existe_alerta(pedido_id: int, titulo: str) -> bool:
        """El título dice la condición («sigue sin leer» o «sin decisión»), así que basta para no
        repetirla (CU-08.3 CA3.5)."""
        return Notificacion.objects.filter(
            pedido_id=pedido_id, tipo=Notificacion.ALERTA_PLAZO, titulo=titulo
        ).exists()

    @staticmethod
    def con_envio_pendiente_antes_de(momento):
        return Notificacion.objects.filter(
            estado_envio=Notificacion.PENDIENTE, fecha_creacion__lte=momento
        ).order_by("fecha_creacion", "id")

    @staticmethod
    def con_ids(ids: list[int]):
        return Notificacion.objects.filter(pk__in=ids).order_by("id")


class SuscripcionRepositorio:
    @staticmethod
    def activas_del_usuario(usuario_id: int):
        return SuscripcionPush.objects.filter(usuario_id=usuario_id, activo=True).order_by("id")


class DestinatarioRepositorio:
    """Usuarios, leídos con el modelo de usuario de Django: `notificaciones` no importa `cuentas`
    (D08 §4.1). Los desactivados no reciben avisos."""

    @staticmethod
    def ids_de_la_sede(perfil: str) -> list[int]:
        """Todos los activos de una sede: 'OFICINA' o 'UNIDAD_MINERA'."""
        activos = get_user_model().objects.filter(is_active=True, rol__nombre=perfil)
        return list(activos.order_by("id").values_list("pk", flat=True))

    @staticmethod
    def ids_activos(ids: list[int]) -> list[int]:
        activos = get_user_model().objects.filter(is_active=True, pk__in=ids)
        return list(activos.order_by("id").values_list("pk", flat=True))
