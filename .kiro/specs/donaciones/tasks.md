# Tareas · Gestión de donaciones y certificados

Estado: `[x]` hecho y probado · `[ ]` pendiente. Cada tarea indica la rama y los requisitos que cubre.

## Fase 0 · Especificación (`feature/kiro-specs`)

- [x] 0.1 Steering: producto, tecnología, accesibilidad, protección de datos, marca.
- [x] 0.2 Requisitos, diseño y tareas.
- [x] 0.3 Skill de certificados fiscales y hooks (tests y accesibilidad).
- [x] 0.4 `.gitignore`, `requirements.txt`, entorno virtual.

## Fase 1 · Marca (`feature/brand-identity`)

- [x] 1.1 Logotipo SVG: horizontal, símbolo, monocromo, fondo oscuro, favicon.
- [x] 1.2 Sistema visual CSS (tokens, tipografía, layout, formularios, tablas, impresión).
- [x] 1.3 Fábrica Flask, plantilla base, páginas legales y de accesibilidad. _(R6, R7.1)_

## Fase 2 · Entidad y donantes (`feature/database-donors`)

- [x] 2.1 Esquema SQLite y repositorio. _(R7.3)_
- [x] 2.2 Validadores de NIF/NIE/CIF y texto. _(R1.2, R2.2)_
- [x] 2.3 Ficha de la entidad. _(R1)_
- [x] 2.4 Alta, edición, ficha y búsqueda de donantes. _(R2)_
- [x] 2.5 CSRF y cabeceras de seguridad. _(R7.2)_

## Fase 3 · Donaciones (`feature/donations`)

- [x] 3.1 Dinero en céntimos. _(R3.2)_
- [x] 3.2 Registro de donaciones. _(R3.1–R3.3)_
- [x] 3.3 Histórico filtrable y por donante. _(R3.4)_

## Fase 4 · Certificados (`feature/certificates`)

- [x] 4.1 Composición del certificado y requisitos de emisión. _(R4.1, R1.3)_
- [x] 4.2 Numeración correlativa, emisión por POST. _(R4.2)_
- [x] 4.3 Vista imprimible / PDF. _(R4.3, R4.4)_

## Fase 5 · Panel (`feature/dashboard`)

- [x] 5.1 Indicadores calculados, donaciones recientes, gráfico mensual con tabla alternativa. _(R5)_
- [x] 5.2 Datos sintéticos reproducibles. _(R7.4)_

## Fase 6 · Calidad (`feature/quality`)

- [x] 6.1 Revisión de contraste (script) y responsive a 320 px en todas las pantallas. _(R6)_
- [x] 6.2 Tests de integración: 74 en verde al cerrar la fase 6 (131 tras las ampliaciones).
- [x] 6.3 README, checklists y arquitectura; guion del pitch como documento interno, no publicado.
- [ ] 6.4 Prueba con lector de pantalla (NVDA).

## Mejoras pendientes (fuera del núcleo)

- [x] M1 Certificado anual por ejercicio (`feature/annual-certificates`). _(R8)_
- [x] M2 Donaciones periódicas: planes, estados y confirmación de cuotas sin duplicados (`feature/recurring-donations`). _(R9)_
- [x] D1 Simulador orientativo IRPF / Sociedades con recurrencia y límites (`feature/irpf-simulator`). _(R10)_
- [x] D2 Exportación auxiliar del modelo 182 con validación (`feature/model-182-export`). _(R11)_
- [ ] D3 Fichero oficial del modelo 182 (registros de tipo 1 y 2 de longitud fija, validado con la AEAT).

## Fase 7 · Mantenimiento y ampliaciones

- [x] 7.1 Limpieza de código: duplicados, código muerto, lógica fuera de plantillas (`maintenance/code-cleanup`).
- [x] 7.2 Revisión de Markdown y coherencia documentación–código (`docs/markdown-review`).
- [x] 7.3 Guía de aprendizaje del código (`docs/code-guide`; documento de uso interno, no publicado).
- [x] 7.4 Integración: contraste y 320 px en pantallas nuevas, README, arquitectura, guía y specs actualizados (`maintenance/integration-quality`).
