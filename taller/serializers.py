import re

from rest_framework import serializers

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


def revisar_unico(modelo, campo, valor, instancia, mensaje):
    otros = modelo.objects.filter(**{campo: valor})
    if instancia is not None:
        otros = otros.exclude(pk=instancia.pk)
    if otros.exists():
        raise serializers.ValidationError(mensaje)


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'

    def validate_rut(self, value):
        if ' ' in value:
            raise serializers.ValidationError('El RUT no debe llevar espacios.')
        rut = value.replace('.', '').upper()
        if not re.fullmatch(r'\d{7,8}-[\dK]', rut):
            raise serializers.ValidationError('El RUT debe tener el formato 12345678-9, con guion verificador.')
        revisar_unico(Cliente, 'rut', rut, self.instance, 'Ya existe un cliente con ese RUT.')
        return rut

    def validate_correo(self, value):
        correo = value.lower()
        revisar_unico(Cliente, 'correo', correo, self.instance, 'Ya existe un cliente con ese correo.')
        return correo


class CategoriaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaServicio
        fields = '__all__'


class VehiculoSerializer(serializers.ModelSerializer):
    propietario_nombre = serializers.CharField(source='propietario.nombre', read_only=True)
    propietario_rut = serializers.CharField(source='propietario.rut', read_only=True)

    class Meta:
        model = Vehiculo
        fields = ['id', 'patente', 'marca', 'modelo', 'anio', 'propietario',
                  'propietario_nombre', 'propietario_rut']

    def validate_anio(self, value):
        if value < 1960 or value > 2027:
            raise serializers.ValidationError('El anio debe estar entre 1960 y 2027.')
        return value

    def validate_patente(self, value):
        patente = value.strip().upper()
        if len(patente) < 6 or not patente.isalnum():
            raise serializers.ValidationError('La patente debe tener al menos 6 caracteres, solo letras y numeros.')
        revisar_unico(Vehiculo, 'patente', patente, self.instance, 'Ya existe un vehiculo con esa patente.')
        return patente


class OrdenTrabajoSerializer(serializers.ModelSerializer):
    vehiculo_patente = serializers.CharField(source='vehiculo.patente', read_only=True)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = OrdenTrabajo
        fields = ['id', 'folio', 'vehiculo', 'vehiculo_patente', 'categoria', 'categoria_nombre',
                  'diagnostico', 'costo_total', 'estado', 'fecha_creacion']
        read_only_fields = ['fecha_creacion']

    def validate_costo_total(self, value):
        if value <= 0:
            raise serializers.ValidationError('El costo total debe ser mayor a 0.')
        return value

    def validate(self, datos):
        actual = self.instance

        categoria = datos.get('categoria') or (actual.categoria if actual else None)
        if categoria is not None and not categoria.activa:
            raise serializers.ValidationError(
                {'categoria': f'La categoria "{categoria.nombre}" esta inactiva y no admite ordenes.'}
            )

        estado = datos.get('estado') or (actual.estado if actual else 'INGRESADA')
        diagnostico = datos.get('diagnostico')
        if diagnostico is None:
            diagnostico = actual.diagnostico if actual else ''
        if estado == 'FINALIZADA' and len(diagnostico.strip()) < 15:
            raise serializers.ValidationError(
                {'diagnostico': 'Para finalizar una orden el diagnostico debe tener al menos 15 caracteres.'}
            )
        return datos
