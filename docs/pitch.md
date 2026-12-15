# Pitch · 3 minutos

## 0:00 · El problema (30 s)

Una fundación pequeña recibe donaciones de cientos de personas. Cada enero, alguien del equipo pasa días copiando datos de una hoja de cálculo a una plantilla de Word para emitir certificados fiscales. Si se olvida una frase de la ley, el certificado no sirve y la persona donante pierde su deducción.

## 0:30 · A quién ayudamos (20 s)

A **Fundación Umbral**, una ONG ficticia que acompaña a jóvenes en situación de vulnerabilidad hacia la formación y el empleo. Cada hora que su equipo no dedica al papeleo, la dedica a esos jóvenes.

## 0:50 · La solución, en demo (80 s)

1. **Panel**: total recaudado, donantes, actividad del año. Todo calculado con datos reales de la base de datos (en la demo, ficticios).
2. **Nuevo donante**: si me equivoco en la letra del NIF, la app me lo dice en el momento. La casilla de consentimiento empieza sin marcar.
3. **Nueva donación**: 1.250,75 € por transferencia para mentoría.
4. **Emitir certificado**: un clic. Número correlativo, importe en cifra y en letra, mención del artículo 16, destino y carácter irrevocable: todo lo que pide el artículo 24 de la Ley 49/2002.
5. **Imprimir o PDF** desde el navegador.
6. **Certificado anual**: todas las donaciones del año en un documento.
7. **Simulador**: 400 € donados cuestan 140 € tras la deducción en el IRPF (orientativo).
8. Lo mismo **en el móvil**: a 320 px, sin desplazamiento horizontal.

## 2:10 · Cómo lo hemos construido (35 s)

Con **Kiro**, partiendo de especificaciones: requisitos en formato EARS, diseño y tareas. Reglas de *steering* para accesibilidad, protección de datos y marca, que se aplican en cada pantalla. Una *skill* con las reglas legales del certificado y *hooks* que ejecutan los 131 tests al guardar. Python, Flask y SQLite: funciona sin conexión y sin servicios externos.

## 2:45 · Impacto (15 s)

Lo que antes eran días de papeleo ahora son segundos por certificado, sin errores legales y accesible para cualquier persona del equipo. **Cambia tu historia. Abre camino.**

---

### Preguntas probables del jurado

- **¿El certificado es válido?** Incluye todo el contenido del art. 24, pero es una demo con datos ficticios y lo indica en el propio documento. Para uso real lo revisaría una asesoría fiscal.
- **¿Por qué no hay usuarios?** Prioridad al núcleo y a las mejoras; es el siguiente paso, junto al fichero oficial del modelo 182 (hoy se entrega una exportación auxiliar que comprueba los datos, no un fichero validado por la AEAT).
- **¿Cómo se garantiza la accesibilidad?** Regla de steering, hook que revisa cada plantilla, script de contraste y prueba a 320 px.
