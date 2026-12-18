from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.response import Response

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from taller.serializers import (
    ClienteSerializer,
    CategoriaServicioSerializer,
    VehiculoSerializer,
    OrdenTrabajoSerializer,
)


class BorradoConfirmadoMixin:
    # Si lo que se elimina tiene ordenes, pide dos confirmaciones antes de borrar todo
    def ordenes_de(self, objeto):
        return OrdenTrabajo.objects.none()

    def detalle_extra(self, objeto):
        return ''

    def respuesta_aviso(self, texto, cantidad):
        return Response(
            {'detail': texto, 'ordenes_afectadas': cantidad},
            status=status.HTTP_400_BAD_REQUEST,
        )

    def destroy(self, request, *args, **kwargs):
        objeto = self.get_object()
        ordenes = self.ordenes_de(objeto)
        cantidad = ordenes.count()
        if cantidad == 0:
            return super().destroy(request, *args, **kwargs)

        confirmar = request.query_params.get('confirmar') == 'si'
        confirmar_final = request.query_params.get('confirmar_final') == 'si'

        if not confirmar:
            return self.respuesta_aviso(
                f'No se puede eliminar directamente: tiene {cantidad} orden(es) de trabajo asociadas. '
                'Si quieres eliminarlo junto con sus ordenes, repite la peticion con ?confirmar=si',
                cantidad,
            )
        if not confirmar_final:
            return self.respuesta_aviso(
                f'Ultima confirmacion: se eliminara "{objeto}" junto con {cantidad} orden(es) de trabajo'
                f'{self.detalle_extra(objeto)}. Esta accion no se puede deshacer. '
                'Para continuar repite la peticion con ?confirmar=si&confirmar_final=si',
                cantidad,
            )

        with transaction.atomic():
            ordenes.delete()
            objeto.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ClienteViewSet(BorradoConfirmadoMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.all().order_by('id')
    serializer_class = ClienteSerializer

    def ordenes_de(self, cliente):
        return OrdenTrabajo.objects.filter(vehiculo__propietario=cliente)

    def detalle_extra(self, cliente):
        return f' y {cliente.vehiculos.count()} vehiculo(s)'


class CategoriaServicioViewSet(BorradoConfirmadoMixin, viewsets.ModelViewSet):
    serializer_class = CategoriaServicioSerializer

    def get_queryset(self):
        categorias = CategoriaServicio.objects.all().order_by('id')
        activa = self.request.query_params.get('activa')
        if activa is not None:
            categorias = categorias.filter(activa=activa.lower() in ('true', '1', 'si'))
        return categorias

    def ordenes_de(self, categoria):
        return categoria.ordenes.all()


class VehiculoViewSet(BorradoConfirmadoMixin, viewsets.ModelViewSet):
    serializer_class = VehiculoSerializer

    def get_queryset(self):
        vehiculos = Vehiculo.objects.select_related('propietario').order_by('id')
        propietario = self.request.query_params.get('propietario')
        if propietario:
            vehiculos = vehiculos.filter(propietario_id=propietario)
        return vehiculos

    def ordenes_de(self, vehiculo):
        return vehiculo.ordenes.all()


class OrdenTrabajoViewSet(BorradoConfirmadoMixin, viewsets.ModelViewSet):
    serializer_class = OrdenTrabajoSerializer

    def get_queryset(self):
        ordenes = OrdenTrabajo.objects.select_related('vehiculo', 'categoria').order_by('id')
        estado = self.request.query_params.get('estado')
        if estado:
            ordenes = ordenes.filter(estado=estado.upper())
        return ordenes
