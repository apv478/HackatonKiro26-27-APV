---
inclusion: always
---

# Protección de datos (RGPD, LOPDGDD y LSSI)

- **Solo datos sintéticos.** NIF ficticios generados para la demo; ninguna persona ni NIF reales.
- **Minimización:** del donante solo se guarda lo que exige el certificado (nombre o razón social, NIF y domicilio fiscal). Nada de teléfono, correo o fecha de nacimiento.
- **Aviso legal** y **política de privacidad** enlazados en el pie de todas las páginas, marcados como textos orientativos de demostración.
- Formularios que recogen datos personales: **información básica** sobre el tratamiento (responsable, finalidad, base jurídica, derechos) y **casilla de consentimiento sin marcar** cuando corresponda.
- En los listados el NIF se muestra **parcialmente oculto** (`****5678Z`); completo solo en la ficha y en el certificado.
- Protección CSRF en todos los formularios y cabeceras de seguridad (`Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`).
- Ningún secreto, contraseña o clave en el repositorio.
