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
                    └─ pages       textos legales R7.1
                        │
        ┌───────────────┼──────────────────┐
        ▼               ▼                  ▼
  validators.py   certificates.py      money.py / dates.py
  (entradas)      (textos art. 24)     (céntimos ⇄ €, fechas)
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
