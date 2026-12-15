---
name: certificado-ley-49-2002
description: Reglas para generar o revisar certificados de donativos según el artículo 24 de la Ley 49/2002 en la app de Fundación Umbral. Úsala al tocar certificates.py, la plantilla del certificado o sus tests.
---

# Certificado de donativos · artículo 24 de la Ley 49/2002

## Contenido obligatorio (art. 24)

La certificación expedida por la entidad beneficiaria debe contener:

1. **NIF y datos de identificación** de la persona donante y de la entidad donataria.
2. **Mención expresa** de que la entidad donataria está incluida entre las reguladas en el **artículo 16** de la Ley 49/2002.
3. **Fecha e importe** del donativo cuando es dinerario.
4. (Solo donativos no dinerarios: documento público o auténtico de la entrega. **No aplica**: la app solo registra dinero.)
5. **Destino** que la entidad dará al objeto donado en cumplimiento de su finalidad específica.
6. **Mención expresa del carácter irrevocable** de la donación, sin perjuicio de lo establecido en las normas imperativas civiles que regulan la revocación de donaciones.

## Reglas de la aplicación

- La composición vive en `src/umbral/certificates.py` (`build_certificate`). La plantilla solo pinta lo que devuelve.
- No emitir si la entidad no está acogida a la Ley 49/2002 o no consta como beneficiaria (`missing_requirements`).
- Importe en euros con formato español (`1.234,56 €`) a partir de céntimos; nunca `float`.
- Fechas en formato largo español (`15 de diciembre de 2026`).
- Número `UMB-AAAA-NNNN`, correlativo por ejercicio de la donación, asignado una sola vez.
- Siempre visible: «Documento de demostración con datos ficticios. No tiene validez fiscal.»
- Estilo sobrio: papel blanco, texto negro, un filete rojo, logotipo monocromo. Sin diagonales ni tramas.

## Checklist de revisión

- [ ] Aparecen los NIF de donante y entidad completos (en el certificado no se ocultan).
- [ ] Aparece la frase con «artículo 16 de la Ley 49/2002».
- [ ] Aparecen fecha, importe en cifra y destino.
- [ ] Aparece «carácter irrevocable».
- [ ] Lugar, fecha de emisión, nombre y cargo de quien firma.
- [ ] Se imprime en una sola hoja A4 sin la navegación.
- [ ] Hay un test que comprueba cada punto anterior.
