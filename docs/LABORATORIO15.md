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
