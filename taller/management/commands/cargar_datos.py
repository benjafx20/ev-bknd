from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo

CLAVE = 'Clave1234!'


class Command(BaseCommand):
    help = 'Carga el usuario admin y los datos de ejemplo'

    def handle(self, *args, **opciones):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@rutasur.cl', CLAVE)

        clientes = [
            ('12345678-5', 'Transportes Austral Ltda', 'contacto@austral.cl', '+56911111111'),
            ('9876543-K', 'Maria Gonzalez Rojas', 'maria.gonzalez@correo.cl', '+56922222222'),
            ('15678901-2', 'Logistica Del Sur SpA', 'ventas@logisur.cl', '+56933333333'),
        ]
        c = []
        for rut, nombre, correo, telefono in clientes:
            obj, _ = Cliente.objects.get_or_create(
                rut=rut, defaults={'nombre': nombre, 'correo': correo, 'telefono': telefono}
            )
            c.append(obj)

        categorias = [
            ('Mantencion Preventiva', 'Cambio de aceite, filtros y revision general.', True),
            ('Frenos', 'Revision y cambio de pastillas, discos y liquido de frenos.', True),
            ('Diagnostico Electronico', 'Escaner y revision de sensores. Servicio suspendido por ahora.', False),
        ]
        k = []
        for nombre, descripcion, activa in categorias:
            obj, _ = CategoriaServicio.objects.get_or_create(
                nombre=nombre, defaults={'descripcion': descripcion, 'activa': activa}
            )
            k.append(obj)

        vehiculos = [
            ('ABCD12', 'Toyota', 'Hilux', 2021, c[0]),
            ('EFGH34', 'Hyundai', 'Porter', 2019, c[0]),
            ('JKLM56', 'Mazda', 'CX-5', 2022, c[1]),
            ('NPQR78', 'Mercedes-Benz', 'Sprinter', 2020, c[2]),
        ]
        v = []
        for patente, marca, modelo, anio, dueno in vehiculos:
            obj, _ = Vehiculo.objects.get_or_create(
                patente=patente,
                defaults={'marca': marca, 'modelo': modelo, 'anio': anio, 'propietario': dueno},
            )
            v.append(obj)

        ordenes = [
            ('OT-0001', v[0], k[0], 'Mantencion de 40.000 km realizada sin observaciones.', 85000, 'FINALIZADA'),
            ('OT-0002', v[1], k[1], 'Pastillas delanteras gastadas, se cambian y se rectifican discos.', 120000, 'EN_REPARACION'),
            ('OT-0003', v[2], k[0], '', 65000, 'INGRESADA'),
            ('OT-0004', v[3], k[1], 'Ruido al frenar, pendiente de revision de discos.', 150000, 'EN_REPARACION'),
            ('OT-0005', v[0], k[1], 'Cambio de liquido de frenos y purga completa del sistema.', 45000, 'FINALIZADA'),
            ('OT-0006', v[3], k[0], '', 70000, 'INGRESADA'),
        ]
        for folio, vehiculo, categoria, diagnostico, costo, estado in ordenes:
            OrdenTrabajo.objects.get_or_create(
                folio=folio,
                defaults={'vehiculo': vehiculo, 'categoria': categoria, 'diagnostico': diagnostico,
                          'costo_total': costo, 'estado': estado},
            )

        self.stdout.write('Datos cargados.')
