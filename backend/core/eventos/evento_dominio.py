"""EventoDominio: lo que un caso de uso avisa que ocurrió (Observer, D08 §3.2)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class EventoDominio:
    """Los campos coinciden con las columnas de evento_auditoria (D07), pero este objeto no sabe
    nada de la base: la app de auditoría lo escucha y decide cómo guardarlo (RF44).

    Nunca lleva contraseñas ni claves, ni siquiera cifradas.
    """

    nombre: str  # «UsuarioCreado», «InicioSesionFallido»…
    accion: str  # CREAR, MODIFICAR, DESACTIVAR, INICIAR_SESION, SESION_FALLIDA…
    entidad: str  # tabla afectada, por ejemplo «usuario»
    entidad_id: int | None
    usuario_id: int | None = None  # quien hizo la operación; None si fue el sistema o no hay sesión
    codigo_entidad: str | None = None  # PED-, DES-, MAN-AAAA-NNNNN, si aplica
    valores_anteriores: dict | None = None
    valores_nuevos: dict | None = None
    motivo: str | None = None
    direccion_ip: str | None = None
