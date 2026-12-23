"""`GET /api/v1/vehiculos/{id}/historial/` · CU-05.4 · RF28: las salidas y llegadas de un
vehículo. Vive aquí porque lee despachos; el vehículo es del catálogo."""

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics

from apps.catalogos.repositories import VehiculoRepositorio
from apps.despachos.filters import ViajeFilter
from apps.despachos.permissions import permisos_del_historial_de_vehiculos
from apps.despachos.repositories import DespachoRepositorio
from apps.despachos.serializers import ViajeDelVehiculoSerializer


class HistorialDeVehiculoView(generics.ListAPIView):
    serializer_class = ViajeDelVehiculoSerializer
    filterset_class = ViajeFilter

    def get_permissions(self):
        return permisos_del_historial_de_vehiculos()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # al generar OpenAPI no hay `pk`
            return DespachoRepositorio.del_vehiculo(0)
        vehiculo = get_object_or_404(VehiculoRepositorio.todos(), pk=self.kwargs["pk"])
        return DespachoRepositorio.del_vehiculo(vehiculo.pk)

    @extend_schema(tags=["Vehículos"], summary="Salidas y llegadas de un vehículo (CU-05.4)")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
