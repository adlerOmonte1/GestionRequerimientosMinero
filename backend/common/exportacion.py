"""La misma lista, como archivo de Excel: `?formato=xlsx` (CU-10.3, RF53).

La vista declara sus columnas y cómo se escribe cada fila; los filtros son los de la lista, así que
el archivo trae lo mismo que la pantalla, sin paginar (CA3.1). Solo el Administrador.
"""

from common.excel import responder_con_excel
from common.permisos import PuedeExportarAExcel

PARAMETRO_DE_FORMATO = "formato"
FORMATO_EXCEL = "xlsx"


def pide_excel(request) -> bool:
    return request.query_params.get(PARAMETRO_DE_FORMATO) == FORMATO_EXCEL


class ExportaAExcel:
    """Va antes de `ListModelMixin` en el ViewSet."""

    nombre_del_archivo: str
    columnas_de_excel: list

    def escribir_fila_de_excel(self, registro) -> dict:
        raise NotImplementedError

    def list(self, request, *args, **kwargs):
        if not pide_excel(request):
            return super().list(request, *args, **kwargs)
        permiso = PuedeExportarAExcel()
        if not permiso.has_permission(request, self):
            self.permission_denied(request, message=permiso.message)
        filas = []
        for registro in self.filter_queryset(self.get_queryset()):
            filas.append(self.escribir_fila_de_excel(registro))
        titulo = self.nombre_del_archivo.capitalize()
        return responder_con_excel(self.nombre_del_archivo, titulo, self.columnas_de_excel, filas)
