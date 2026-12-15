# Tareas · Gestión de donaciones y certificados

Estado: `[x]` hecho y probado · `[ ]` pendiente. Cada tarea indica la rama y los requisitos que cubre.

## Fase 0 · Especificación (`feature/kiro-specs`)

- [x] 0.1 Steering: producto, tecnología, accesibilidad, protección de datos, marca.
- [x] 0.2 Requisitos, diseño y tareas.
- [x] 0.3 Skill de certificados fiscales y hook de tests.
- [x] 0.4 `.gitignore`, `requirements.txt`, entorno virtual.

## Fase 1 · Marca (`feature/brand-identity`)

- [ ] 1.1 Logotipo SVG: horizontal, símbolo, monocromo, fondo oscuro, favicon.
- [ ] 1.2 Sistema visual CSS (tokens, tipografía, layout, formularios, tablas, impresión).
- [ ] 1.3 Fábrica Flask, plantilla base, páginas legales y de accesibilidad. _(R6, R7.1)_

## Fase 2 · Entidad y donantes (`feature/database-donors`)

- [ ] 2.1 Esquema SQLite y repositorio. _(R7.3)_
- [ ] 2.2 Validadores de NIF/NIE/CIF y texto. _(R1.2, R2.2)_
- [ ] 2.3 Ficha de la entidad. _(R1)_
- [ ] 2.4 Alta, edición, ficha y búsqueda de donantes. _(R2)_
- [ ] 2.5 CSRF y cabeceras de seguridad. _(R7.2)_

## Fase 3 · Donaciones (`feature/donations`)

- [ ] 3.1 Dinero en céntimos. _(R3.2)_
- [ ] 3.2 Registro de donaciones. _(R3.1–R3.3)_
- [ ] 3.3 Histórico filtrable y por donante. _(R3.4)_

## Fase 4 · Certificados (`feature/certificates`)

- [ ] 4.1 Composición del certificado y requisitos de emisión. _(R4.1, R1.3)_
- [ ] 4.2 Numeración correlativa. _(R4.2)_
- [ ] 4.3 Vista imprimible / PDF. _(R4.3, R4.4)_

## Fase 5 · Panel (`feature/dashboard`)

- [ ] 5.1 Indicadores calculados y donaciones recientes. _(R5)_
- [ ] 5.2 Datos sintéticos reproducibles. _(R7.4)_

## Fase 6 · Calidad (`feature/quality`)

- [ ] 6.1 Revisión de accesibilidad y responsive a 320 px. _(R6)_
- [ ] 6.2 Tests de integración completos.
- [ ] 6.3 README, checklists, arquitectura y pitch.
