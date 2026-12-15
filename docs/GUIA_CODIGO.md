# Guía del código · Fundación Umbral

Esta guía explica **este** repositorio: sus archivos, sus funciones y cómo se conectan. Al terminarla deberías poder leer cualquier parte del código, saber dónde tocar para cada cambio y comprobar que no has roto nada.

Todos los nombres de archivos, funciones y tablas que aparecen aquí existen en el código. Si cambias uno, actualiza también esta guía.

---

## 1. Visión general

### Qué problema resuelve

Una ONG necesita registrar las donaciones en dinero que recibe y entregar a cada donante un **certificado fiscal** con el contenido del **artículo 24 de la Ley 49/2002**, para que pueda deducirse la donación en el IRPF. La aplicación guarda la ficha de la entidad, los donantes y las donaciones, y genera ese certificado listo para imprimir o guardar como PDF.

### Tecnologías

| Pieza | Para qué | Dónde se nota |
|---|---|---|
| **Python 3** | Lenguaje de todo el servidor | `src/umbral/*.py` |
| **Flask** | Recibe peticiones HTTP y decide qué función las atiende | `views/*.py`, `__init__.py` |
| **SQLite** | Base de datos en un único archivo (`instance/umbral.db`) | `db.py`, `repository.py` |
| **Jinja2** | Plantillas HTML con huecos que se rellenan con datos | `templates/` |
| **CSS propio** | Identidad visual y diseño responsive | `static/css/umbral.css` |
| **JavaScript nativo** | Solo dos mejoras opcionales | `static/js/app.js` |
| **pytest** | Pruebas automáticas | `tests/` |

No hay React, Node ni frameworks CSS. Las únicas dependencias externas son Flask y pytest (`requirements.txt`).

### Organización en una frase

Las **vistas** (`views/`) reciben la petición, piden a los **validadores** (`validators.py`) que comprueben los datos, usan el **repositorio** (`repository.py`) para leer o escribir en SQLite y entregan el resultado a una **plantilla** (`templates/`) que genera el HTML.

---

## 2. Mapa de archivos

```
HackatonKiro26-27-APV/
├── run.py                    Arranque (python run.py) y carga de datos (python run.py --seed)
├── requirements.txt          Dependencias: Flask y pytest
├── data/
│   └── datos_sinteticos.json Datos ficticios de la demo
├── src/umbral/               La aplicación
│   ├── __init__.py           create_app(): crea y configura la app Flask
│   ├── db.py                 Conexión SQLite y esquema de tablas
│   ├── repository.py         Todas las consultas SQL
│   ├── validators.py         Validación de NIF, importes, fechas y formularios
│   ├── certificates.py       Textos de los certificados individual y anual (art. 24)
│   ├── recurring.py          Reglas de las donaciones periódicas (fechas de cuota, estados)
│   ├── tax_rules.py          Reglas fiscales de la Ley 49/2002 (simulador y modelo 182)
│   ├── model182.py           Exportación auxiliar del modelo 182
│   ├── money.py              Formato de importes (céntimos → «1.234,56 €»)
│   ├── dates.py              Formato de fechas («15 de diciembre de 2026»)
│   ├── security.py           Protección CSRF y cabeceras de seguridad
│   ├── seed.py               Carga de los datos sintéticos
│   ├── views/                Rutas, agrupadas por bloque (blueprints)
│   ├── templates/            Plantillas Jinja2
│   └── static/               CSS, JavaScript, logotipos e imágenes
├── tests/                    Pruebas con pytest
├── docs/                     Documentación (esta guía, arquitectura, checklists, pitch, briefing)
└── .kiro/                    Especificaciones, reglas (steering), skill y hooks de Kiro
```

### Responsabilidad de cada módulo

| Archivo | Responsabilidad | No hace |
|---|---|---|
| `__init__.py` | Crea la app, registra blueprints, filtros de plantilla, menú y páginas de error | Lógica de negocio |
| `db.py` | Abre y cierra la conexión, crea las tablas y la ficha por defecto de la entidad | Consultas de negocio |
| `repository.py` | Lee y escribe datos con SQL parametrizado | Validar ni generar HTML |
| `validators.py` | Convierte texto del formulario en datos limpios o mensajes de error | Acceder a la base de datos |
| `certificates.py` | Redacta los textos de los certificados y comprueba si la entidad puede emitirlos | HTML ni SQL |
| `recurring.py` | Calcula las fechas de cuota, las cuotas pendientes y los cambios de estado de una recurrencia | Cobrar ni guardar |
| `tax_rules.py` | Porcentajes, tramos, límites y recurrencia fiscal; `simulate` | Leer formularios |
| `model182.py` | Campos y validación del registro de declarado del modelo 182; filas del CSV | Acceder a la base de datos |
| `security.py` | Comprueba el token CSRF y añade cabeceras HTTP | — |
| `views/*.py` | Une todo lo anterior para cada URL | SQL directo |
| `templates/` | Presentación | Cálculos (salvo formato) |

### Qué archivo tocar según el cambio

| Quiero… | Archivos |
|---|---|
| Cambiar un texto de una pantalla | La plantilla en `templates/` |
| Cambiar colores, tamaños o diseño | `static/css/umbral.css` |
| Añadir o cambiar una regla de validación | `validators.py` (+ test en `tests/test_validators.py`) |
| Cambiar el texto legal del certificado | `certificates.py` → `build_certificate` (+ `tests/test_certificates.py`) |
| Añadir una columna a una tabla | `db.py` (`SCHEMA`), `repository.py`, `validators.py`, la vista y la plantilla |
| Añadir una página nueva | Una función en `views/`, una plantilla y, si va en el menú, `NAV_ITEMS` en `__init__.py` |
| Cambiar los datos de la demo | `data/datos_sinteticos.json` |
| Cambiar un porcentaje o límite fiscal | **Solo** `tax_rules.py` (+ `tests/test_tax_rules.py`) |

---

## 3. Arquitectura

```mermaid
flowchart TD
    B[Navegador] -->|HTTP| S[security.py<br>_check_csrf / _security_headers]
    S --> V[views/*.py<br>blueprints]
    V --> VA[validators.py<br>donor_form, donation_form, entity_form]
    V --> C[certificates.py<br>build_certificate, missing_requirements]
    V --> R[repository.py<br>consultas SQL]
    R --> D[(SQLite<br>instance/umbral.db)]
    V --> T[templates/*.html<br>Jinja2]
    T --> F[Filtros: eur, date_es,<br>mask_nif, payment_label]
    T -->|HTML + CSS| B
```

### Cómo funciona Flask aquí

1. `run.py` llama a `create_app()` (en `src/umbral/__init__.py`).
2. `create_app()`:
   - configura la app (`SECRET_KEY`, ruta de la base de datos, cookies de sesión seguras);
   - llama a `db.init_app(app)`, que crea las tablas si no existen y registra `close_db` para cerrar la conexión al final de cada petición;
   - llama a `security.init_app(app)`, que engancha `_check_csrf` antes de cada petición y `_security_headers` después;
   - registra los filtros de plantilla con `_register_filters`;
   - registra los **blueprints**: `pages`, `dashboard`, `entity`, `donors`, `donations`, `certificates`, `annual`, `recurring` y `fiscal`.
3. Cada blueprint asocia URLs a funciones. Por ejemplo, en `views/donors.py`, `@bp.route("/nuevo", methods=["GET", "POST"])` asocia `/donantes/nuevo` a la función `create`.

### Rutas existentes

| URL | Función |
|---|---|
| `GET /` | `dashboard.index` |
| `GET/POST /entidad` | `entity.edit` |
| `GET /donantes` | `donors.index` |
| `GET/POST /donantes/nuevo` | `donors.create` |
| `GET /donantes/<id>` | `donors.detail` |
| `GET/POST /donantes/<id>/editar` | `donors.edit` |
| `GET /donaciones` | `donations.index` |
| `GET/POST /donaciones/nueva` | `donations.create` |
| `GET /donaciones/<id>` | `donations.created` |
| `GET /donaciones/<id>/certificado` | `certificates.show` |
| `POST /donaciones/<id>/certificado` | `certificates.issue` |
| `GET /certificados-anuales` | `annual.index` |
| `GET /certificados-anuales/<donante>/<año>` | `annual.show` |
| `POST /certificados-anuales/<donante>/<año>` | `annual.issue` |
| `GET /donaciones-periodicas` | `recurring.index` |
| `GET/POST /donaciones-periodicas/nueva` | `recurring.create` |
| `GET /donaciones-periodicas/<id>` | `recurring.detail` |
| `POST /donaciones-periodicas/<id>/estado` | `recurring.change_status` |
| `POST /donaciones-periodicas/<id>/cuotas` | `recurring.confirm_occurrence` |
| `GET/POST /fiscal/simulador` | `fiscal.simulator` |
| `GET /fiscal/modelo-182` | `fiscal.model_182` |
| `POST /fiscal/modelo-182` | `fiscal.model_182_download` |
| `GET /aviso-legal`, `/privacidad`, `/accesibilidad` | `pages.legal`, `pages.privacy`, `pages.accessibility` |

### Plantillas Jinja2

- `base.html` es el esqueleto común: enlace «Saltar al contenido», banda DEMO, cabecera con el menú, mensajes flash, pie con los enlaces legales. Las demás plantillas lo extienden con `{% extends "base.html" %}` y rellenan `{% block title %}` y `{% block content %}`.
- `partials/forms.html` define **macros** reutilizables: `field` (campo con etiqueta, ayuda y error accesibles), `select`, `error_summary` (resumen de errores) y `csrf` (campo oculto con el token).
- `partials/icons.html` define la macro `icon(name)` con los iconos SVG.
- Los **filtros** se usan con una barra: `{{ d.amount_cents|eur }}` muestra `1.250,75 €`. Se definen en `_register_filters`:
  - `eur` → `money.format_eur`
  - `date_es` → `dates.long_date`
  - `mask_nif` → `validators.mask_nif`
  - `payment_label` → nombre legible de la forma de pago (`PAYMENT_METHODS`)
- Jinja2 **escapa** todo lo que imprime, así que un nombre con `<script>` se muestra como texto.

### CSS y JavaScript

- Un único archivo de estilos: `static/css/umbral.css`. Empieza con las variables de color y tipografía (`:root`), sigue por componentes (cabecera, botones, formularios, tablas, indicadores…) y termina con las reglas de movimiento reducido, móvil, alto contraste e impresión.
- La política de seguridad (CSP) **prohíbe estilos y scripts en línea**: no uses `style="..."` ni `<script>` dentro del HTML. Crea una clase en el CSS.
- `static/js/app.js` es opcional: muestra el botón «Imprimir o guardar PDF» (que llama a `window.print()`) y lleva el foco al resumen de errores. Sin JavaScript todo sigue funcionando.

---

## 4. Recorrido de peticiones reales

### 4.1. Crear un donante

1. **GET `/donantes/nuevo`** → `views/donors.py` · `create()` llama a `_render_form()` → plantilla `donors/form.html`. La macro `csrf()` inserta el token de `security.csrf_token()`.
2. El usuario envía el formulario: **POST `/donantes/nuevo`**.
3. `security._check_csrf()` compara el token del formulario con el de la sesión (`hmac.compare_digest`). Si no coincide → error 400.
4. `create()` llama a `validators.donor_form(request.form)`, que valida cada campo con `Form.field`:
   - `validate_choice` (tipo de donante), `clean_text` (nombre, dirección…), `validate_nif` (según el tipo), `validate_postal_code`.
5. `create()` añade dos comprobaciones: la casilla de consentimiento (`consent`) y que el NIF no exista ya (`repository.find_donor_by_nif`).
6. Si hay errores → se vuelve a pintar `donors/form.html` con código **422**, el resumen de errores y cada mensaje junto a su campo.
7. Si todo es correcto → `repository.create_donor(form.data)` hace el `INSERT`, se guarda un mensaje con `flash()` y se redirige (**302**) a `/donantes/<id>`.

### 4.2. Registrar una donación

```mermaid
sequenceDiagram
    actor U as Usuario
    participant V as views/donations.py<br>create()
    participant VA as validators.py<br>donation_form()
    participant R as repository.py
    participant DB as SQLite
    U->>V: GET /donaciones/nueva
    V->>R: donor_options()
    V-->>U: donations/form.html
    U->>V: POST /donaciones/nueva (+ csrf_token)
    V->>VA: donation_form(request.form)
    VA-->>V: form.data / form.errors
    alt hay errores
        V-->>U: 422 + formulario con errores
    else datos válidos
        V->>R: get_donor(donor_id)
        V->>R: create_donation(form.data)
        R->>DB: INSERT INTO donations (...) VALUES (?, ?, ?, ?, ?)
        V-->>U: 302 → /donaciones/<id>
    end
```

- `donation_form` usa `parse_date` (fecha válida y no futura), `parse_amount` (texto → céntimos), `validate_choice` (forma de pago) y `clean_text` (destino).
- El detalle se muestra con `donations.created` y la plantilla `donations/detail.html`.

### 4.3. Consultar el histórico

- **GET `/donaciones?donante=3&anio=2026`** → `donations.index` lee los filtros con `request.args.get(..., type=int)` y llama a `repository.list_donations(donor_id=..., year=...)`.
- `list_donations` construye el `WHERE` solo con los filtros presentes y siempre con `?` como marcador.
- La vista calcula el total y pasa también `donor_options()` y `donation_years()` para los desplegables.
- En la ficha de un donante (`donors.detail`) se usa la misma función con `donor_id`.

### 4.4. Generar (emitir) un certificado

```mermaid
flowchart TD
    A[GET /donaciones/id/certificado<br>certificates.show] --> B{missing_requirements<br>entity}
    B -->|hay motivos| X[Pantalla: no se puede emitir<br>enlace a la ficha de la entidad]
    B -->|sin motivos| C{get_certificate<br>donation_id}
    C -->|no existe| E[Pantalla: botón Emitir certificado<br>formulario POST]
    E --> P[POST /donaciones/id/certificado<br>certificates.issue]
    P --> Q[repository.issue_certificate<br>número UMB-AAAA-NNNN]
    Q --> A
    C -->|existe| D[build_certificate<br>entity, donor, donation, certificate]
    D --> T[certificates/show.html<br>documento imprimible]
```

- Consultar (`GET`) **nunca** crea un número; solo `POST` lo hace. Así, abrir la página dos veces no gasta números.
- `issue_certificate` es idempotente: si la donación ya tiene certificado, lo devuelve sin renumerar.

### 4.5. Imprimir un certificado

1. En `certificates/show.html`, el botón tiene el atributo `data-print` y está oculto (`hidden`).
2. `app.js` lo muestra y le asocia `window.print()`. Sin JavaScript, se imprime con Ctrl+P.
3. En `umbral.css`, el bloque `@media print`:
   - fija A4 con márgenes de 16 mm (`@page`);
   - oculta cabecera, pie, banda DEMO y todo lo que tenga la clase `no-print`;
   - conserva el filete rojo (`print-color-adjust: exact`).
4. En el diálogo de impresión, «Guardar como PDF» genera el PDF.

---

## 5. Base de datos

El esquema está en `db.py` → `SCHEMA`. `init_db()` lo ejecuta con `CREATE TABLE IF NOT EXISTS` y crea la ficha de la entidad con `DEFAULT_ENTITY` si no existe.

```mermaid
erDiagram
    entity {
        INTEGER id PK "siempre 1"
        TEXT name
        TEXT nif
        TEXT address
        TEXT postal_code
        TEXT city
        TEXT province
        INTEGER law_49_2002
        INTEGER beneficiary_art16
        TEXT signer_name
        TEXT signer_role
        TEXT updated_at
    }
    donors {
        INTEGER id PK
        TEXT kind "fisica | juridica"
        TEXT name
        TEXT nif UK
        TEXT address
        TEXT postal_code
        TEXT city
        TEXT province
        TEXT created_at
        TEXT updated_at
    }
    donations {
        INTEGER id PK
        INTEGER donor_id FK
        TEXT date "AAAA-MM-DD"
        INTEGER amount_cents "mayor que 0"
        TEXT payment_method
        TEXT purpose
        TEXT created_at
    }
    certificates {
        INTEGER id PK
        INTEGER donation_id FK "único"
        TEXT number UK "UMB-AAAA-NNNN"
        INTEGER year
        INTEGER seq
        TEXT issued_at
    }
    annual_certificates {
        INTEGER id PK
        INTEGER donor_id FK
        INTEGER year
        TEXT number UK "UMB-AN-AAAA-NNNN"
        INTEGER seq
        INTEGER total_cents
        INTEGER donation_count
        TEXT issued_at
    }
    recurring_donations {
        INTEGER id PK
        INTEGER donor_id FK
        INTEGER amount_cents
        TEXT frequency
        TEXT start_date
        TEXT end_date "opcional"
        TEXT payment_method
        TEXT purpose
        TEXT status "activa | pausada | cancelada"
    }
    donors ||--o{ donations : "realiza"
    donations ||--o| certificates : "tiene"
    donors ||--o{ annual_certificates : "recibe"
    donors ||--o{ recurring_donations : "programa"
    recurring_donations ||--o{ donations : "genera al confirmar"
```

- **Claves primarias:** `id` en todas. `entity` solo admite `id = 1` (`CHECK (id = 1)`).
- **Columnas añadidas a `donations`:** `recurring_id` y `occurrence_date` (cuota de una recurrencia). Como `CREATE TABLE IF NOT EXISTS` no modifica tablas existentes, `init_db()` las añade con `ALTER TABLE` a partir de `MIGRATIONS`, y crea el índice único `idx_donations_occurrence` (`POST_MIGRATION`).
- **Claves foráneas:** `donations.donor_id → donors.id` (`ON DELETE RESTRICT`: no se puede borrar un donante con donaciones) y `certificates.donation_id → donations.id`. `get_db()` activa `PRAGMA foreign_keys = ON` en cada conexión, porque SQLite no las comprueba por defecto.
- **Unicidad:** `donors.nif`, `certificates.donation_id`, `certificates.number` y la pareja `(year, seq)`.
- **Importes:** en **céntimos enteros** (`amount_cents`). 1.250,75 € se guarda como `125075`. Nunca se usa `float`: `parse_amount` convierte con `Decimal` y `format_eur` vuelve a texto.
- **Fechas:** texto ISO (`2026-03-10`), así que se ordenan bien como texto y se filtra el año con `substr(date, 1, 4)`.

### Inicializar y poblar

- Al arrancar, `db.init_app` → `init_db()` crea lo que falte. La base de datos vive en `instance/umbral.db`, fuera de Git.
- `python run.py --seed` llama a `seed.load()`, que:
  1. borra las tablas y las vuelve a crear;
  2. valida cada registro de `data/datos_sinteticos.json` con **los mismos validadores** que la interfaz (`entity_form`, `donor_form`, `donation_form`); si alguno no es válido, se detiene con un error;
  3. inserta entidad, donantes y donaciones;
  4. emite los certificados de las donaciones indicadas en `certificates_for`.

---

## 6. Validaciones y seguridad

### Identificadores fiscales (`validators.py`)

| Función | Formato | Cálculo del control |
|---|---|---|
| `is_valid_dni` | 8 cifras + letra | Letra = `DNI_LETTERS[número % 23]` |
| `is_valid_nie` | X/Y/Z + 7 cifras + letra | X→0, Y→1, Z→2 y el mismo cálculo que el DNI |
| `is_valid_cif` | Letra + 7 cifras + control | Suma de posiciones pares + dígitos de (impares × 2); control = `(10 − suma % 10) % 10`, como cifra o como letra de `CIF_CONTROL_LETTERS`, según la letra inicial |

`validate_nif(value, kind)` normaliza (quita espacios, puntos y guiones; pasa a mayúsculas) y elige la regla según el tipo: persona física → DNI o NIE; persona jurídica o entidad → CIF. Sus mensajes distinguen «la letra no es correcta» de «el formato no es válido».

### Importes (`parse_amount`)

- Acepta `50`, `50,5`, `1.250,75`, `1.250` (miles) y `50.25` (punto decimal).
- Rechaza vacío, texto, `NaN`, infinito, más de dos decimales, 0 o negativos y más de 1.000.000 €.
- Devuelve **céntimos** (`int`).

### Formularios (`Form`)

`Form.field(nombre, función, ...)` ejecuta la función de validación; si lanza `ValidationError`, guarda el mensaje en `form.errors[nombre]`, y si no, el valor limpio en `form.data[nombre]`. `form.ok` indica si no hubo errores. Así cada vista recibe todos los errores a la vez, no solo el primero.

### CSRF (`security.py`)

- `csrf_token()` crea un token aleatorio por sesión y lo guarda en la cookie de sesión firmada.
- `_check_csrf()` se ejecuta antes de **cada** petición `POST` y compara en tiempo constante. Si falta o no coincide, `abort(400)`.
- Las plantillas lo insertan con la macro `csrf()`.

### Consultas parametrizadas (`repository.py`)

Todos los valores van como parámetros (`?`), nunca pegados al texto SQL:

```python
get_db().execute("SELECT * FROM donors WHERE id = ?", (donor_id,))
```

En la búsqueda (`list_donors`) además se escapan `%` y `_` para que el texto del usuario no actúe como comodín de `LIKE`. Hay un test que prueba `' OR 1=1 --`.

### Cabeceras y errores

- `_security_headers` añade `Content-Security-Policy` (solo recursos propios), `X-Content-Type-Options`, `Referrer-Policy` y `X-Frame-Options`.
- Los errores 400 y 404 se pintan con `error.html` (registrado en `create_app` → `http_error`).
- Formularios con errores → **422**. Registros inexistentes → `abort(404)` (patrón `repository.get_x(id) or abort(404)`).

---

## 7. Sistema de certificados

### Cómo se construye

`certificates.build_certificate(entity, donor, donation, certificate)` recibe cuatro filas de la base de datos y devuelve un diccionario con los textos ya redactados:

| Clave | Contenido |
|---|---|
| `intro` | Quién certifica: firmante, cargo, entidad, NIF y domicilio |
| `certifies` | Cuatro puntos: art. 16 (b), donante + fecha + importe (a, c), destino (e), irrevocabilidad (f) |
| `summary` | Tabla resumen (entidad, donante, fecha, importe, forma de pago, destino) |
| `closing` | Lugar y fecha de emisión |
| `number`, `issued_on`, `amount`, `signer_*`, `demo_notice` | Datos sueltos para la plantilla |

Las letras (a, b, c, e, f) corresponden a los apartados del art. 24; están anotadas en el código. El apartado d) (donativos no dinerarios) no aplica porque la app solo registra dinero.

Funciones auxiliares:
- `amount_in_words(cents)` usa `number_to_words` y `_apocope` («veintiún euros», «un céntimo»).
- `missing_requirements(entity)` devuelve la lista de motivos por los que la entidad no puede emitir (no acogida a la Ley 49/2002, no beneficiaria del art. 16, falta NIF o firmante).

### De dónde salen los datos

`views/certificates.py` · `show()`:
1. `repository.get_donation(donation_id)`: la donación con nombre y NIF del donante y el número de certificado (consulta `DONATION_SELECT` con `JOIN`).
2. `repository.get_entity()`: la ficha de la entidad.
3. `repository.get_certificate(donation_id)`: el certificado, si existe.
4. `repository.get_donor(...)`: el domicilio fiscal completo del donante.

### Numeración

`repository.issue_certificate(donation_id, donation_date, issued_on)`:
1. Si ya existe un certificado para la donación, lo devuelve (no renumera).
2. Calcula `year` a partir de la **fecha de la donación**.
3. Dentro de una transacción (`with db:`) busca `MAX(seq) + 1` de ese año e inserta `UMB-{year}-{seq:04d}`.
4. Las restricciones `UNIQUE` de `number` y `(year, seq)` impiden duplicados aunque algo falle.

### Versión imprimible

Plantilla `certificates/show.html`, bloque `<article class="certificate">`. Usa estilos sobrios (`.certificate`, `.cert-head`, `.cert-table`, `.cert-sign`, `.cert-demo`) y el logotipo a color `brand/umbral-horizontal.svg`. Ver 4.5 para la impresión.

---

## 8. Diseño visual

### Dónde está

- **Reglas de marca:** `.kiro/steering/marca-y-diseno.md` (paleta con ratios de contraste comprobados, tipografía, composición).
- **Variables:** al inicio de `umbral.css` (`--ink`, `--paper`, `--red`, `--red-ink`, `--yellow`, `--blue`, `--muted`, `--font-display`, `--font-text`, `--skew`…).
- **Logotipos:** `static/brand/` (`umbral-horizontal.svg`, `umbral-horizontal-oscuro.svg`, `umbral-horizontal-mono.svg`, `umbral-simbolo.svg`, `umbral-simbolo-mono.svg`, `favicon.svg`).

### Piezas del sistema

| Clase | Uso |
|---|---|
| `.page-head`, `.kicker`, `h1 .accent` | Cabecera editorial de cada página (titular inclinado con una palabra en rojo) |
| `.btn`, `.btn-primary`, `.btn-ghost`, `.btn-yellow` | Botones con corte diagonal |
| `.form`, `.form-grid`, `.field`, `.field-wide` | Formularios |
| `.table-wrap` + `table.table-stack` | Tablas que en móvil se convierten en fichas (usa `data-label` en cada `td`) |
| `.stats` + `.stat`, `.stat-red`, `.stat-yellow`, `.stat-blue` | Indicadores del panel |
| `.slab` + `.on-dark` | Franja negra diagonal |
| `.section-title` | Título de sección con la marca roja |
| `.flash`, `.flash-success`, `.flash-error`, `.flash-info` | Avisos |

### Añadir una página manteniendo el diseño

```html
{% extends "base.html" %}
{% block title %}Mi página{% endblock %}
{% block content %}
<section class="page-head" aria-labelledby="titulo">
  <p class="kicker">Sección</p>
  <h1 id="titulo">Mi <span class="accent">página</span></h1>
  <p class="lede">Una frase que explica para qué sirve.</p>
</section>

<h2 class="section-title">Bloque</h2>
<div class="form">…</div>
{% endblock %}
```

Reglas: un solo `h1`, nada de `style="..."` (la CSP lo bloquea), texto sobre rojo siempre en blanco, y comprobar la página a 320 px.

---

## 9. Tests

### Ejecutarlos

```powershell
.\.venv\Scripts\python -m pytest -q
```

Resultado esperado: una línea de puntos y `131 passed`. Una `F` es un test que falla; pytest muestra debajo el archivo, la línea y los valores comparados. Para ver solo un archivo: `python -m pytest tests/test_certificates.py -q`. Para ver un test concreto con detalle: `python -m pytest -k numbering -vv`.

### Cómo están montados

- `tests/conftest.py` añade `src/` al path y define dos *fixtures*:
  - `app`: una app con base de datos temporal (`tmp_path`), así que los tests no tocan `instance/umbral.db`;
  - `client`: el cliente de pruebas de Flask, que hace peticiones sin abrir un navegador.
- Helpers reutilizables:
  - `test_donors.csrf(client, url)`: lee el token de un formulario;
  - `create_donor(client, **cambios)`;
  - `test_donations.donor_id(client)` y `post_donation(client, donor_id, **cambios)`;
  - `test_certificates.issue(client, donation_id)` y `make_donation(client)`.

### Qué cubren

| Archivo | Cubre |
|---|---|
| `test_pages.py` | Estructura accesible común, enlaces legales, banda DEMO, logotipos |
| `test_validators.py` | DNI, NIE, CIF, máscara de NIF, importes (válidos y no válidos), fechas, código postal |
| `test_donors.py` | Alta, búsqueda, consentimiento, NIF duplicado, edición, entidad, CSRF, cabeceras, inyección SQL |
| `test_donations.py` | Formato de euros, registro en céntimos, histórico y filtros, errores, donante inexistente |
| `test_certificates.py` | Números en letra, contenido del art. 24, numeración estable, bloqueo por entidad, 404 |
| `test_dashboard.py` | Panel vacío, datos sintéticos válidos y reproducibles, cifras desde la base de datos |
| `test_annual.py` | Certificado anual: varias donaciones, otro ejercicio, sin donaciones, totales, numeración, reimpresión, aviso de cambios |
| `test_recurring.py` | Fechas de cuota (fin de mes), periodicidades, estados, confirmación sin duplicados, cancelación, migración |
| `test_tax_rules.py` | Tramos del IRPF, recurrencia, límites del 10 % y 15 %, Sociedades, ejercicios no soportados, redondeo, simulador web |
| `test_model182.py` | Campos del registro, normalización de nombres, errores que bloquean, CSV auxiliar, ejercicio vacío, privacidad |

### Crear un test nuevo

```python
# tests/test_mi_cambio.py
from test_donors import create_donor


def test_la_ficha_muestra_el_municipio(client):
    location = create_donor(client, city="Calatayud").headers["Location"]
    html = client.get(location).get_data(as_text=True)
    assert "Calatayud" in html
```

Para escribir en la base de datos desde un test, usa `with app.app_context():` y `get_db()` (ejemplo en `test_certificate_blocked_when_entity_not_eligible`).

---

## 10. Guía práctica de modificación

### Añadir un campo a un formulario (ejemplo: «observaciones» en la donación)

1. **Base de datos** (`db.py` → `SCHEMA`): añade `notes TEXT NOT NULL DEFAULT ''` a `donations`. Como `CREATE TABLE IF NOT EXISTS` no modifica tablas existentes, vuelve a crear la base de datos con `python run.py --seed`.
2. **Validación** (`validators.py` → `donation_form`): `form.field("notes", clean_text, label="las observaciones", max_len=300, required=False)`.
3. **Persistencia** (`repository.py` → `create_donation`): añade la columna al `INSERT` y su `?`.
4. **Vista** (`views/donations.py`): añade la etiqueta a `LABELS` para el resumen de errores.
5. **Plantilla** (`donations/form.html`): `{{ field("notes", "Observaciones", values.get("notes"), errors, required=false, wide=true) }}`.
6. **Mostrarlo** (`donations/detail.html`): `<dt>Observaciones</dt><dd>{{ donation.notes }}</dd>`.
7. **Test**: registra una donación con `notes` y comprueba que aparece en el detalle.

### Añadir un campo a una tabla del listado

En la plantilla del listado añade un `<th scope="col">` en `thead` y un `<td data-label="…">` en cada fila (`data-label` es el rótulo en móvil). Si el dato no viene en la consulta, añádelo al `SELECT` del repositorio.

### Crear una nueva ruta

```python
# en un archivo de views/, por ejemplo views/donors.py
@bp.get("/<int:donor_id>/resumen")
def summary(donor_id):
    donor = repository.get_donor(donor_id) or abort(404)
    return render_template("donors/summary.html", donor=donor)
```

Si es un bloque nuevo, crea `views/mi_bloque.py` con `bp = Blueprint("mi_bloque", __name__, url_prefix="/...")` y regístralo en `create_app()` (tupla de módulos). Para que salga en el menú, añádelo a `NAV_ITEMS`.

### Añadir una validación

1. Escribe una función en `validators.py` que devuelva el valor limpio o lance `ValidationError("mensaje comprensible")`.
2. Úsala con `form.field(...)` en el formulario que corresponda.
3. Añade tests de casos válidos y no válidos en `tests/test_validators.py`.

### Crear una plantilla nueva

Copia el esqueleto de la sección 8, usa las macros de `partials/forms.html` para los campos (`{% from "partials/forms.html" import field, error_summary, csrf %}`) y no olvides `{{ csrf() }}` en los formularios `POST`.

### Cambiar un estilo

Cambia la variable en `:root` si es un color o una fuente de toda la app; cambia la clase si es un componente. Si tocas colores, comprueba el contraste (mínimo 4,5:1) y actualiza la tabla del steering de marca.

### Añadir una funcionalidad completa

1. Describe el requisito en `.kiro/specs/donaciones/requirements.md` (nuevo identificador).
2. Añade el diseño (tablas, rutas) en `design.md` y las tareas en `tasks.md`.
3. Crea una rama: `git switch -c feature/mi-funcionalidad`.
4. Implementa por capas: esquema → repositorio → validadores o lógica → vista → plantilla.
5. Escribe los tests y ejecuta toda la batería.
6. Haz commit y actualiza la documentación (README y esta guía).

### Ejecutar pruebas

Antes de cada commit: `python -m pytest -q`. Antes de integrar en `main`, además, abre la app (`python run.py`) y recorre a mano lo que has cambiado, también a 320 px de ancho.

---

## 11. Orden recomendado de aprendizaje

| Paso | Archivo | Qué aprenderás |
|---|---|---|
| 1 | `README.md` y `docs/briefing.md` | Qué hace la app y por qué |
| 2 | `.kiro/specs/donaciones/requirements.md` | Los requisitos (R1–R7) que guían el código |
| 3 | `run.py` | Cómo arranca todo |
| 4 | `src/umbral/money.py` y `dates.py` | Funciones pequeñas y puras: buen calentamiento |
| 5 | `src/umbral/__init__.py` | La fábrica de la app, blueprints y filtros |
| 6 | `src/umbral/views/pages.py` y `templates/base.html` | La ruta más simple y el esqueleto HTML |
| 7 | `src/umbral/db.py` | Las tablas y la conexión |
| 8 | `src/umbral/repository.py` | Cómo se consultan los datos |
| 9 | `src/umbral/validators.py` + `tests/test_validators.py` | Validación y cómo se prueba |
| 10 | `src/umbral/views/donors.py` + `templates/donors/form.html` + `partials/forms.html` | Un flujo completo de formulario |
| 11 | `src/umbral/security.py` | CSRF y cabeceras |
| 12 | `src/umbral/views/donations.py` | Filtros e histórico |
| 13 | `src/umbral/certificates.py` + `views/certificates.py` + `templates/certificates/show.html` | La pieza legal y la numeración |
| 14 | `src/umbral/views/dashboard.py` + `templates/dashboard.html` | Agregados SQL y gráfico accesible |
| 15 | `src/umbral/seed.py` + `data/datos_sinteticos.json` | Cómo se reutilizan los validadores para cargar datos |
| 16 | `static/css/umbral.css` | El sistema visual, el responsive y la impresión |
| 17 | `src/umbral/recurring.py` + `views/recurring.py` | Lógica pura separada de la vista; estados |
| 18 | `src/umbral/tax_rules.py` + `views/fiscal.py` | Reglas fiscales centralizadas y cómo se prueban |
| 19 | `src/umbral/model182.py` + `docs/modelo-182.md` | Formatos oficiales y validación antes de exportar |

Consejo: en cada paso, ejecuta los tests del archivo relacionado, cambia algo pequeño a propósito para ver qué test falla y deshaz el cambio.

---

## 12. Funcionalidades ampliadas

### Certificado anual (`views/annual.py`)

1. `annual.index` muestra los desplegables (`repository.donor_options`, `donation_years`) y los certificados emitidos (`list_annual_certificates`). Al elegir, redirige a `annual.show`.
2. `annual.show(donor_id, year)` obtiene `repository.donations_for_year`. Si no hay donaciones, lo explica; si no hay certificado, ofrece emitirlo.
3. `annual.issue` (POST) llama a `repository.issue_annual_certificate`, que asigna `UMB-AN-AAAA-NNNN` dentro de una transacción y guarda `total_cents` y `donation_count`.
4. `certificates.build_annual_certificate` reutiliza las piezas del individual (`_common`, `_art16`, `_irrevocable`, `_donor_identity`) y añade el desglose `breakdown`.
5. Las dos vistas pintan el documento con el mismo parcial: `templates/certificates/_document.html`.
6. Si después de emitirlo cambian las donaciones del año, `annual.show` compara con lo guardado y muestra un aviso.

### Donaciones periódicas (`recurring.py` + `views/recurring.py`)

```mermaid
stateDiagram-v2
    [*] --> activa: recurring.create
    activa --> pausada: pausar
    pausada --> activa: reactivar
    activa --> cancelada: cancelar
    pausada --> cancelada: cancelar
    cancelada --> [*]
```

```mermaid
flowchart LR
    P[recurring_donations<br>plan programado] -->|pending_occurrences<br>fechas vencidas sin donación| Q[Cuotas pendientes<br>de confirmar]
    Q -->|POST /cuotas<br>confirm_occurrence| R[repository.register_occurrence]
    R -->|INSERT con recurring_id<br>y occurrence_date| D[(donations)]
    R -.->|IntegrityError: ya registrada| X[Aviso, sin duplicar]
```

- `add_months` mantiene el día del mes y, si no existe, usa el último (31 de enero → 28 o 29 de febrero).
- `pending_occurrences` solo devuelve cuotas de recurrencias **activas** y omite las ya registradas.
- `transition` decide los cambios de estado permitidos; `cancelada` es definitivo.
- La confirmación pide la fecha de recepción (no futura). Programar una recurrencia no crea ninguna donación.

### Simulador fiscal (`tax_rules.py` + `views/fiscal.py`)

- `simulate(regime, year, donation_cents, recurrent, limit_base_cents)` devuelve un `Simulation` con la base aplicable, las líneas por tramo (concepto, base, porcentaje, deducción), la deducción total, el coste efectivo y las notas legales.
- Todas las cifras legales son constantes al principio de `tax_rules.py`, con su artículo. Ejercicios fuera de `SUPPORTED_YEARS` lanzan `UnsupportedYear`.
- `percent_of` redondea al céntimo con `ROUND_HALF_UP`.
- `is_recurrent(totales_por_año, año)` implementa la condición de los arts. 19 y 20; la vista la usa para precargar desde un donante (`_prefill_from_donor`).

### Modelo 182 (`model182.py` + `views/fiscal.py`)

1. `fiscal.model_182` reúne los donantes del ejercicio (`repository.donors_with_donations_in_year`) y construye un `Record` por donante con `model182.build_record`.
2. Cada `Record` trae `errors` (bloquean la descarga) y `warnings` (revisión). `validate_declarant` revisa la entidad.
3. `fiscal.model_182_download` (POST con CSRF) solo genera el CSV si no hay errores, con `model182.csv_rows`, la primera línea `AUXILIARY_NOTICE` y `Cache-Control: no-store`.
4. Las posiciones oficiales de cada campo están documentadas en el docstring de `model182.py` y en `docs/modelo-182.md`.
