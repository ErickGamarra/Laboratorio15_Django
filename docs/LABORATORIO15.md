# Laboratorio 15 — Seguridad en una aplicación de comercio electrónico

- **Curso:** Desarrollo de Aplicaciones Empresariales — Tecsup, 2026-II
- **Estudiante:** Erick Arturo Gamarra Mundaca
- **Proyecto base:** UrbanTrend (Laboratorio 14) con Django REST Framework y React

## Parte 1 — Café Andino (app `cafe`)

### Ejercicio 1 — Amenazas y controles

| Ataque | Qué ocurre | Pilar CID | Defensa en Django / DRF (Café Andino) |
|---|---|---|---|
| Inyección SQL | El atacante escribe SQL dentro de un campo (`' OR 1=1 --`) y la consulta devuelve o borra datos que no debía. | Confidencialidad e integridad | El ORM (`Producto.objects.filter(...)`) envía parámetros separados de la consulta; no se arman consultas con `f-strings` ni `raw()` sin parámetros. |
| XSS | Se guarda un `<script>` en un campo (por ejemplo, el nombre de un cliente) y se ejecuta en el navegador de otro usuario para robar su token. | Confidencialidad | React escapa el texto en `{valor}` y las plantillas de Django lo escapan por defecto; no se usa `dangerouslySetInnerHTML`. |
| CSRF | Una página externa hace que el navegador de un usuario con sesión abierta envíe una petición (por ejemplo, crear un pedido) sin que lo sepa. | Integridad | `CsrfViewMiddleware` para vistas con sesión; la API usa `TokenAuthentication`, que el navegador no envía solo, y `CORS_ALLOWED_ORIGINS` limita los orígenes. |
| Phishing | Un correo falso imita a Café Andino y pide al cliente su usuario y contraseña en una web clonada. | Confidencialidad | Contraseñas con hash (PBKDF2), HTTPS con HSTS, tokens revocables desde la tabla `authtoken_token` y validadores de contraseña. |
| Control de acceso roto (IDOR) | Un cliente cambia el id en la URL (`/api/cafe/pedidos/3/`) y ve el pedido de otra persona. | Confidencialidad | `IsAuthenticated` y `get_queryset` filtrado por `cliente__usuario=request.user`; el pedido ajeno responde 404. |

**Amenaza, vulnerabilidad, riesgo y control (ejemplo de Café Andino):**

- **Amenaza:** algo o alguien que puede causar daño; por ejemplo, un cliente curioso que quiere ver pedidos ajenos.
- **Vulnerabilidad:** la debilidad que permite el daño; la vista de pedidos devuelve cualquier pedido por su id sin revisar a quién pertenece.
- **Riesgo:** la probabilidad de que la amenaza aproveche la vulnerabilidad y el impacto que tendría; se filtran nombres, direcciones y montos de otros clientes.
- **Control:** la medida que reduce el riesgo; `get_queryset` filtra por el usuario autenticado y el pedido ajeno responde 404.

### Ejercicio 2 — Contraseñas con hash

Comandos ejecutados en `python manage.py shell`:

```python
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
u = User.objects.create_user(username='demo_hash', email='demo@cafeandino.pe', password='Andino#Cafe2026')
u.password                                  # 'pbkdf2_sha256$1000000$<sal>$<hash>'
u.check_password('Andino#Cafe2026')         # True
h = make_password('Latte#Seguro26')
check_password('Latte#Seguro26', h)         # True
check_password('latte123', h)               # False
make_password('Latte#Seguro26') == h        # False: cada hash usa una sal distinta
```

- **Cifrar** es reversible: con la clave se recupera el texto original (se usa para datos que se deben volver a leer, como el tráfico HTTPS).
- **Aplicar un hash** es de una sola vía: no se puede volver a la contraseña; para verificarla se calcula otra vez el hash con la misma sal y se comparan.
- Django guarda `algoritmo$iteraciones$sal$hash` (PBKDF2-SHA256 con 1 000 000 de iteraciones). Si la base de datos se filtra, el atacante no obtiene las claves en texto plano y la sal impide usar tablas precalculadas.

### Ejercicio 3 — Clientes y pedidos con usuario

- Se creó la app `cafe` con `Producto`, `Cliente` (`usuario` con `OneToOneField` a `User`) y `Pedido` (`cliente` con `ForeignKey` y `on_delete=models.PROTECT`, `fecha`, `estado` y `total`).
- `python manage.py makemigrations cafe` y `python manage.py migrate cafe`.
- En el shell se crearon los usuarios `ana` y `luis`, cada uno con su cliente y dos pedidos (ids 1-2 de Ana y 3-4 de Luis).
- `authenticate` con la clave correcta devuelve el `User`; con una clave incorrecta devuelve `None`.

### Ejercicio 4 — Login con token en la API

- `rest_framework.authtoken` en `INSTALLED_APPS` y `python manage.py migrate authtoken`.
- `config/urls.py`: `path('api/login/', obtain_auth_token)`; `REST_FRAMEWORK` con `TokenAuthentication` e `IsAuthenticated` por defecto.

| Solicitud | Código |
|---|---|
| `POST /api/login/` con `ana` / clave correcta | 200 y `{"token": "..."}` |
| `POST /api/login/` con clave incorrecta | 400 `non_field_errors` |
| `GET /api/cafe/productos/` sin cabecera | 401 y `WWW-Authenticate: Token` |
| `GET /api/cafe/productos/` con `Authorization: Token <token>` | 200 |

Los tokens se guardan en la tabla `authtoken_token` (`key`, `created`, `user_id`), uno por usuario.

### Ejercicio 5 — Permisos y datos propios

- `ProductoViewSet.get_permissions`: `list` y `retrieve` con `AllowAny`; `create`, `update`, `partial_update` y `destroy` con `IsAdminUser`.
- `PedidoViewSet` con `IsAuthenticated` y `get_queryset` filtrado por `cliente__usuario=request.user` (el administrador `is_staff` ve todos).
- Pruebas: `bash pruebas/ej05_permisos_cafe.sh`.

| Acción | Sin sesión | Cliente (ana) | Administrador |
|---|---|---|---|
| Listar productos | 200 | 200 | 200 |
| Ver detalle de producto | 200 | 200 | 200 |
| Crear producto | 401 | 403 | 201 |
| Editar producto | 401 | 403 | 200 |
| Eliminar producto | 401 | 403 | 204 |
| Listar pedidos | 401 | 200 (solo 1 y 2) | 200 (1 a 4) |
| Ver pedido propio (1) | 401 | 200 | 200 |
| Ver pedido de otro cliente (3) | 401 | 404 | 200 |

El pedido 3 responde 404 porque `get_queryset` ya no lo contiene para Ana: DRF busca el id dentro del queryset filtrado y no lo encuentra. Responder 404 en lugar de 403 tampoco confirma que el pedido existe, así que un atacante no puede recorrer ids para saber cuántos pedidos hay.

### Ejercicio 6 — Validación en el servidor

- `Pedido` recibe `producto` y `cantidad` (migración `0002`).
- `PedidoCrearSerializer`: `validate_cantidad` (1 a 20), `validate_producto` (activo y con stock), `validate` (cantidad ≤ stock y usuario con cliente). `estado` y `total` son de solo lectura; `create` calcula `total = producto.precio * cantidad` con el precio de la base de datos y descuenta el stock con `F()` dentro de `transaction.atomic()`.

| Envío | Respuesta |
|---|---|
| `{"producto":2,"cantidad":0}` | 400 `La cantidad debe estar entre 1 y 20.` |
| `{"producto":99,"cantidad":1}` | 400 `Clave primaria "99" inválida - objeto no existe.` |
| `{"producto":5,"cantidad":1}` (inactivo) | 400 `El producto no está activo.` |
| `{"producto":4,"cantidad":1}` (stock 0) | 400 `El producto no tiene stock.` |
| `{"producto":3,"cantidad":15}` | 400 `Solo hay 10 unidades en stock.` |
| `{"producto":2,"cantidad":2,"total":"0.10","estado":"PAGADO"}` | 201 con `total` 19.80 y `estado` PENDIENTE |

Validar solo en React no basta: cualquiera puede saltarse la interfaz y enviar la petición con curl, Postman o la consola del navegador. React sirve para dar una respuesta rápida al usuario; la regla que protege el dinero y el stock tiene que estar en el servidor.

### Ejercicio 7 — Login y token en React

- `frontend/src/pages/Login.jsx`: formulario controlado de usuario y contraseña que hace `api.post('/login/')` y guarda el token.
- `frontend/src/api.js`: interceptor de solicitud que agrega `Authorization: Token <token>`; interceptor de respuesta que, ante un 401, borra el token y emite el evento `sesion-expirada`, con el que `App.jsx` vuelve a mostrar el login.
- `frontend/src/pages/MisPedidos.jsx`: `GET /api/cafe/pedidos/` con los pedidos del usuario y botón **Cerrar sesión**.
- Prueba del 401: se borró el token de `ana` en el shell y al recargar la API respondió 401 y React volvió al login con el aviso de sesión expirada.

**Dónde se guarda el token:** en `localStorage` (clave `token`), para que la sesión sobreviva a una recarga de la página. El riesgo es que cualquier JavaScript que corra en el mismo origen puede leerlo: si la aplicación tuviera una falla XSS, el atacante podría robar el token y usar la API como el usuario hasta que se revoque. Se mitiga con React (escapa el texto), sin `dangerouslySetInnerHTML`, revocando el token al cerrar sesión o usando en producción una cookie `HttpOnly` y `Secure`, que JavaScript no puede leer.

### Ejercicio 8 — Configuración segura y verificación

- `settings.py` lee `DJANGO_DEBUG`, `DJANGO_SECRET_KEY` y `DJANGO_ALLOWED_HOSTS` con `os.environ` (y de `src/.env`, que está en `.gitignore`; se versiona solo `src/.env.example`). Sin `DJANGO_SECRET_KEY` y con `DEBUG=False`, Django no arranca (`ImproperlyConfigured`).
- Con `DEBUG=False` se activan `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` y `SECURE_HSTS_SECONDS = 3600`.
- En PowerShell: `$env:DJANGO_DEBUG="False"`; en la terminal de Linux: `export DJANGO_DEBUG=False`.

| `check --deploy` | Advertencias |
|---|---|
| Antes (clave fija, `DEBUG=True`) | 6: W004, W008, W009, W012, W016, W018 |
| Después (`DJANGO_DEBUG=False`) | 2: W005 y W021 |

- **W005 (`SECURE_HSTS_INCLUDE_SUBDOMAINS`)** y **W021 (`SECURE_HSTS_PRELOAD`)** no se activaron: obligan a que el dominio y todos sus subdominios usen HTTPS por mucho tiempo y la lista de precarga es difícil de revertir. En el laboratorio no hay dominio propio ni certificado, así que se dejan documentadas para producción.
- La clave secreta y `.env` no están en el repositorio (`git check-ignore` y `git ls-files`). La clave `django-insecure-...` heredada del Laboratorio 14 ya no se usa: se generó una nueva con `get_random_secret_key()` que vive solo en `src/.env`.

## Parte 2 — Panel administrativo de UrbanTrend (app `panel`)

### Ejercicio 9 — Riesgos y controles del proyecto

| Dato u operación | Amenaza | Pilar CID | Control que se aplica | Dónde |
|---|---|---|---|---|
| Contraseñas de los empleados del panel | Robo de la base de datos o del tráfico | Confidencialidad | `create_user` (hash PBKDF2), login con token y HTTPS en producción | Modelo `User`, `settings.py` |
| Precio y stock de los productos | Un operador o un tercero cambia precios o stock desde la API | Integridad | Escritura de productos solo para el administrador; `validate_precio` y `validate_stock` | `ProductoViewSet`, serializer |
| Borrado de productos y pedidos | Eliminación accidental o malintencionada de registros | Disponibilidad e integridad | `DELETE` solo para el administrador y `on_delete=PROTECT` en las relaciones | ViewSets, modelos |
| Pedidos registrados en el panel (datos del cliente y montos) | Un operador consulta o edita pedidos que registró otro (IDOR) | Confidencialidad | `get_queryset` filtrado por `registrado_por=request.user` (el administrador ve todos) | `PedidoPanelViewSet` |
| Total del pedido y usuario que lo registra | Se envía un total alterado o se suplanta a otro empleado | Integridad | `total` y `registrado_por` de solo lectura; el servidor los calcula con el precio de la BD y `request.user` | Serializer |
| Textos libres (nombre de producto, nombre de cliente) | XSS con `<script>` guardado en la BD | Confidencialidad | React muestra el texto escapado; sin `dangerouslySetInnerHTML` | React |
| Configuración (`SECRET_KEY`, `DEBUG`) | Filtración de la clave en GitHub o páginas de error con detalles | Confidencialidad | Variables de entorno, `.env` en `.gitignore`, `check --deploy` | `settings.py` |

**Perfiles del panel (modelo `Empleado` con `rol`):**

| Perfil | Productos y categorías | Pedidos del panel | Pantalla |
|---|---|---|---|
| Administrador | Listar, crear, editar y eliminar | Ve todos, registra, cambia estado y elimina | Panel completo con botones Eliminar y formulario de producto |
| Operador | Solo listar | Ve y edita solo los pedidos que registró; registra pedidos; no elimina | Panel sin formulario de producto ni botones Eliminar |
| Sin sesión | Sin acceso (401) | Sin acceso (401) | Login |

### Ejercicio 10 — Usuarios y login del proyecto

- App `panel` con el modelo `Empleado` (`usuario` OneToOne a `User`, `nombre`, `dni`, `rol` ADMIN/OPERADOR).
- Usuarios creados con `create_user` (contraseña con hash PBKDF2): `admin_ut` (Administrador), `operador_ut` y `operador2_ut` (Operador).
- `rest_framework.authtoken`, `TokenAuthentication` e `IsAuthenticated` por defecto ya quedaron configurados en el Ejercicio 4 (mismo proyecto). Para el panel se registró `POST /api/panel/login/` (`PanelLoginView`, hereda de `ObtainAuthToken`), que además rechaza a quien no es empleado, y `GET /api/panel/perfil/`.

| Solicitud | Código |
|---|---|
| Login `admin_ut` con clave correcta | 200, token y `rol: ADMIN` |
| Login `operador_ut` con clave correcta | 200, token y `rol: OPERADOR` |
| Login `operador_ut` con clave incorrecta | 400 |
| Login `ana` (cliente de la cafetería, no es empleado) | 403 |
| `GET /api/panel/perfil/` con token | 200 |
| `GET /api/panel/perfil/` sin token | 401 |

### Ejercicio 11 — Permisos en los ViewSets del proyecto

- `panel/permissions.py`: `EsEmpleado`, `EsAdministrador` y `LecturaEmpleadoEscrituraAdmin` (lectura para cualquier empleado, escritura solo para el administrador).
- `ProductoViewSet` y `CategoriaViewSet` (`/api/productos/`, `/api/categorias/`): `permission_classes = [LecturaEmpleadoEscrituraAdmin]`.
- `PedidoPanelViewSet` (`/api/ventas/`): `get_permissions` con `EsAdministrador` para `destroy` y `EsEmpleado` para el resto; `get_queryset` filtra por `registrado_por=request.user` salvo para el administrador; `perform_create` guarda `registrado_por=request.user`.
- Pruebas: `bash pruebas/ej11_permisos_panel.sh`.

| Recurso | Acción | Sin sesión | Operador | Administrador |
|---|---|---|---|---|
| Productos | Listar | 401 | 200 | 200 |
| Productos | Crear | 401 | 403 | 201 |
| Productos | Editar | 401 | 403 | 200 |
| Productos | Eliminar | 401 | 403 | 204 |
| Ventas | Listar | 401 | 200 (solo las suyas) | 200 (todas) |
| Ventas | Crear | 401 | 201 | 201 |
| Ventas | Editar | 401 | 200 (propia) | 200 |
| Ventas | Eliminar | 401 | 403 | 204 |
| Ventas | Ver / editar venta de otro operador | — | 404 | — |

### Ejercicio 12 — Validación y datos protegidos

- `ProductoSerializer`: `validate_nombre` (mínimo 3 caracteres y sin repetir, sin importar mayúsculas), `validate_precio` (mayor que 0 y hasta S/ 5000) y `validate_stock` (hasta 10 000).
- `PedidoPanelSerializer`: `validate_items` (al menos un producto, cantidades de 1 a 50, sin repetidos, producto activo y con stock), `validate_estado` (todo pedido nuevo inicia en PENDIENTE y luego solo sigue el flujo PENDIENTE → PAGADO → ENVIADO → ENTREGADO, o CANCELADO) y `validate_cliente` (no se cambia después de registrar).
- `id`, `total`, `registrado_por` y `creado_en` son `read_only`: el total se calcula con el precio guardado en la base de datos, `registrado_por` sale de `request.user` (`perform_create`) y la fecha la pone el modelo. Los ítems se guardan en `DetallePedido` y el stock se descuenta con `F()` dentro de `transaction.atomic()`.
- Pruebas: `bash pruebas/ej12_validaciones_panel.sh`.

| Envío | Respuesta |
|---|---|
| Producto con precio 0 | 400 `precio` |
| Producto con stock 50 000 | 400 `stock` |
| Producto con nombre repetido (otro uso de mayúsculas) | 400 `nombre` |
| Venta sin productos | 400 `items` |
| Venta con cantidad 0 | 400 `items` |
| Venta de un producto sin stock | 400 `items` |
| Venta con `estado` ENTREGADO al crear | 400 `estado` |
| Venta con `total: "1.00"` y `registrado_por: "admin_ut"` | 201 con total 339.70 y `registrado_por: operador_ut` |
| PATCH de PENDIENTE a ENTREGADO | 400 `estado` |
| PATCH cambiando el cliente | 400 `cliente` |

Ninguna respuesta de login, perfil, ventas ni productos incluye `password` ni hashes: los serializers solo exponen `username`, `nombre` y `rol`.

### Ejercicio 13 — Login y rutas protegidas en React

- `App.jsx`: la vista **Panel UrbanTrend** muestra `Login` (con `ruta="/panel/login/"`) mientras no hay token y `PanelUrbanTrend` cuando lo hay. El evento `sesion-expirada` de `api.js` (respuesta 401) devuelve al login.
- `pages/PanelUrbanTrend.jsx`: pide `GET /api/panel/perfil/` para conocer el rol desde el servidor; botón **Cerrar sesión** que llama `POST /api/panel/logout/` (borra el token en Django) y luego borra el token de `localStorage` y el estado de React.
- `components/panel/TablaProductos.jsx` y `TablaVentas.jsx`: el formulario de producto y los botones **Eliminar** solo se dibujan si `esAdmin`; el operador ve el catálogo en modo lectura y solo sus ventas.
- En Network se ve `Authorization: Token …` en cada solicitud (token oculto en la captura).

**Por qué ocultar el botón no basta:** React corre en el navegador del usuario y cualquiera puede cambiar el estado con las DevTools o enviar la petición directamente con curl. Esconder **Eliminar** solo mejora la interfaz; quien realmente lo impide es Django: `DELETE /api/productos/<id>/` con el token del operador responde 403 (Ejercicio 11), aunque el botón no exista en su pantalla.

### Ejercicio 14 — Configuración segura, pruebas y publicación

- `settings.py` con variables de entorno (Ejercicio 8); `DJANGO_DEBUG=False python manage.py check --deploy` deja 2 advertencias justificadas (W005 y W021).
- `README.md` con la tabla de pruebas de seguridad: acceso sin token, datos de otro usuario, datos inválidos y alterados, texto con `<script>` (React lo muestra como texto), token revocado y respuestas sin contraseñas.
- `python manage.py check` sin problemas, `npm run lint` con 0 advertencias y 0 errores, `npm run build` correcto.
- `node_modules`, `dist`, `db.sqlite3` y `.env` no están en el repositorio.
