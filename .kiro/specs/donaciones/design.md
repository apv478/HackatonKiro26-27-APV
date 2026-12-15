# Diseño · Gestión de donaciones y certificados

## Arquitectura

Aplicación Flask monolítica, renderizado en servidor, en capas:

```
Navegador ──HTTP──▶ views/ (blueprints)  ── presentación, formularios, CSRF
                        │
                        ├─▶ validators.py   ── reglas de entrada (R2.2, R3.2, R3.3, R1.2)
                        ├─▶ certificates.py ── composición del certificado (R4)
                        ├─▶ money.py        ── céntimos ⇄ texto es-ES
                        └─▶ repository.py   ── SQL parametrizado (R7.3)
                                   │
                                   ▼
                             SQLite (instance/umbral.db)
```

- `create_app(config)` crea la app; los tests usan una base de datos temporal.
- Sin JavaScript obligatorio. Un único script opcional (`static/js/app.js`) muestra el botón «Imprimir o guardar PDF» y lleva el foco al resumen de errores de los formularios.

## Modelo de datos

```sql
entity(id=1, name, nif, address, postal_code, city, province,
       law_49_2002 INTEGER, beneficiary_art16 INTEGER,
       signer_name, signer_role, updated_at)

donors(id, kind TEXT CHECK(kind IN ('fisica','juridica')),
       name, nif UNIQUE, address, postal_code, city, province,
       created_at, updated_at)

donations(id, donor_id → donors.id, date TEXT (ISO), amount_cents INTEGER CHECK > 0,
          payment_method TEXT, purpose TEXT, created_at)

certificates(id, donation_id UNIQUE → donations.id, number TEXT UNIQUE,
             year INTEGER, seq INTEGER, issued_at TEXT)
```

## Validaciones (`validators.py`)

- **DNI:** 8 dígitos + letra `TRWAGMYFPDXBNJZSQVHLCKE[n % 23]`.
- **NIE:** X/Y/Z → 0/1/2 + 7 dígitos + letra (mismo algoritmo).
- **CIF:** letra de organización + 7 dígitos + control (dígito o letra `JABCDEFGHI`), cálculo estándar de pares/impares.
- **Importe:** `Decimal` desde texto con coma o punto, > 0, ≤ 1.000.000, ≤ 2 decimales → céntimos `int`.
- **Fecha:** ISO `AAAA-MM-DD`, no futura.

## Certificado (`certificates.py`)

`build_certificate(entity, donor, donation, cert)` devuelve un diccionario con todos los textos del art. 24 ya redactados; la plantilla solo los pinta. `missing_requirements(entity)` devuelve la lista de motivos que impiden emitir (R1.3). La numeración se asigna en `repository.issue_certificate()` dentro de una transacción.

## Rutas

| Ruta | Función |
|---|---|
| `GET /` | Panel (R5) |
| `GET/POST /entidad` | Ficha de la entidad (R1) |
| `GET /donantes?q=` | Listado y búsqueda (R2.4) |
| `GET/POST /donantes/nuevo`, `/donantes/<id>/editar` | Alta y edición (R2) |
| `GET /donantes/<id>` | Ficha e histórico (R3.4) |
| `GET /donaciones?donante=&anio=` | Histórico (R3.4) |
| `GET/POST /donaciones/nueva` | Registro (R3) |
| `GET /donaciones/<id>` | Detalle de una donación (R3) |
| `GET /donaciones/<id>/certificado` | Consultar el certificado o la pantalla para emitirlo (R4) |
| `POST /donaciones/<id>/certificado` | Emitir el certificado y asignarle número (R4.2) |
| `GET /aviso-legal`, `/privacidad`, `/accesibilidad` | Textos legales (R7.1) |

## Seguridad

- CSRF: token aleatorio por sesión, campo oculto `csrf_token`, comprobado en `before_request` para todo POST.
- Cabeceras: CSP `default-src 'self'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`, `X-Frame-Options: DENY`.
- Jinja2 escapa todo por defecto; no se usa `|safe` con datos del usuario.

## Interfaz

Sistema visual en `.kiro/steering/marca-y-diseno.md`. Cabecera negra con diagonal roja, titulares condensados, contenido sobre papel. El certificado usa una hoja de estilos de impresión (`@media print`) que oculta la navegación y ajusta a A4.

## Estrategia de pruebas

- Unitarias: validadores (NIF válidos/erróneos, importes límite), dinero, certificado (contiene las cinco menciones del art. 24).
- Integración con el cliente de pruebas de Flask: alta de donante, rechazo sin CSRF, registro de donación, certificado con número correlativo, panel calculado.
