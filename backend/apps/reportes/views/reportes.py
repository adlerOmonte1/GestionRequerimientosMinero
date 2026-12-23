"""Controlador REST de los reportes y los indicadores (CU-10.1 a CU-10.3). Solo consulta."""

from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.reportes.permissions import PERMISOS_DE_REPORTES
from apps.reportes.serializers import (
    IndicadoresSerializer,
    PeriodoSerializer,
    ReporteSerializer,
)
from apps.reportes.services.exportacion_de_indicadores import (
    COLUMNAS_DE_INDICADORES,
    escribir_filas_de_indicadores,
)
from apps.reportes.services.indicadores import calcular_indicadores
from apps.reportes.services.reportes import REPORTES, generar_reporte
from common.excel import responder_con_excel
from common.exportacion import pide_excel

PARAMETRO_FORMATO = OpenApiParameter(
    "formato", str, description="`xlsx` para descargar el mismo resultado en Excel (CU-10.3)."
)


def _leer_periodo(request) -> tuple:
    entrada = PeriodoSerializer(data=request.query_params)
    entrada.is_valid(raise_exception=True)
    return entrada.validated_data["desde"], entrada.validated_data["hasta"]


def _nombrar_archivo(nombre: str, desde, hasta) -> str:
    """El periodo va en el nombre: 'pedidos-por-estado_2026-12-01_2026-12-31'."""
    partes = [nombre]
    for fecha in (desde, hasta):
        if fecha is not None:
            partes.append(fecha.isoformat())
    return "_".join(partes)


class IndicadoresView(APIView):
    def get_permissions(self):
        return [permiso() for permiso in PERMISOS_DE_REPORTES]

    @extend_schema(
        tags=["Reportes"],
        summary="Calcular los indicadores I1 a I7 (CU-10.2)",
        parameters=[PeriodoSerializer, PARAMETRO_FORMATO],
        responses=IndicadoresSerializer,
    )
    def get(self, request):
        desde, hasta = _leer_periodo(request)
        resultado = calcular_indicadores(desde, hasta)
        if pide_excel(request):
            return responder_con_excel(
                _nombrar_archivo("indicadores", desde, hasta),
                "Indicadores",
                COLUMNAS_DE_INDICADORES,
                escribir_filas_de_indicadores(resultado["indicadores"]),
            )
        return Response(IndicadoresSerializer(resultado).data)


class ReporteView(APIView):
    def get_permissions(self):
        return [permiso() for permiso in PERMISOS_DE_REPORTES]

    @extend_schema(
        tags=["Reportes"],
        summary="Emitir un reporte de gestión (CU-10.1)",
        description=f"`tipo`: {', '.join(REPORTES)}.",
        parameters=[PeriodoSerializer, PARAMETRO_FORMATO],
        responses=ReporteSerializer,
    )
    def get(self, request, tipo):
        if tipo not in REPORTES:
            raise Http404("Ese reporte no existe.")
        desde, hasta = _leer_periodo(request)
        reporte = generar_reporte(tipo, desde, hasta)
        if pide_excel(request):
            filas = list(reporte.filas)
            if reporte.totales is not None:
                filas.append(reporte.totales)
            nombre = _nombrar_archivo(tipo, desde, hasta)
            return responder_con_excel(nombre, reporte.titulo, reporte.columnas, filas)
        return Response(ReporteSerializer(reporte).data)
