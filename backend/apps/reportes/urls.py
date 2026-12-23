"""Rutas de `reportes` bajo /api/v1/ (D08 §6). La de los indicadores va antes que la de los
reportes para que no se lea como un tipo de reporte."""

from django.urls import path

from apps.reportes.views import IndicadoresView, ReporteView

urlpatterns = [
    path("reportes/indicadores/", IndicadoresView.as_view(), name="indicadores"),
    path("reportes/<str:tipo>/", ReporteView.as_view(), name="reporte"),
]
