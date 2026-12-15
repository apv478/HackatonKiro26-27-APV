---
inclusion: always
---

# Marca y sistema visual

Identidad **original** de Fundación Umbral con una dirección editorial de alto contraste (inspiración: carteles y revistas con tipografía contundente). No se copian recursos, logotipos, personajes ni interfaces de terceros.

## Paleta (contrastes verificados sobre su fondo)

| Token | Valor | Uso |
|---|---|---|
| `--ink` | `#0b0b0d` | Fondo principal oscuro, texto sobre claro (17,8:1 sobre papel) |
| `--paper` | `#f6f3ee` | Fondo claro de formularios, tablas y certificados |
| `--red` | `#d7141a` | Color de marca. Texto blanco sobre rojo: 5,2:1. Rojo sobre negro: 3,8:1, **solo** texto grande o elementos no textuales |
| `--red-ink` | `#b30f14` | Rojo para texto sobre papel: 6,3:1 |
| `--yellow` | `#ffd400` | Acento. Solo con texto `--ink` encima (13,7:1) o como texto sobre negro |
| `--blue` | `#1f5bff` | Acento eléctrico. Texto blanco sobre azul: 5,3:1 |
| `--muted` | `#55524d` | Texto secundario sobre papel: 7,0:1 |
| `--muted-dark` | `#b8b4ad` | Texto secundario sobre negro: 9,5:1 |

Ratios calculados con la fórmula de luminancia relativa de WCAG 2.1.

## Tipografía (sin servicios externos)

- Titulares: `"Bebas Neue"` si está instalada, si no `"Bahnschrift SemiBold Condensed"` (Windows), `Oswald`, `Impact`, `"Arial Narrow"`. Mayúsculas, inclinación `skewX(-8deg)` solo en titulares grandes.
- Texto funcional: `Inter`, `Manrope`, `"Segoe UI"`, `system-ui`.

## Composición

- Diagonales con `clip-path`, bloques de color planos, trama de puntos sutil (opacidad ≤ 0,08).
- Esquinas rectas. Nada de tarjetas redondeadas repetidas ni gradientes morados.
- Microinteracciones ≤ 150 ms, desactivadas con `prefers-reduced-motion`.
- Formularios, tablas y certificados: limpios, fondo papel, sin decoración que dificulte la lectura.
- Iconografía: SVG propio en línea. Nunca emoji.
- El certificado fiscal es **sobrio e institucional**: blanco, negro y un filete rojo; sin diagonales.
