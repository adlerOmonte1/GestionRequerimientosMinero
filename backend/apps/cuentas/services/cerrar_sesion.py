"""CerrarSesion · HU01 · CU-01.1. El cierre de la sesión HTTP lo hace la vista; aquí va la regla."""

from core.casos_de_uso import CasoDeUso


class CerrarSesion(CasoDeUso):
    """Hoy no hay nada que decidir ni auditar: cerrar la sesión siempre se permite (el D08 no
    lo lista como evento de auditoría). Existe como caso de uso para que cualquier regla futura
    (por ejemplo, avisar de una sesión abierta en otro equipo) tenga dónde vivir."""

    def aplicar(self) -> None:
        return None
