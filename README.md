# Laboratorio 15 — Seguridad en una aplicación de comercio electrónico

- **Curso:** Desarrollo de Aplicaciones Empresariales — Tecsup, 2026-II
- **Estudiante:** Erick Arturo Gamarra Mundaca
- **Proyecto integrador:** UrbanTrend (tienda de ropa urbana) — panel administrativo propio con Django REST Framework y React
- **Repositorio:** https://github.com/ErickGamarra/Laboratorio15_Django

Este laboratorio continúa el Laboratorio 14 y protege la aplicación por capas: contraseñas con hash, login con token, permisos por perfil, validación en el servidor, login en React y configuración segura con variables de entorno.

## Estructura

```
src/                      Proyecto Django (config, catalogo, pedidos, panel, cafe, store, logistics, core)
  cafe/                   Parte 1: API de práctica de Café Andino (Producto, Cliente, Pedido)
  panel/                  Parte 2: Empleado (rol ADMIN/OPERADOR), permisos y login del panel
  catalogo/, pedidos/     Entidad principal (Producto) y ventas del panel (Pedido + DetallePedido)
  .env.example            Plantilla de variables de entorno (el .env real no se sube)
frontend/                 React + Vite (Login.jsx, MisPedidos.jsx, PanelUrbanTrend.jsx, api.js)
pruebas/                  Scripts con curl para las matrices de permisos y validaciones
docs/LABORATORIO15.md     Desarrollo de los 14 ejercicios
docs/capturas-lab15/      Capturas del laboratorio
```

## Cómo ejecutar

```bash
# Backend
cd src
cp .env.example .env          # completar DJANGO_SECRET_KEY (get_random_secret_key)
python -m venv ../.venv && source ../.venv/bin/activate   # Windows: ..\.venv\Scripts\Activate.ps1
pip install -r ../requirements.txt
python manage.py migrate
python seed_catalogo.py && python seed_cafe.py
python manage.py runserver

# Frontend (otra terminal)
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

Variables de entorno (en PowerShell: `$env:DJANGO_DEBUG="False"`):

| Variable | Uso |
|---|---|
| `DJANGO_DEBUG` | `True` solo en desarrollo. Con `False` se activan `SECURE_SSL_REDIRECT`, cookies `Secure` y HSTS (3600 s). |
| `DJANGO_SECRET_KEY` | Obligatoria cuando `DEBUG` es `False`. |
| `DJANGO_ALLOWED_HOSTS` | Lista separada por comas (por defecto `127.0.0.1,localhost`). |

## Perfiles y endpoints del panel

| Endpoint | Sin sesión | Operador | Administrador |
|---|---|---|---|
| `POST /api/panel/login/` | Devuelve token y rol (400 si la clave es incorrecta, 403 si no es empleado) | — | — |
| `GET /api/panel/perfil/` · `POST /api/panel/logout/` | 401 | 200 / 204 | 200 / 204 |
| `/api/productos/`, `/api/categorias/` | 401 | Solo lectura (escritura 403) | CRUD completo |
| `/api/ventas/` | 401 | Lista, registra y edita solo sus ventas; eliminar 403 | Todas; puede eliminar |
| `/api/clientes/` | 401 | Lectura | Lectura |

## Tabla de pruebas de seguridad

| # | Prueba | Solicitud | Resultado esperado | Resultado obtenido |
|---|---|---|---|---|
| 1 | Acceso sin token | `GET /api/productos/` sin `Authorization` | 401 | 401 `Las credenciales de autenticación no se proveyeron.` |
| 2 | Login con clave incorrecta | `POST /api/panel/login/` | 400 | 400 `No puede iniciar sesión con las credenciales proporcionadas.` |
| 3 | Usuario que no es empleado | `POST /api/panel/login/` con `ana` | 403 | 403 `El usuario no pertenece al panel de UrbanTrend.` |
| 4 | Operador crea, edita o elimina un producto | `POST/PATCH/DELETE /api/productos/` | 403 | 403 |
| 5 | Operador elimina una venta | `DELETE /api/ventas/<id>/` | 403 | 403 |
| 6 | Datos de otro usuario | `operador2_ut` pide `GET /api/ventas/<id de operador_ut>/` | 404 | 404 |
| 7 | Datos inválidos | Producto con precio 0 / stock 50 000 / nombre repetido | 400 | 400 con el mensaje de cada regla |
| 8 | Venta inválida | Sin ítems, cantidad 0 o producto sin stock | 400 | 400 |
| 9 | Datos alterados | Venta con `"total": "1.00"` y `"registrado_por": "admin_ut"` | 201 con total y usuario del servidor | 201, total 339.70 y `registrado_por: operador_ut` |
| 10 | Estado fuera de flujo | `PATCH` de PENDIENTE a ENTREGADO | 400 | 400 `No se puede pasar de PENDIENTE a ENTREGADO.` |
| 11 | Texto con `<script>` | Producto `<script>alert('XSS')</script>Polo Script` | React lo muestra como texto, sin ejecutar | Se ve como texto en la tabla; no aparece ninguna alerta |
| 12 | Token revocado | Cerrar sesión o borrar el token y recargar | 401 y vuelta al login | 401; React borra el token y muestra el login |
| 13 | Contraseñas en respuestas | Login, perfil, ventas y productos | Sin `password` ni hashes | Ninguna respuesta los incluye |
| 14 | Configuración | `DJANGO_DEBUG=False python manage.py check --deploy` | Solo advertencias justificadas | 2 (W005 y W021, HSTS de subdominios y preload: sin dominio propio en el laboratorio) |

Scripts: `bash pruebas/ej05_permisos_cafe.sh`, `bash pruebas/ej11_permisos_panel.sh`, `bash pruebas/ej12_validaciones_panel.sh` (con el servidor en `127.0.0.1:8000`).

## Verificación

- `python manage.py check` → sin problemas.
- `npm run lint` → 0 advertencias y 0 errores.
- `npm run build` → compilación correcta.
- `node_modules`, `dist`, `db.sqlite3` y `.env` están en `.gitignore` y no forman parte del repositorio.
