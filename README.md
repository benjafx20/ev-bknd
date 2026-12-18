# RutaSur Fleet & Service API

API RESTful hecha con Django y Django REST Framework para administrar clientes, vehiculos, categorias de servicio y ordenes de trabajo de un taller. Toda la comunicacion es en JSON, con validaciones y reglas de negocio en el backend.

Evaluacion Sumativa 4 - Programacion Back end.

## Que incluye

| Archivo o carpeta | Contenido |
|---|---|
| `rutaSurAPI/` | Configuracion del proyecto (settings, urls) |
| `taller/` | App con modelos, serializers, vistas, urls y datos de ejemplo |
| `taller/migrations/` | Migraciones listas |
| `rutasurapi.sql` | Respaldo de MySQL: estructura y datos de prueba |
| `RutaSur_Thunder_50.postman_collection.json` | Coleccion corta (50 peticiones) para Thunder Client, que en su version gratis acepta hasta 50 por coleccion |
| `thunder-environment_RutaSur.json` | Entorno `RutaSur` de Thunder Client con la variable `base_url` |
| `RutaSur_API.postman_collection.json` | Coleccion completa (77 peticiones) para Postman |
| `requirements.txt` | Paquetes necesarios |
| `.env.example` | Ejemplo de variables de entorno (sin credenciales reales) |
| `CREDENCIALES.txt` | Usuario de MySQL y del panel de Django |
| `DESARROLLO_IA.md` | Registro del uso de IA |

## Instalacion paso a paso

1. Instalar Python 3.12 o superior y MySQL con MySQL Workbench.
2. Abrir una terminal en la carpeta del proyecto (donde esta `manage.py`) y crear el entorno virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
   En Mac o Linux: `source venv/bin/activate`
3. Instalar los paquetes:
   ```
   pip install -r requirements.txt
   ```
4. Crear el archivo `.env`: copiar `.env.example` con el nombre `.env` y poner el usuario y la clave de MySQL (los de CREDENCIALES.txt). El archivo `.env` no se sube al repositorio.
5. Crear la base de datos. Hay dos opciones:
   - **Opcion A (con el respaldo):** en MySQL Workbench abrir `rutasurapi.sql` y ejecutarlo completo. Crea la base `rutasurapi`, las tablas y los datos. No hace falta migrar.
   - **Opcion B (con Django):** crear la base vacia (`CREATE DATABASE rutasurapi;`) y luego:
     ```
     python manage.py migrate
     python manage.py cargar_datos
     ```
6. Iniciar el servidor:
   ```
   python manage.py runserver
   ```
   La API queda en http://127.0.0.1:8000/api/

## Endpoints

Todos aceptan y responden solo JSON (`Content-Type: application/json`). No piden usuario ni token.

| Recurso | Metodos |
|---|---|
| `/api/clientes/` y `/api/clientes/{id}/` | GET, POST, PUT, PATCH, DELETE |
| `/api/categorias/` y `/api/categorias/{id}/` | GET, POST, PUT, PATCH, DELETE. Filtro: `?activa=true` o `?activa=false` |
| `/api/vehiculos/` y `/api/vehiculos/{id}/` | GET, POST, PUT, PATCH, DELETE. Filtro: `?propietario=<id>` |
| `/api/ordenes/` y `/api/ordenes/{id}/` | GET, POST, PUT, PATCH, DELETE. Filtro: `?estado=FINALIZADA` |

### Ejemplos de payload

Cliente (`POST /api/clientes/`):
```json
{"rut": "11222333-4", "nombre": "Servicios Patagonia SpA", "correo": "contacto@patagonia.cl", "telefono": "+56944444444"}
```

Categoria (`POST /api/categorias/`):
```json
{"nombre": "Neumaticos", "descripcion": "Cambio y balanceo de neumaticos.", "activa": true}
```

Vehiculo (`POST /api/vehiculos/`):
```json
{"patente": "xyz123", "marca": "Ford", "modelo": "Ranger", "anio": 2023, "propietario": 1}
```
Respuesta 201 (incluye datos del propietario):
```json
{"id": 5, "patente": "XYZ123", "marca": "Ford", "modelo": "Ranger", "anio": 2023, "propietario": 1,
 "propietario_nombre": "Transportes Austral Ltda", "propietario_rut": "12345678-5"}
```

Orden de trabajo (`POST /api/ordenes/`):
```json
{"folio": "OT-1001", "vehiculo": 1, "categoria": 1, "diagnostico": "", "costo_total": "55000.00", "estado": "INGRESADA"}
```
Respuesta 201 (incluye patente y nombre de la categoria):
```json
{"id": 7, "folio": "OT-1001", "vehiculo": 1, "vehiculo_patente": "ABCD12", "categoria": 1,
 "categoria_nombre": "Mantencion Preventiva", "diagnostico": "", "costo_total": "55000.00",
 "estado": "INGRESADA", "fecha_creacion": "2026-12-14T19:30:00-03:00"}
```

## Validaciones

| Recurso | Regla |
|---|---|
| Cliente | RUT sin espacios y con guion verificador (`12345678-9`). Se normaliza (sin puntos y con K en mayuscula). RUT y correo unicos; el correo se guarda en minusculas |
| Vehiculo | `anio` entre 1960 y 2027. La patente se pasa a mayusculas y debe tener al menos 6 caracteres, solo letras y numeros |
| Orden | `costo_total` mayor a 0. No se puede crear ni actualizar una orden con una categoria inactiva. No se puede registrar ni actualizar una orden FINALIZADA si el diagnostico tiene menos de 15 caracteres |

Los errores de validacion responden 400 con un JSON que indica el campo y el mensaje, por ejemplo:
```json
{"categoria": ["La categoria \"Pintura\" esta inactiva y no admite ordenes."]}
```

## Eliminar con doble confirmacion

Si un vehiculo, una categoria o un cliente no tiene ordenes, `DELETE` lo elimina directo (204). Si tiene ordenes de trabajo asociadas, la API no borra nada de inmediato y pide dos confirmaciones:

| Paso | Peticion | Respuesta |
|---|---|---|
| 1 | `DELETE /api/vehiculos/1/` | 400. Avisa que tiene N ordenes y que se repita con `?confirmar=si` |
| 2 | `DELETE /api/vehiculos/1/?confirmar=si` | 400. Ultima confirmacion: dice que se eliminara el registro junto con sus N ordenes y que no se puede deshacer |
| 3 | `DELETE /api/vehiculos/1/?confirmar=si&confirmar_final=si` | 204. Elimina el registro y sus ordenes (en un cliente, tambien sus vehiculos) |

Ejemplo de respuesta del paso 1:
```json
{"detail": "No se puede eliminar directamente: tiene 2 orden(es) de trabajo asociadas. Si quieres eliminarlo junto con sus ordenes, repite la peticion con ?confirmar=si", "ordenes_afectadas": 2}
```
Funciona igual en `/api/categorias/{id}/` y `/api/clientes/{id}/`.

## Codigos de respuesta

| Codigo | Cuando |
|---|---|
| 200 | Consulta o actualizacion correcta |
| 201 | Registro creado |
| 204 | Registro eliminado |
| 400 | Datos invalidos (validaciones) o aviso de confirmacion al eliminar un registro que tiene ordenes asociadas |
| 404 | El registro no existe |
| 415 | Se envio algo que no es JSON |

## Pruebas con Thunder Client

Thunder Client es la extension de VS Code para probar APIs (icono del rayo en la barra izquierda). Su version gratis acepta hasta 50 peticiones por coleccion, por eso se incluye `RutaSur_Thunder_50.postman_collection.json` (Thunder Client lee el formato Postman).

1. Dejar la base recien cargada (paso 5 de la instalacion) y el servidor corriendo con `python manage.py runserver`.
2. Importar el entorno: pestana **Env**, menu de arriba, **Import** y seleccionar `thunder-environment_RutaSur.json`. Hacer click en el entorno **RutaSur** para activarlo. Si queda sin variables, agregar a mano `base_url` con el valor `http://127.0.0.1:8000`.
3. Importar la coleccion: pestana **Collections**, menu de arriba, **Import** y seleccionar `RutaSur_Thunder_50.postman_collection.json`.
4. Abrir cada peticion de arriba hacia abajo y presionar **Send**. El nombre de cada una dice el codigo que debe responder (200, 201, 204, 400 o 404).
5. Ver el resultado: arriba de la respuesta aparece el codigo (Status). Debe coincidir con el que dice el nombre de la peticion.

La coleccion usa ids fijos (por ejemplo, el cliente que se crea queda con el id 4), asi que hay que ejecutarla en orden y con la base recien importada. Si se ejecuta dos veces seguidas, algunas peticiones fallan porque los datos ya existen o fueron borrados: volver a importar `rutasurapi.sql`.

La coleccion tiene 5 carpetas:

| Carpeta | Que prueba |
|---|---|
| 1. Clientes | Crear, listar, ver, PUT, PATCH, RUT con espacios, RUT repetido y un 404 |
| 2. Categorias | CRUD, nombre repetido y un 404 |
| 3. Vehiculos | CRUD, patente en minusculas, anio menor a 1960, patente corta y un 404 |
| 4. Ordenes | CRUD, costo 0, categoria inactiva, cierre con diagnostico corto y un 404 |
| 5. Eliminar con doble confirmacion | El aviso, la ultima confirmacion y el borrado final |

La coleccion completa (77 peticiones, con todos los casos y que guarda los ids sola) es `RutaSur_API.postman_collection.json`. Se ejecuta en Postman con **Run collection**.

## Notas de diseno

- `OrdenTrabajo` usa `PROTECT` hacia `Vehiculo` y `CategoriaServicio`, asi que Django nunca borra ordenes por accidente. Para eliminar algo que tiene ordenes hay que pasar las dos confirmaciones; recien ahi la vista borra primero las ordenes y despues el registro, dentro de una transaccion.
- Para dejar una categoria fuera de uso sin borrarla se usa el campo `activa`: una categoria inactiva no admite ordenes nuevas.
- La API solo usa el renderer y el parser de JSON, por eso no existe la interfaz navegable de DRF y un texto plano responde 415.
