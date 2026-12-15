---
inclusion: always
---

# Tecnología y convenciones de código

## Pila

- Python 3.13, Flask, SQLite (módulo `sqlite3` de la biblioteca estándar), plantillas Jinja2.
- HTML semántico, CSS propio, JavaScript nativo solo cuando sea imprescindible (mejora progresiva: todo funciona sin JS).
- Pytest para las pruebas.
- **Prohibido:** React, Node, Tailwind, Bootstrap, CDNs y cualquier recurso servido desde terceros. La aplicación funciona sin conexión.

## Estructura

```
src/umbral/
  __init__.py      fábrica create_app()
  db.py            conexión y esquema SQLite
  repository.py    consultas (persistencia)
  validators.py    validación de NIF, importes, fechas y textos
  money.py         importes en céntimos (int) y formato es-ES
  dates.py         fechas en formato largo español
  certificates.py  composición del certificado (sin HTML)
  security.py      CSRF y cabeceras de seguridad
  seed.py          carga de datos sintéticos
  views/           blueprints Flask (presentación)
  templates/       Jinja2
  static/          css, js, brand (SVG)
data/datos_sinteticos.json   datos sintéticos reproducibles
tests/             pytest
run.py             arranque (python run.py) y carga de datos (python run.py --seed)
```

## Reglas

- Importes **siempre** en céntimos (`int`) en base de datos y lógica; conversión desde texto con `Decimal`, nunca con `float`.
- **Consultas parametrizadas** siempre (`?`). Nunca formatear SQL con datos del usuario.
- Toda entrada del usuario se valida en el servidor (`validators.py`) y los errores se devuelven junto al campo.
- Todo formulario `POST` lleva token CSRF.
- Sin secretos en el repositorio: la `SECRET_KEY` sale de la variable de entorno `UMBRAL_SECRET_KEY` o se genera al arrancar.
- Nombres de código en inglés; textos de interfaz en español.
- Commits con Conventional Commits en ramas `feature/*`; `main` siempre funcional.
