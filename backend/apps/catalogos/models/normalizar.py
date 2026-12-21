from django.db import models


class Normalizar(models.Func):
    """La función `pedidos.normalizar(texto)` del D07: minúsculas, sin tildes y con un solo
    espacio entre palabras. La crea la migración 0001 de esta app.

    Con ella los índices únicos tratan «CAJA», «Cája» y «  caja » como el mismo nombre
    (CU-01.4 CA4.3, CU-01.5 CA5.2). Ejemplo: Normalizar("nombre") en una consulta o un índice.
    """

    function = "pedidos.normalizar"
    output_field = models.TextField()
