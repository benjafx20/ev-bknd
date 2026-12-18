from django.contrib import admin

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo

admin.site.register(Cliente)
admin.site.register(CategoriaServicio)
admin.site.register(Vehiculo)
admin.site.register(OrdenTrabajo)
