# Checklist de accesibilidad y responsive

Regla de proyecto: [.kiro/steering/accesibilidad.md](../.kiro/steering/accesibilidad.md). Comprobado el 15/12/2026, también en las pantallas de certificados anuales, donaciones periódicas, simulador y modelo 182 (contraste, un solo `h1` y sin scroll horizontal a 320 px).

| # | Criterio (WCAG 2.1) | Cómo se cumple | Verificación |
|---|---|---|---|
| 1 | 3.1.1 Idioma | `<html lang="es">` en `base.html` | Test `test_pages.py` |
| 2 | 2.4.2 Título de página | `<title>` propio por pantalla | Revisión manual |
| 3 | 1.3.1 / 2.4.6 Encabezados | Un `h1` por página, `h2` por sección | Test (un solo `h1`) y revisión manual |
| 4 | 2.4.1 Evitar bloques | Enlace «Saltar al contenido» y landmarks `header`, `nav`, `main`, `footer` | Test + teclado |
| 5 | 2.1.1 Teclado | Solo elementos nativos (`a`, `button`, `input`, `select`, `details`) | Recorrido con Tab |
| 6 | 2.4.7 Foco visible | `:focus-visible` con contorno de 3 px azul (amarillo en fondos oscuros) | Captura con teclado |
| 7 | 1.4.3 Contraste | Paleta con ratios calculados (ver steering de marca) | Script de contraste en el navegador: 0 fallos en panel, donantes, donaciones, certificado y entidad |
| 8 | 3.3.2 Etiquetas | `<label for>` visible en todos los campos; «(obligatorio)» en texto | Revisión manual (el hook `revisar-accesibilidad` de Kiro lo comprueba al guardar plantillas) |
| 9 | 3.3.1 / 3.3.3 Errores | Resumen con `role="alert"` que recibe el foco, enlaces a cada campo, mensaje junto al campo, `aria-invalid`, `aria-describedby` | Test `test_donors.py` + prueba manual |
| 10 | 1.1.1 Texto alternativo | `alt` en logotipos; iconos SVG con `aria-hidden` | Revisión |
| 11 | 1.3.1 Tablas | `caption`, `th scope`; gráfico con tabla de datos en `details` | Revisión |
| 12 | 4.1.3 Mensajes de estado | Avisos flash en `role="status"` | Revisión |
| 13 | 1.4.10 Reflow | Sin scroll horizontal a 320 px | `scrollWidth = 320` en todas las pantallas |
| 14 | 2.5.5 Tamaño del objetivo | Botones de 48 px y enlaces de navegación de 44 px | CSS |
| 15 | 2.3.3 Movimiento | `prefers-reduced-motion` anula transiciones | CSS |
| 16 | Alto contraste | `forced-colors: active` quita recortes y añade bordes | CSS |

## Pendiente o no verificado

- Prueba completa con lector de pantalla (NVDA/JAWS).
- Lectura en voz alta y modo de lectura fácil (extras del reto).
