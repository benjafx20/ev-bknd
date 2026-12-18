# Registro del uso de IA

## Herramienta

Claude (Anthropic), usado como asistente de programacion durante el desarrollo de la evaluacion.

## Para que lo use

| Etapa | Uso de la IA |
|---|---|
| Pruebas | Generar la coleccion de Thunder Client y un script que la ejecuta contra la API |
| Documentacion | Redactar el README y este registro |

## Decisiones que se tomaron

1. **Sin autenticacion.** La API queda abierta, sin JWT ni roles, porque el requisito de la evaluacion es el CRUD con validaciones sobre las 4 tablas.
2. **Solo JSON.** Se dejo unicamente `JSONRenderer` y `JSONParser` para cumplir con que todo sea JSON.
3. **Normalizar y despues revisar duplicados.** El RUT, el correo y la patente se normalizan en el serializer. Como el validador de unicidad de DRF corre antes de normalizar, se agrego una revision propia para que `12.345.678-5` y `12345678-5` no se guarden como dos clientes distintos.
4. **Reglas de orden en `validate()`.** La categoria inactiva y el cierre con diagnostico corto se revisan a nivel de objeto, usando el valor nuevo o el que ya tenia la orden. Asi tambien se rechaza un PATCH que solo cambia el estado.
5. **Borrado con doble confirmacion.** Como `OrdenTrabajo` usa `PROTECT`, borrar algo con ordenes no se hace en cadena. La API avisa con 400 y un mensaje claro, pide una segunda confirmacion (`?confirmar=si`) y solo borra con `?confirmar=si&confirmar_final=si`. Primero elimina las ordenes y despues el registro, dentro de una transaccion. Se uso 400 porque es uno de los codigos que pide el enunciado y el mensaje explica el motivo.

## Como se reviso lo que genero la IA

- Se reviso cada regla del enunciado una por una, probando el proyecto con MySQL.
- Las pruebas se hacen con Thunder Client. Se importa la coleccion `RutaSur_Thunder_50.postman_collection.json` (50 peticiones en 5 carpetas, el maximo de su version gratis) y se envian de arriba hacia abajo. Cada peticion dice el codigo que debe responder (200, 201, 204, 400 o 404).
- La coleccion completa (`RutaSur_API.postman_collection.json`, 77 peticiones) y la corta de Thunder se ejecutaron de forma automatica con newman: 77 peticiones con 186 verificaciones y 50 peticiones con 118 verificaciones, sin fallas.
- Se borro la base, se importo `rutasurapi.sql` y se volvio a ejecutar la bateria para comprobar que el respaldo funciona.
- Se probo que la normalizacion detecta duplicados (`12.345.678-5` contra `12345678-5`).
- Se reviso que no queden credenciales reales ni `SECRET_KEY` en el codigo: se leen desde `.env`, y en el repositorio solo va `.env.example`.
