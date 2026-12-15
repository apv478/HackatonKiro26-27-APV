# Checklist de release · Fundación Umbral

Auditoría final antes de publicar el repositorio del Hackathon Kiro AWS × Campus Digital FP. Fecha: 15/12/2026. Rama auditada: `main`.

## Estado general

**Apto para publicar**, con las limitaciones documentadas más abajo. No se han añadido funcionalidades. Durante la auditoría se corrigieron dos problemas menores (un error visual en el certificado anual y dos textos imprecisos); los detalles están en «Problemas encontrados».

| Área | Resultado |
|---|---|
| Tests automáticos | 133 superados (131 previos y 2 de regresión de esta auditoría) |
| Compilación de Python (`compileall`) | Correcta |
| Instalación desde cero siguiendo el README | Correcta (clon limpio, `venv`, `pip install`, `--seed`, tests) |
| Recorridos funcionales | 10 de 10 correctos (26 comprobaciones) |
| Secretos y datos reales | No se han encontrado |
| Push a GitHub | **No realizado** |

## Estado de Git

| Comprobación | Resultado |
|---|---|
| Rama actual / árbol de trabajo | `main`, limpio tras integrar esta auditoría |
| Commits pendientes respecto a `origin/main` | 15 commits de trabajo + 15 merges antes de la auditoría (30). La auditoría añade 1 commit y 1 merge |
| Todas las ramas locales integradas en `main` | Sí (`git merge-base --is-ancestor`) |
| Autor y committer | Siempre `Alejillo <apedrazav@campusdigitalfp.com>` |
| Coautorías o menciones a IA en los mensajes | Ninguna |
| Identidad Git | Sin cambios (local y global: Alejillo) |
| `origin/main` remoto | Sin cambios (`8b24730`) |
| Historial | No se ha reescrito |

Aviso de privacidad: al publicar, el correo del autor (`apedrazav@campusdigitalfp.com`) quedará visible en los metadatos de los commits. Es la identidad que eligió la persona autora.

## Seguridad y privacidad

| Comprobación | Resultado |
|---|---|
| Archivos versionados | 94 antes de la auditoría (código, plantillas, estáticos, tests, docs, `.kiro/`, datos sintéticos, logotipos) |
| Base de datos local (`instance/umbral.db`) | Ignorada, no versionada |
| `.venv/`, `__pycache__/`, `.pytest_cache/`, `.claude/` | Ignorados, no versionados |
| Patrones de secretos (claves de API, tokens de GitHub/AWS/OpenAI, contraseñas, claves privadas) | Ninguno encontrado |
| `SECRET_KEY` | Variable de entorno `UMBRAL_SECRET_KEY` o aleatoria al arrancar; los tests usan `"test"` |
| Correos o teléfonos en archivos versionados | Ninguno |
| Datos personales | Solo sintéticos: NIF generados en rangos de prueba (`99xxxxxx`, `Z99`, `Y99`, `B99`, `G99`) |
| Modo depuración | Desactivado (`debug=False`), servidor solo en `127.0.0.1` |
| CSRF | Todas las rutas `POST`, incluidas las nuevas, devuelven 400 sin token (tests) |
| Cabeceras | CSP sin estilos ni scripts en línea (comprobado: bloquea un `<style>` inyectado), `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy` |
| Exportación del modelo 182 | Vista previa con NIF ocultos; descarga por `POST` con CSRF y `Cache-Control: no-store` |

## Recorridos funcionales

Ejecutados de principio a fin con el cliente de pruebas de Flask sobre una base de datos temporal, más revisión manual en el navegador.

| # | Recorrido | Resultado |
|---|---|---|
| 0 | Estados vacíos: panel, donación sin donantes, certificados anuales, periódicas, modelo 182 | Correcto |
| 1 | Crear un donante (con errores → 422 y resumen; válido → alta) | Correcto |
| 2 | Registrar una donación (fecha futura rechazada) | Correcto |
| 3 | Consultar el histórico filtrado por donante y ejercicio | Correcto |
| 4 | Emitir certificado individual (consultar no emite; reemitir no renumera; contenido del art. 24) | Correcto |
| 5 | Emitir certificado anual (solo el ejercicio elegido; ejercicio sin donaciones) | Correcto; además se corrigió el ancho de las columnas del desglose |
| 6 | Crear una donación periódica (no crea donaciones) | Correcto |
| 7 | Confirmar una cuota vencida | Correcto |
| 8 | Sin duplicados (misma cuota dos veces; recurrencia cancelada) | Correcto |
| 9 | Simulador fiscal: IRPF 400 € → 260 € de deducción y 140 € de coste; Sociedades recurrente 1.000 € → 500 €; 2023 rechazado | Correcto |
| 10 | Modelo 182: vista previa con NIF ocultos y CSV auxiliar (nombre, primera línea e importe `0000000041550`) | Correcto |
| — | `POST` sin CSRF → 400; donante inexistente → 404 | Correcto |

## Auditoría fiscal

Fuentes: texto consolidado de la Ley 49/2002 (BOE-A-2002-25039, redacción del RDL 6/2023), texto consolidado de la Ley 35/2006 del IRPF (BOE-A-2006-20764, arts. 68.3 y 69.1) y diseño de registro del modelo 182 de 2025 (AEAT).

| Regla | Implementación (`tax_rules.py`, `model182.py`) | Fuente | Estado |
|---|---|---|---|
| IRPF: 80 % de los primeros 250 € | `IRPF_FIRST_RATE`, `IRPF_FIRST_TRANCHE_CENTS` | Ley 49/2002, art. 19.1 | Conforme |
| IRPF: 40 % del resto; 45 % con recurrencia | `IRPF_REST_RATE`, `IRPF_REST_RATE_RECURRENT` | Art. 19.1 | Conforme |
| Recurrencia: dos ejercicios anteriores, misma entidad, importe de cada año ≥ al del anterior | `is_recurrent` | Arts. 19.1 y 20.1; campo 132 del modelo 182 | Conforme |
| IRPF: límite del 10 % de la base liquidable | `IRPF_LIMIT_PCT` | Ley 35/2006, art. 69.1, para la deducción por donativos del art. 68.3 | Conforme; **nota corregida** (decía que se compartía con «otras deducciones de ese artículo»; el límite es propio de los donativos) |
| IRPF: el exceso no se aplica en ejercicios siguientes | Nota del simulador | Ni el art. 19 de la Ley 49/2002 ni los arts. 68.3 y 69 de la Ley 35/2006 lo prevén | Conforme; la nota ahora cita los artículos |
| Sociedades: 40 %; 50 % con recurrencia | `IS_RATE`, `IS_RATE_RECURRENT` | Art. 20.1 | Conforme |
| Sociedades: límite del 15 % de la base imponible y 10 años para aplicar el exceso | `IS_LIMIT_PCT`, `IS_CARRY_FORWARD_YEARS` | Art. 20.1 y 20.2 | Conforme |
| Actividades prioritarias (+5 puntos) | No modelado; se avisa en el simulador | Art. 22 | Limitación documentada |
| Ejercicios admitidos | 2024, 2025 y 2026; los anteriores se rechazan | Redacción en vigor desde el 01/01/2024 | Conforme |
| Redondeo | Al céntimo, mitad hacia arriba (`percent_of`) | La ley no lo fija: es una decisión del simulador, documentada | Conforme |
| Contenido del certificado (art. 24 a, b, c, e, f) | `build_certificate`, `build_annual_certificate` | Ley 49/2002, art. 24 | Conforme (tests apartado por apartado) |
| Modelo 182, tipo 2, clave A: NIF, nombre, provincia, %, importe de 13 dígitos, naturaleza, recurrencia | `model182.build_record` | Diseño de registro de 2025 | Conforme para los campos calculados |
| % del modelo 182 para personas físicas con base ≤ 250 € | Se consigna 80 % con aviso | Diseño de registro, posiciones 79-83 (redacción ambigua) | Interpretación señalada como «a confirmar» |

**Presentación de la exportación del modelo 182.** Ninguna pantalla ni documento la presenta como fichero oficial. Lo indican así:
- el nombre del archivo, `modelo182_AUXILIAR_AAAA.csv`;
- su primera línea («NO ES EL FICHERO OFICIAL DE PRESENTACION NI HA SIDO VALIDADA POR LA AEAT»);
- el bloque «Exportación auxiliar, no oficial» de la pantalla;
- el README, `docs/modelo-182.md` y el requisito R11.4.

Se corrigieron dos frases («exportación auxiliar validada», en el README y el pitch) que podían leerse como una validación de la AEAT.

## Accesibilidad y responsive

| Comprobación | Método | Resultado |
|---|---|---|
| Sin desplazamiento horizontal a 320 px | `scrollWidth` en el navegador, en todas las pantallas principales y nuevas y en ambos certificados | Correcto |
| Contraste de texto ≥ 4,5:1 (3:1 en texto grande) | Script de contraste sobre los estilos calculados | Sin fallos (no evalúa fondos de pseudoelementos; la cuña roja se comprobó con la paleta: 5,2:1) |
| Un solo `h1` por página | Script y tests | Correcto |
| Teclado | Orden de tabulación: primer elemento «Saltar al contenido»; 19 elementos enfocables con nombre accesible en el formulario de donación; sin `tabindex` positivos; regla `:focus-visible` con contorno | Correcto |
| Formularios y errores | Envío con errores: resumen con foco, enlaces a cada campo, `aria-invalid` | Correcto |
| Impresión de certificados | Reglas `@media print` activadas por CSSOM en el navegador: ocultan cabecera, pie, banda DEMO y la parte `no-print` | Correcto en simulación |

**No verificado** (requiere a una persona o hardware):
- Prueba con lector de pantalla (NVDA, JAWS u otro).
- Impresión en una impresora física y el PDF real del diálogo de impresión.
- Número de páginas del certificado al imprimir. En la simulación, el certificado anual puede ocupar más de una hoja A4.
- Renderizado de los diagramas Mermaid. Se revisó la sintaxis a mano, sin renderizarlos; GitHub los mostrará al publicar.
- Ampliación real al 200 % (se deduce de la prueba a 320 px).

## Documentación

| Comprobación | Resultado |
|---|---|
| README: instalación y arranque desde cero | Verificado con un clon limpio |
| `GUIA_CODIGO.md` frente al código | Todos los nombres citados existen (script); 17 rutas documentadas |
| Enlaces internos de los 18 Markdown | Ninguno roto |
| Diagramas Mermaid (6) | Tipos válidos (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`); sintaxis revisada a mano |
| Requisitos de Kiro frente a funcionalidades | R1–R11 implementados; tareas pendientes: 6.4 (NVDA) y D3 (fichero oficial del modelo 182) |
| Limitaciones conocidas | README, `docs/modelo-182.md` y este documento |
| Pitch | Sin funcionalidades experimentales presentadas como resultados; el simulador se presenta como orientativo |
| Briefing original | Sin cambios de contenido (solo se movió a `docs/briefing.md` en una fase anterior) |

## Limitaciones

- Certificados y exportación del modelo 182 de **demostración**: sin validez fiscal ni validación de la AEAT.
- Modelo 182: no genera el registro de tipo 1 ni el formato de longitud fija; no cubre las claves B a G, donaciones en especie, revocaciones, menores ni no residentes.
- Simulador: ejercicios 2024–2026; sin deducciones autonómicas ni actividades prioritarias; el límite del IRPF solo considera la donación introducida.
- Sin usuarios ni contraseñas: uso local por el personal de la entidad.
- El nombre de las personas físicas se guarda en un único campo; hay que revisar el orden de apellidos y nombre para el modelo 182.
- Las fuentes tipográficas dependen del sistema (Bahnschrift en Windows); en otros sistemas se usa otra fuente condensada.

## Problemas encontrados y corregidos

| # | Problema | Corrección | Test |
|---|---|---|---|
| 1 | Desglose del certificado anual: la regla `.cert-table th { width: 40% }` se aplicaba a las 4 cabeceras de columna. La columna «Destino» quedaba en 45 px y la tabla ocupaba 1.555 px con dos filas | El 40 % se limita a `th[scope="row"]`; se da estilo propio al título de la tabla. La tabla pasa a 300 px | `test_breakdown_column_headers_are_not_forced_to_40_percent` |
| 2 | Nota del simulador sobre el límite del IRPF imprecisa | Redactada según los arts. 68.3 y 69.1 de la Ley 35/2006 verificados en el BOE. No cambia ningún cálculo | `test_irpf_limit_notes_cite_verified_articles` |
| 3 | «Exportación auxiliar validada» en el README y el pitch podía entenderse como validada por la AEAT | Redacción aclarada | — |

## Recomendación final

**Se puede publicar.** `main` es estable: 133 tests en verde, instalación reproducible, sin secretos ni datos reales, y con las limitaciones documentadas. Antes del pitch conviene:
1. imprimir o guardar en PDF un certificado individual y uno anual, y revisar el resultado;
2. recorrer la aplicación con un lector de pantalla si hay tiempo;
3. hacer el `push` cuando lo autorice la persona responsable. Este informe no lo realiza.
