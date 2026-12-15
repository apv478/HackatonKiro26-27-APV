---
inclusion: always
---

# Accesibilidad (WCAG 2.1 AA) y diseño responsive

Cada pantalla que se genere debe cumplir, sin excepción:

1. `<html lang="es">` y `<title>` único y descriptivo por página.
2. Un solo `<h1>` por página y jerarquía de encabezados sin saltos.
3. Landmarks: `header`, `nav` con `aria-label`, `main id="contenido"`, `footer`. Enlace «Saltar al contenido» como primer elemento enfocable.
4. Uso completo con teclado y **foco siempre visible** (`:focus-visible` con contorno de al menos 3 px y contraste suficiente).
5. Contraste mínimo **4,5:1** en texto normal y 3:1 en texto grande y componentes. El rojo de marca solo se usa como fondo con texto blanco en tamaños grandes o en negrita, o como acento no textual.
6. Todo campo con `<label for>` visible; campos obligatorios marcados en texto, no solo con color.
7. Errores de formulario: resumen al inicio con enlaces a cada campo, mensaje junto al campo, `aria-invalid="true"` y `aria-describedby`.
8. Imágenes con `alt`; los SVG decorativos con `aria-hidden="true"`.
9. Tablas con `<caption>`, `<th scope>`; en móvil se adaptan sin desplazamiento horizontal de la página.
10. Responsive desde **320 px**, sin scroll horizontal; objetivos táctiles de al menos 44 × 44 px.
11. `prefers-reduced-motion: reduce` desactiva transiciones y animaciones.
12. El texto inclinado o decorativo nunca transporta información que no esté también en texto plano legible.
13. Mensajes de estado (alta correcta, errores) en una región con `role="status"` o `role="alert"`.
