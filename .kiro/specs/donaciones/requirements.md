# Requisitos · Gestión de donaciones y certificados (Fundación Umbral)

Formato EARS. Cada requisito tiene un identificador que se cita en `design.md`, `tasks.md`, el código y los tests.

## R1 · Ficha de la entidad

**Historia:** Como administradora de la fundación, quiero mantener los datos de la entidad para que aparezcan en cada certificado.

1. R1.1 El sistema SHALL guardar una única ficha con denominación, NIF, domicilio, régimen fiscal (Ley 49/2002), condición de entidad beneficiaria del mecenazgo (art. 16), y nombre y cargo de la persona que firma los certificados.
2. R1.2 WHEN se guarda la ficha THEN el sistema SHALL validar el NIF de entidad (CIF con dígito o letra de control correcto).
3. R1.3 IF la entidad no está acogida a la Ley 49/2002 o no consta como beneficiaria THEN el sistema SHALL impedir la emisión de certificados y explicar el motivo.

## R2 · Donantes

**Historia:** Como administradora, quiero dar de alta, editar, consultar y buscar donantes.

1. R2.1 El sistema SHALL registrar tipo (persona física o jurídica), nombre y apellidos o razón social, NIF/NIE/CIF y domicilio fiscal (dirección, código postal, municipio y provincia).
2. R2.2 WHEN se envía el formulario THEN el sistema SHALL validar el formato y el carácter de control del NIF, el código postal (5 dígitos) y los campos obligatorios, y mostrar los errores junto a cada campo.
3. R2.3 IF el NIF ya existe THEN el sistema SHALL rechazar el alta indicando que el donante ya está registrado.
4. R2.4 El sistema SHALL permitir buscar por nombre o NIF y mostrar el NIF parcialmente oculto en el listado.
5. R2.5 El formulario de alta SHALL incluir información básica de protección de datos y una casilla de confirmación sin marcar que debe marcarse para guardar.

## R3 · Donaciones en dinero

**Historia:** Como administradora, quiero registrar cada donación para tener un histórico y emitir el certificado.

1. R3.1 El sistema SHALL registrar donante, fecha, importe, forma de pago (transferencia, domiciliación, tarjeta, bizum, efectivo) y destino de la donación.
2. R3.2 El importe SHALL ser mayor que 0 y como máximo 1.000.000,00 €, con dos decimales como máximo, y se SHALL almacenar en céntimos enteros.
3. R3.3 La fecha SHALL ser válida y no posterior al día actual.
4. R3.4 El sistema SHALL mostrar el histórico de donaciones filtrable por donante y por ejercicio, y el histórico de cada donante en su ficha.

## R4 · Certificado individual (art. 24 Ley 49/2002)

**Historia:** Como persona donante, quiero un certificado para deducirme la donación en el IRPF.

1. R4.1 WHEN se solicita el certificado de una donación THEN el sistema SHALL generar un documento con:
   a) NIF y datos de identificación del donante y de la entidad;
   b) mención expresa de que la entidad está incluida entre las reguladas en el artículo 16 de la Ley 49/2002;
   c) fecha e importe de la donación;
   d) destino que la entidad dará a la donación;
   e) mención expresa del carácter irrevocable de la donación.
2. R4.2 El certificado SHALL tener número correlativo por ejercicio (`UMB-AAAA-NNNN`) y fecha de emisión, y la reimpresión SHALL conservar el número.
3. R4.3 El certificado SHALL tener una versión imprimible y poder guardarse como PDF desde el navegador.
4. R4.4 El certificado SHALL indicar visiblemente que es un documento de demostración con datos ficticios.

## R5 · Panel de inicio

1. R5.1 El panel SHALL mostrar el total recaudado, el número de donantes, el número de donaciones, el importe medio y las donaciones recientes, todo calculado desde la base de datos.
2. R5.2 IF no hay datos THEN el panel SHALL mostrar un estado vacío con accesos para crear el primer donante.
3. R5.3 El panel SHALL ofrecer accesos rápidos a: nuevo donante, nueva donación y ficha de la entidad.

## R6 · Accesibilidad y responsive

1. R6.1 Todas las páginas SHALL cumplir los mínimos de `.kiro/steering/accesibilidad.md` (WCAG 2.1 AA del reto).
2. R6.2 Todas las páginas SHALL verse sin desplazamiento horizontal desde 320 px.

## R7 · Protección de datos y seguridad

1. R7.1 Aviso legal y política de privacidad SHALL estar enlazados en todas las páginas.
2. R7.2 Todo formulario POST SHALL rechazar peticiones sin token CSRF válido (HTTP 400).
3. R7.3 Todas las consultas SHALL ser parametrizadas.
4. R7.4 La demo SHALL cargarse con datos sintéticos reproducibles (`python run.py --seed`, a partir de `data/datos_sinteticos.json`), validados con las mismas reglas que la interfaz.

## R8 · Certificado anual

**Historia:** Como administradora, quiero emitir un único certificado con todas las donaciones de un donante en un ejercicio.

1. R8.1 WHEN se eligen un donante y un ejercicio THEN el sistema SHALL recuperar todas sus donaciones en dinero de ese ejercicio y mostrar el total.
2. R8.2 El certificado anual SHALL contener lo exigido en R4.1, con el importe total en cifra y en letra y un desglose con la fecha, el importe, la forma de pago y el destino de cada donación.
3. R8.3 El certificado anual SHALL tener número correlativo por ejercicio (`UMB-AN-AAAA-NNNN`), único por donante y ejercicio; la reimpresión SHALL conservar el número.
4. R8.4 IF el donante no tiene donaciones en el ejercicio THEN el sistema SHALL informar de ello y no emitir el certificado.
5. R8.5 IF las donaciones del ejercicio cambian después de emitirlo THEN el sistema SHALL avisar de que el certificado ya no coincide con lo registrado.

## R9 · Donaciones periódicas

**Historia:** Como administradora, quiero programar las donaciones periódicas de un donante y registrar cada cuota cuando la reciba.

1. R9.1 El sistema SHALL permitir programar una recurrencia con donante, importe por cuota, periodicidad (mensual, trimestral, semestral o anual), fecha de inicio, fecha de finalización opcional, forma de pago prevista y destino.
2. R9.2 Programar una recurrencia SHALL NOT registrar donaciones ni simular cobros: la aplicación no realiza cargos.
3. R9.3 El sistema SHALL calcular las cuotas vencidas de las recurrencias activas y mostrarlas como «pendientes de confirmar».
4. R9.4 WHEN se confirma una cuota como recibida THEN el sistema SHALL crear una donación vinculada a la recurrencia y a la fecha de la cuota, con una fecha de recepción no posterior a hoy.
5. R9.5 El sistema SHALL impedir registrar dos veces la misma cuota (índice único por recurrencia y fecha de cuota).
6. R9.6 Una recurrencia SHALL poder pausarse, reactivarse y cancelarse; la cancelación es definitiva y conserva las donaciones ya recibidas. Las recurrencias pausadas o canceladas no generan cuotas pendientes.
7. R9.7 El sistema SHALL mostrar las recurrencias existentes y, para cada una, el historial de donaciones recibidas.

## R10 · Simulador orientativo de deducciones

**Historia:** Como persona donante (o la fundación, al informarla), quiero saber cuánto me puedo deducir y cuánto me cuesta realmente donar.

1. R10.1 El simulador SHALL pedir el tipo de donante (IRPF o Impuesto sobre Sociedades), el ejercicio, el importe, si cumple la condición de recurrencia y, opcionalmente, la base liquidable o imponible para aplicar el límite.
2. R10.2 Las reglas SHALL estar centralizadas en `tax_rules.py` y basarse en los arts. 19 y 20 de la Ley 49/2002 en la redacción del Real Decreto-ley 6/2023 (desde el 1 de enero de 2024): IRPF 80 % hasta 250 € y 40 % (45 % recurrente) del resto, con el límite del 10 % de la base liquidable; Sociedades 40 % (50 % recurrente), con el límite del 15 % de la base imponible.
3. R10.3 IF el ejercicio es anterior a 2024 o no está verificado THEN el simulador SHALL rechazarlo en lugar de aplicar porcentajes no comprobados.
4. R10.4 El resultado SHALL mostrar la donación, la base aplicable, el porcentaje y la deducción de cada tramo, la deducción total, el coste efectivo y las notas legales.
5. R10.5 El simulador SHALL identificarse como orientativo y no sustituir el asesoramiento fiscal; no modela deducciones autonómicas ni actividades prioritarias.
6. R10.6 El simulador SHALL poder precargar el importe y la condición de recurrencia a partir del histórico de un donante.

## R11 · Exportación auxiliar para el modelo 182

**Historia:** Como administradora, quiero preparar la declaración informativa de donativos sin copiar los datos a mano.

1. R11.1 El sistema SHALL permitir elegir el ejercicio y SHALL agrupar por donante las donaciones de ese ejercicio.
2. R11.2 Para cada declarado SHALL calcular los campos del registro de tipo 2, clave A, del diseño de registro de la AEAT (NIF, nombre normalizado, código de provincia, porcentaje de deducción, importe, naturaleza y recurrencia).
3. R11.3 El sistema SHALL validar la entidad declarante y cada registro, mostrar los errores y avisos, y SHALL NOT permitir la descarga mientras haya errores.
4. R11.4 La descarga SHALL ser un CSV identificado como exportación auxiliar (nombre del archivo, primera línea y pantalla), no como fichero oficial de presentación.
5. R11.5 La vista previa SHALL ocultar parcialmente los NIF; la descarga SHALL requerir token CSRF y enviarse sin caché.

## Fuera de alcance

- Usuarios y contraseñas.
