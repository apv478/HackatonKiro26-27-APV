<p align="center">
  <img src="../images/aws-logo.png" alt="Logotipo de AWS" height="60">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="../images/cfp-logo.png" alt="Logotipo de Campus Digital FP" height="60">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="../images/apser-logo.png" alt="Logotipo de Apser" height="60">
</p>

# Hackathon Kiro AWS Ã— Campus Digital FP

*Briefing interno*


## 1. El reto

### Reto: Donaciones econÃ³micas con certificado fiscal

Las ONG y entidades sociales hacen una labor enorme con recursos muy ajustados, y gran parte de su tiempo se va en tareas que la tecnologÃ­a puede simplificar, como gestionar donaciones y sus certificados fiscales. En este hackathon, cada participante o pareja construye con Kiro un prototipo web funcional, siguiendo un mÃ©todo profesional que parte de las especificaciones.

Objetivo: aplicaciÃ³n para que una ONG registre las donaciones en dinero que recibe y emita certificados vÃ¡lidos para que las personas donantes se deduzcan la donaciÃ³n en el IRPF.

### 2.1. Niveles del reto

| **Nivel** | **QuÃ© significa** |
|---|---|
| **NÃºcleo obligatorio** | Lo que debe funcionar sÃ­ o sÃ­. EstÃ¡ pensado para completarse en el tiempo de desarrollo. |
| **Mejoras** | Funcionalidades que suman puntos una vez que el nÃºcleo funciona. |
| **DesafÃ­o** | Para quien vaya mÃ¡s rÃ¡pido y quiera llegar mÃ¡s lejos. |

*Completa primero el nÃºcleo obligatorio: las mejoras y el desafÃ­o solo puntÃºan si el nÃºcleo funciona.*

### 2.2. Funcionalidades

#### NÃºcleo obligatorio

- Ficha de la entidad: denominaciÃ³n, NIF y acogida al rÃ©gimen fiscal de la Ley 49/2002.
- Alta de donantes: nombre y apellidos o razÃ³n social, NIF y domicilio fiscal.
- Registro de donaciones en dinero: fecha, importe y forma de pago.
- Certificado individual de una donaciÃ³n en versiÃ³n imprimible, con el contenido del artÃ­culo 24 de la Ley 49/2002:
  - NIF y datos de identificaciÃ³n de la persona donante y de la entidad.
  - MenciÃ³n de que la entidad estÃ¡ incluida entre las beneficiarias del mecenazgo.
  - Fecha e importe de la donaciÃ³n.
  - CarÃ¡cter irrevocable de la donaciÃ³n.

#### Mejoras

- Certificado anual que agrupe las donaciones de un ejercicio.
- ExportaciÃ³n a PDF.
- Donaciones periÃ³dicas e histÃ³rico por donante.

#### DesafÃ­o

- Simulador de la deducciÃ³n en el IRPF segÃºn la normativa vigente, que detecte a los donantes recurrentes.
- ExportaciÃ³n de los datos para el modelo 182, la declaraciÃ³n informativa de donativos.

### 2.3. DiseÃ±o accesible y responsive

Ambos requisitos son obligatorios en su nivel mÃ­nimo. Los extras suman puntos.

| **Requisito** | **MÃ­nimo obligatorio** | **Extras** |
|---|---|---|
| **Accesibilidad (WCAG 2.1 AA)** | Uso completo con el teclado y foco visible, contraste de 4,5:1, etiquetas en los formularios, texto alternativo en las imÃ¡genes, encabezados correctos e idioma de la pÃ¡gina. | ComprobaciÃ³n con lector de pantalla, ampliaciÃ³n al 200 %, lectura en voz alta con la voz del navegador, alto contraste, lectura fÃ¡cil y reducciÃ³n del movimiento. |
| **DiseÃ±o responsive** | Se ve correctamente en un mÃ³vil (desde 320 px) y en el escritorio, sin desplazamiento horizontal, con botones cÃ³modos de pulsar. | Vista para tableta, y tablas y grÃ¡ficos adaptados a pantallas pequeÃ±as. |

*Consejo: fija los criterios mÃ­nimos de accesibilidad en una regla de proyecto (steering) de Kiro desde el principio. AsÃ­ se cumplen solos en cada pantalla que generes.*

### 2.4. Entregables a subir a Github

1. Prototipo funcionando en local y demo en vivo, en el ordenador y en vista mÃ³vil.
2. Carpeta de especificaciones de Kiro.
3. Ficheros md de skills y steerings de Kiro.
4. Scripts de procesamiento y creaciÃ³n del prototipo siguiendo buenas prÃ¡cticas de limpieza, modularidad y seguridad (evitar contraseÃ±as, secrets, api keys, etc.)
   - (Opcional) Usar Github Pages o herramientas como Streamlit Cloud para publicar el prototipo creado
5. Datos sintÃ©ticos utilizados en la demo (ficticios: sin datos personales ni NIF reales).
6. Fichero README con las instrucciones para arrancar la aplicaciÃ³n y la lista de comprobaciÃ³n de accesibilidad y de diseÃ±o responsive.
7. Pitch de 3 minutos: a quiÃ©n ayuda, quÃ© problema resuelve, cÃ³mo se ha construido y quÃ© impacto tiene.

### 2.5. Reglas comunes

- **Desarrollo spec driven:** el proyecto se construye a partir de especificaciones (requisitos, diseÃ±o y lista de tareas) y se entrega la carpeta de especificaciones. Se valora usar reglas de proyecto (steering) para fijar convenciones, idioma y criterios de accesibilidad, y automatizaciones (hooks) para generar tests o documentaciÃ³n. Se permiten frameworks y librerÃ­as de cÃ³digo abierto.
- **ProtecciÃ³n de datos (RGPD, LOPDGDD y LSSI):** aviso legal y polÃ­tica de privacidad enlazados en todas las pÃ¡ginas, informaciÃ³n bÃ¡sica y casilla de consentimiento sin marcar en los formularios, y solo los datos necesarios. Los textos legales pueden partir de un borrador de Kiro, indicando que son orientativos. Extras: registro de la versiÃ³n aceptada, consulta/exportaciÃ³n/borrado de datos propios, datos ocultos parcialmente en listados y contraseÃ±as cifradas.
- **Datos sintÃ©ticos:** todos los datos de la demo deben ser ficticios. No se pueden usar datos personales reales ni NIF reales.
- **Parejas:** en caso de participar por parejas, ambos miembros deben poder explicar cÃ³mo se ha construido la soluciÃ³n con Kiro.

## 3. Agenda del dÃ­a (15-dic Â· 8:30â€“13:30)

| **Hora** | **Dur.** | **Bloque** | **DescripciÃ³n** |
|---|---|---|---|
| **08:30â€“08:45** | 15 min | **Apertura** | Bienvenida institucional (Campus Digital FP + AWS + Apser). |
| **08:45â€“09:00** | 15 min | **Briefing del reto** | Detalle del problema, criterios de evaluaciÃ³n y entregables. Recordatorio rÃ¡pido de Kiro (kick-off realizado el dÃ­a anterior) |
| **09:00â€“12:00** | 3 h | **Desarrollo del hackathon** | IdeaciÃ³n, arquitectura, desarrollo de la soluciÃ³n, testing final, preparaciÃ³n de la demo |
| **12:00â€“12:10** | 10 min | **Entrega soluciones** | Entrega de soluciones a Github |
| **12:10â€“12:30** | 20 min | **Filtrado AWS** | Filtrado de las soluciones entregadas para seleccionar las finalistas / SesiÃ³n Apser. |
| **12:30â€“12:55** | 25 min | **Presentaciones** | Soluciones finalistas presentan (2â€“3 min/soluciÃ³n: pitch) |
| **12:55â€“13:10** | 15 min | **DeliberaciÃ³n** | El jurado evalÃºa las soluciones finalistas. |
| **13:10â€“13:30** | 20 min | **Premios y cierre** | **Anuncio de ganadores y entrega de premios por Luis Mariano Mallada Bolea (DG de PlanificaciÃ³n, Centros y FP). Foto de grupo** |

## 4. Criterios de evaluaciÃ³n

La evaluaciÃ³n ponderada se aplica a cada participante o pareja finalista sobre los entregables del punto 2.4.

| **Criterio** | **Peso** | **QuÃ© se valora** |
|---|---|---|
| **Uso de IDE y especificaciones** | 20 % | Calidad de los requisitos y del diseÃ±o, trazabilidad entre especificaciÃ³n y cÃ³digo, uso de steering, hooks y del chat de IA en todo el proceso (ver punto 2.5). |
| **Funcionalidad** | 25 % | Que funcionen las funcionalidades del reto (incluida la validez del certificado), la robustez y la calidad del cÃ³digo. |
| **Accesibilidad y diseÃ±o responsive** | 20 % | Cumplimiento de los requisitos del punto 2.3 y extras incorporados. |
| **ProtecciÃ³n de datos** | 10 % | Cumplimiento del requisito de protecciÃ³n de datos del punto 2.5 y extras incorporados. |
| **Impacto social** | 10 % | Utilidad real para una entidad social y foco en las personas. |
| **PresentaciÃ³n** | 15 % | Claridad del pitch, demo con datos realistas y respuestas al jurado. |

*Regla del nÃºcleo obligatorio: la funcionalidad se valora sobre el nÃºcleo obligatorio (hasta el 80 % de su peso). Las mejoras y el desafÃ­o completan el 20 % restante. Si el nÃºcleo no funciona, las mejoras no puntÃºan.*
