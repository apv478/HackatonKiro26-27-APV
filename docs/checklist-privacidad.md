# Checklist de protección de datos y seguridad

Regla de proyecto: [.kiro/steering/proteccion-datos.md](../.kiro/steering/proteccion-datos.md).

| Requisito | Estado | Dónde |
|---|---|---|
| Datos sintéticos, sin personas ni NIF reales | Hecho | `data/datos_sinteticos.json` (NIF generados en rangos de prueba) |
| Minimización de datos | Hecho | Solo nombre, NIF y domicilio fiscal del donante |
| Aviso legal enlazado en todas las páginas | Hecho | Pie de `base.html` → `/aviso-legal` |
| Política de privacidad enlazada en todas las páginas | Hecho | `/privacidad` |
| Textos legales marcados como orientativos | Hecho | Aviso al principio de cada texto |
| Información básica en el formulario | Hecho | Alta de donante |
| Casilla de consentimiento sin marcar | Hecho | Alta de donante (obligatoria para guardar) |
| Datos ocultos parcialmente en listados | Hecho | Filtro `mask_nif` (`****0001C`) |
| Protección CSRF | Hecho | `security.py`, test sin token → 400 |
| Validación de todas las entradas en servidor | Hecho | `validators.py` |
| Consultas parametrizadas | Hecho | `repository.py`, test de inyección SQL |
| Cabeceras de seguridad | Hecho | CSP, `nosniff`, `Referrer-Policy`, `X-Frame-Options` |
| Cookie de sesión `HttpOnly` y `SameSite=Lax` | Hecho | `create_app` |
| Sin secretos en el repositorio | Hecho | `SECRET_KEY` por variable de entorno o aleatoria; `.gitignore` excluye `instance/` y `.env` |
| Exportación del modelo 182 | Hecho | NIF ocultos en la vista previa; descarga con CSRF y `Cache-Control: no-store`; aviso de guardar el archivo en lugar protegido |
| Simulador fiscal | Hecho | No guarda ningún dato introducido |
| Registro de la versión aceptada | Pendiente | Extra |
| Consulta, exportación y borrado de datos propios | Pendiente | Extra |
| Usuarios y contraseñas cifradas | Fuera de alcance | La demo no tiene inicio de sesión: uso local por el personal de la entidad |
