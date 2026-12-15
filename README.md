<p align="center">
  <img src="src/umbral/static/brand/umbral-horizontal.svg" alt="Fundación Umbral" height="72">
</p>

# Fundación Umbral · Donaciones y certificados fiscales

> **Cambia tu historia. Abre camino.**

Aplicación web para que una ONG registre las donaciones en dinero que recibe y emita los **certificados de donativos del artículo 24 de la Ley 49/2002**, con los que las personas donantes se deducen la donación en el IRPF.

Proyecto del **Hackathon Kiro AWS × Campus Digital FP** (15 de diciembre de 2026). Fundación Umbral es una entidad **ficticia** dedicada a la inclusión social y laboral de jóvenes en situación de vulnerabilidad. **Todos los datos son sintéticos** y los certificados no tienen validez fiscal.

- Briefing original del reto: [docs/briefing.md](docs/briefing.md)
- Arquitectura: [docs/arquitectura.md](docs/arquitectura.md)
- Especificaciones Kiro: [.kiro/specs/donaciones/](.kiro/specs/donaciones/)
- Guía para entender y modificar el código: [docs/GUIA_CODIGO.md](docs/GUIA_CODIGO.md)
- Modelo 182 (alcance y limitaciones): [docs/modelo-182.md](docs/modelo-182.md)
- Guion del pitch: [docs/pitch.md](docs/pitch.md)
- Auditoría de release: [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md)

---

## Puesta en marcha

Requisitos: **Python 3.11 o superior**. No hace falta Node ni ningún servicio externo; funciona sin conexión.

```powershell
# 1. Entorno virtual e instalación (Flask y pytest)
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt

# 2. Cargar los datos sintéticos de la demo (borra la base de datos local)
.\.venv\Scripts\python run.py --seed

# 3. Arrancar
.\.venv\Scripts\python run.py
```

Abre **http://127.0.0.1:5000**.

En Linux o macOS usa `.venv/bin/python` en lugar de `.\.venv\Scripts\python`.

### Tests

```powershell
.\.venv\Scripts\python -m pytest -q
```

131 tests: validadores de NIF/NIE/CIF, importes y fechas; contenido y numeración de los certificados individual y anual; recurrencias (fechas, estados, duplicados, cancelación); reglas fiscales (tramos, límites, recurrencia, ejercicios, redondeo); exportación del modelo 182; CSRF, cabeceras, inyección SQL; panel, datos sintéticos y migración de la base de datos.

### Configuración

| Variable | Uso | Por defecto |
|---|---|---|
| `UMBRAL_SECRET_KEY` | Clave para firmar la sesión (token CSRF) | Se genera aleatoriamente al arrancar |
| `PORT` | Puerto local | `5000` |

La base de datos SQLite se crea en `instance/umbral.db` (excluida de Git). No hay contraseñas, claves ni secretos en el repositorio.

---

## Cómo se usa

1. **Entidad** · Revisa la ficha: denominación, NIF, régimen de la Ley 49/2002, condición de beneficiaria (art. 16) y quién firma. Si falta algo, la app no deja emitir certificados y explica el motivo.
2. **Donantes** · Alta de personas físicas (DNI/NIE) o jurídicas (NIF de entidad) con su domicilio fiscal. La app comprueba el carácter de control del NIF, evita duplicados y pide confirmar la información de protección de datos. Búsqueda por nombre o NIF; en el listado el NIF aparece parcialmente oculto.
3. **Donaciones** · Registra fecha, importe, forma de pago y destino. Histórico filtrable por donante y ejercicio, y en la ficha de cada donante.
4. **Certificado** · Desde una donación, pulsa **Emitir certificado**. Se asigna un número `UMB-AAAA-NNNN` y el certificado queda listo para **imprimir o guardar como PDF** desde el navegador.
5. **Certificado anual** · En **Certificados**, elige donante y ejercicio: un único certificado con el total del año en cifra y en letra y el desglose de cada donación (número `UMB-AN-AAAA-NNNN`). Avisa si las donaciones cambian después de emitirlo.
6. **Donaciones periódicas** · En **Periódicas**, programa cuotas mensuales, trimestrales, semestrales o anuales, con fin opcional, y pausa, reactiva o cancela la recurrencia. La aplicación **no cobra nada**: cada cuota vencida queda pendiente hasta que confirmas que se ha recibido, y entonces se registra como donación (nunca dos veces la misma cuota).
7. **Simulador fiscal** · En **Fiscal**, calcula la deducción orientativa en el IRPF o en el Impuesto sobre Sociedades (arts. 19 y 20 de la Ley 49/2002, ejercicios 2024 a 2026), con límites y recurrencia, y el coste efectivo de la donación. Puede precargar los datos de un donante.
8. **Modelo 182** · Desde **Fiscal**, revisa los declarados de un ejercicio, corrige los errores que se señalan y descarga una **hoja de cálculo auxiliar** con los campos del registro de declarado. No es el fichero oficial de presentación ([limitaciones](docs/modelo-182.md)).
9. **Panel** · Total recaudado, donantes, donaciones, media, actividad del año, donantes recurrentes, gráfico mensual y reparto por destino. Todas las cifras salen de la base de datos.

## Funcionalidades del reto

| Nivel | Funcionalidad | Estado |
|---|---|---|
| Núcleo | Ficha de la entidad (denominación, NIF, Ley 49/2002) | Hecho |
| Núcleo | Alta de donantes (nombre o razón social, NIF, domicilio fiscal) | Hecho, más edición y búsqueda |
| Núcleo | Registro de donaciones en dinero (fecha, importe, forma de pago) | Hecho, más destino |
| Núcleo | Certificado individual imprimible con el contenido del art. 24 | Hecho |
| Mejora | Exportación a PDF | Hecho con la impresión del navegador |
| Mejora | Histórico por donante | Hecho |
| Mejora | Certificado anual que agrupa las donaciones de un ejercicio | Hecho |
| Mejora | Donaciones periódicas | Hecho: programación y confirmación de cuotas recibidas, sin cobros |
| Desafío | Simulador de deducción en el IRPF con donantes recurrentes | Hecho, orientativo (2024–2026), también para Sociedades |
| Desafío | Exportación para el modelo 182 | Parcial: exportación **auxiliar** con validación de datos; no genera el fichero oficial ni se ha validado con la AEAT |

### Limitaciones conocidas

- Los certificados y la exportación del modelo 182 son de **demostración**: no tienen validez fiscal ni se han validado con la AEAT.
- El simulador no cubre ejercicios anteriores a 2024, deducciones autonómicas ni actividades prioritarias de mecenazgo.
- No hay usuarios ni contraseñas: la aplicación está pensada para uso local por el personal de la entidad.
- El nombre de las personas físicas se guarda en un único campo; para el modelo 182 hay que revisar el orden de apellidos y nombre.
- La impresión de los certificados se ha comprobado con la hoja de estilos de impresión, pero no en una impresora física.

---

## Desarrollo con Kiro

El proyecto se ha construido **a partir de especificaciones** (spec-driven):

| Carpeta | Contenido |
|---|---|
| [.kiro/specs/donaciones/requirements.md](.kiro/specs/donaciones/requirements.md) | Requisitos en formato EARS con identificadores (R1–R11) |
| [.kiro/specs/donaciones/design.md](.kiro/specs/donaciones/design.md) | Arquitectura, modelo de datos, validaciones, rutas y estrategia de pruebas |
| [.kiro/specs/donaciones/tasks.md](.kiro/specs/donaciones/tasks.md) | Tareas por fase y rama, con el requisito que cubre cada una |
| [.kiro/steering/](.kiro/steering/) | Reglas permanentes: producto, tecnología, accesibilidad, protección de datos y marca |
| [.kiro/skills/certificado-ley-49-2002/](.kiro/skills/certificado-ley-49-2002/SKILL.md) | Skill con las reglas legales del certificado y su lista de revisión |
| [.kiro/hooks/](.kiro/hooks/) | Hooks: ejecutar los tests al guardar Python y revisar la accesibilidad al guardar plantillas |

Trazabilidad: las tareas indican qué requisito cubren, las vistas y módulos lo citan en su cabecera (por ejemplo, `views/certificates.py` → R4) y los tests del certificado comprueban uno a uno los apartados del art. 24.

Git: una rama por bloque funcional (`feature/kiro-specs`, `feature/brand-identity`, `feature/database-donors`, `feature/donations`, `feature/certificates`, `feature/dashboard`, `feature/quality`, `maintenance/code-cleanup`, `docs/markdown-review`, `docs/code-guide`, `feature/annual-certificates`, `feature/recurring-donations`, `feature/irpf-simulator`, `feature/model-182-export`, `maintenance/integration-quality`), integradas en `main` solo con los tests en verde.

---

## Lista de comprobación de accesibilidad (WCAG 2.1 AA)

Detalle y método de verificación en [docs/checklist-accesibilidad.md](docs/checklist-accesibilidad.md).

- [x] Idioma de la página (`lang="es"`) y título único por página
- [x] Un solo `h1` por página y encabezados sin saltos
- [x] Uso completo con teclado, foco visible (contorno de 3 px) y enlace «Saltar al contenido»
- [x] Contraste mínimo 4,5:1 (verificado con un script en todas las pantallas)
- [x] Etiquetas visibles en todos los campos y obligatorios indicados con texto
- [x] Errores con resumen enfocado, enlaces a cada campo, `aria-invalid` y `aria-describedby`
- [x] Texto alternativo en imágenes; iconos SVG decorativos ocultos a lectores de pantalla
- [x] Tablas con `caption` y `th scope`; gráfico con tabla de datos alternativa
- [x] `prefers-reduced-motion` y modo de alto contraste de Windows (`forced-colors`)
- [x] Mensajes de estado en regiones `role="status"` / `role="alert"`

## Lista de comprobación de diseño responsive

- [x] Sin desplazamiento horizontal a 320 px (comprobado en todas las pantallas: `scrollWidth = 320`)
- [x] Navegación en rejilla de 2 columnas en móvil, sin menú oculto
- [x] Tablas que se convierten en fichas apiladas en pantallas pequeñas
- [x] Botones y enlaces de al menos 44 × 44 px
- [x] Ampliación al 200 % (en un escritorio de 1280 px equivale a 640 px de ancho, cubierto por la prueba a 320 px)
- [x] Certificado ajustado a A4 al imprimir, sin navegación

## Protección de datos

Detalle en [docs/checklist-privacidad.md](docs/checklist-privacidad.md).

- [x] Solo datos sintéticos ([data/datos_sinteticos.json](data/datos_sinteticos.json))
- [x] Minimización: solo los datos que exige el certificado
- [x] Aviso legal, política de privacidad y accesibilidad enlazados en todas las páginas
- [x] Información básica y casilla de consentimiento **sin marcar** en el alta de donantes
- [x] NIF parcialmente oculto en los listados
- [x] Protección CSRF, validación en servidor, consultas parametrizadas y cabeceras de seguridad (CSP, `nosniff`, `X-Frame-Options`)

---

## Estructura

```
.kiro/                 especificaciones, steering, skill y hooks de Kiro
data/                  datos sintéticos de la demo
docs/                  briefing, arquitectura, checklists y pitch
src/umbral/            aplicación Flask
  certificates.py      composición de los certificados individual y anual (art. 24)
  recurring.py         reglas de las donaciones periódicas
  tax_rules.py         reglas fiscales (arts. 19 y 20 de la Ley 49/2002)
  model182.py          exportación auxiliar del modelo 182
  validators.py        NIF/NIE/CIF, importes, fechas
  repository.py        consultas SQL parametrizadas
  security.py          CSRF y cabeceras
  views/               rutas por bloque
  templates/           Jinja2
  static/brand/        logotipo SVG (horizontal, símbolo, mono, oscuro, favicon)
tests/                 pytest
run.py                 arranque y carga de datos
```

## Créditos y licencias

- Marca, logotipo e interfaz de Fundación Umbral: originales, creados para este proyecto.
- Tipografías: se usan fuentes del sistema (Bahnschrift en Windows; si están instaladas, Bebas Neue e Inter, ambas con licencia SIL OFL). No se cargan desde servicios externos.
- Logotipos de AWS, Campus Digital FP y Apser: de sus titulares, usados solo para identificar el hackathon.
