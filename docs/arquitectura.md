# Arquitectura

Aplicación Flask monolítica con renderizado en servidor. Diseño detallado en [.kiro/specs/donaciones/design.md](../.kiro/specs/donaciones/design.md).

```
Navegador ──HTTP──▶ security.py (CSRF + cabeceras)
                        │
                        ▼
                    views/ (blueprints)          presentación
                    ├─ dashboard   /             R5
                    ├─ entity      /entidad      R1
                    ├─ donors      /donantes     R2
                    ├─ donations   /donaciones   R3
                    ├─ certificates /donaciones/<id>/certificado  R4
                    ├─ annual      /certificados-anuales  R8
                    ├─ recurring   /donaciones-periodicas R9
                    ├─ fiscal      /fiscal/simulador, /fiscal/modelo-182  R10, R11
                    └─ pages       textos legales R7.1
                        │
        ┌───────────────┼──────────────────┐
        ▼               ▼                  ▼
  validators.py   certificates.py      money.py / dates.py
  (entradas)      (textos art. 24)     (céntimos ⇄ €, fechas)
                  recurring.py         tax_rules.py ─▶ model182.py
                  (cuotas, estados)    (arts. 19 y 20)  (registro tipo 2)
        │               │
        └──────┬────────┘
               ▼
         repository.py  ── SQL parametrizado
               ▼
         db.py ── SQLite (instance/umbral.db)
```

## Decisiones

| Decisión | Motivo |
|---|---|
| Flask + Jinja2, sin framework de JavaScript | Python ya estaba instalado y Node no; formularios HTML nativos son la base más accesible; menos dependencias (solo Flask y pytest). |
| SQLite | Viene con Python, un solo archivo, suficiente para una ONG pequeña. |
| Importes en céntimos (`int`) | Evita errores de redondeo de `float`; la conversión desde texto usa `Decimal`. |
| Certificado como diccionario de textos | `certificates.py` no sabe nada de HTML: se prueba de forma unitaria y la plantilla solo pinta. |
| Emisión por `POST` | Consultar un certificado no crea números por accidente; la numeración es correlativa por ejercicio y estable. |
| PDF con la impresión del navegador | Cumple la mejora «exportación a PDF» sin dependencias nativas. |
| CSRF propio | Unas pocas líneas en lugar de Flask-WTF; comparación en tiempo constante (`hmac.compare_digest`). |
| Reglas fiscales en `tax_rules.py` | Una sola fuente, con referencia legal, para el simulador y el modelo 182; ejercicios no verificados se rechazan. |
| Cuotas periódicas confirmadas a mano | La aplicación no cobra: una cuota solo es donación cuando consta recibida; índice único contra duplicados. |
| Modelo 182 auxiliar | El fichero oficial necesita datos que asigna la AEAT y validación externa; se entrega un CSV identificado como auxiliar. |
| CSP `default-src 'self'` | Sin recursos de terceros ni estilos o scripts en línea. |

## Modelo de datos

```
entity (1 fila)            donors                    donations                  certificates
─────────────              ──────                    ─────────                  ────────────
name                       id                        id                         id
nif (CIF)                  kind fisica|juridica      donor_id → donors.id       donation_id → donations.id (único)
address, postal_code…      name                      date (ISO)                 number UMB-AAAA-NNNN (único)
law_49_2002                nif (único)               amount_cents > 0           year, seq (únicos juntos)
beneficiary_art16          address, postal_code…     payment_method             issued_at
signer_name, signer_role                             purpose
```

Ampliaciones (detalle en `.kiro/specs/donaciones/design.md`):

```
annual_certificates   donor_id → donors.id · UNIQUE(donor_id, year) · número UMB-AN-AAAA-NNNN
recurring_donations   donor_id → donors.id · frequency · start_date / end_date · status
donations             + recurring_id → recurring_donations.id, occurrence_date (único por recurrencia)
```
