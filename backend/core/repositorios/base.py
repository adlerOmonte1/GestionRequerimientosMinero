"""RepositorioBase: el único lugar donde se consulta y guarda un modelo (Repository, D08 §3.2)."""

from typing import Generic, TypeVar

from django.db.models import Model, QuerySet

T = TypeVar("T", bound=Model)


class RepositorioBase(Generic[T]):  # noqa: UP046 (compatible con el estilo del proyecto)
    """Cada app lo extiende con las consultas propias de su modelo."""

    modelo: type[T]

    def consulta(self) -> QuerySet[T]:
        """Consulta base; las subclases agregan `select_related` y el orden."""
        return self.modelo.objects.all()

    def obtener(self, pk) -> T | None:
        return self.consulta().filter(pk=pk).first()

    def bloquear(self, pk) -> T:
        """Lee el registro bloqueándolo hasta que termine la transacción, para que dos
        operaciones simultáneas no se pisen. Lanza DoesNotExist (404) si no existe."""
        return self.consulta().select_for_update(of=("self",)).get(pk=pk)

    def listar(self) -> QuerySet[T]:
        return self.consulta()

    def guardar(self, entidad: T) -> T:
        entidad.save()
        return entidad
