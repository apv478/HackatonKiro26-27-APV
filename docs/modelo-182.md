# Modelo 182 · exportación auxiliar

La aplicación genera una **hoja de cálculo auxiliar** (CSV) para preparar la declaración informativa de donativos (modelo 182). **No es el fichero oficial de presentación** y así lo indican el nombre del archivo (`modelo182_AUXILIAR_AAAA.csv`), su primera línea y la pantalla.

Código: `src/umbral/model182.py` (reglas y validaciones) y `views/fiscal.py` (`model_182`, `model_182_download`).

## Fuente

Diseño de registro de la AEAT «Modelo 182. Declaración informativa. Donativos, donaciones y aportaciones recibidas. Ejercicio 2025», registro de tipo 2 (declarado). Consultado el 15/12/2026 en la sede electrónica de la AEAT (`DR_Modelo_182_2025.pdf`).

## Campos que se calculan (registro de tipo 2, clave A)

| Posiciones | Campo oficial | Columna del CSV | Cómo se obtiene |
|---|---|---|---|
| 5-8 | Ejercicio | `ejercicio` | Ejercicio elegido |
| 9-17 | NIF del declarante | `nif_declarante` | Ficha de la entidad |
| 18-26 | NIF del declarado | `nif_declarado` | Ficha del donante (validado) |
| 36-75 | Apellidos y nombre o razón social | `apellidos_nombre_razon_social` | Mayúsculas, sin vocales acentuadas ni caracteres especiales |
| 76-77 | Código de provincia | `codigo_provincia` | Dos primeras cifras del código postal (01-52) |
| 78 | Clave | `clave` | `A` (donativos no incluidos en actividades prioritarias) |
| 79-83 | % de deducción | `porcentaje_deduccion` | `tax_rules.model_182_rate`: 40/45 (IRPF), 40/50 (Sociedades); 80 si la base de una persona física no supera 250 € |
| 84-96 | Importe | `importe` | Suma de las donaciones del ejercicio, 13 dígitos (los dos últimos son céntimos) |
| 97 | En especie | `en_especie` | Vacío: solo se registran donaciones en dinero |
| 105 | Naturaleza del declarado | `naturaleza_declarado` | `F` persona física, `J` persona jurídica |
| 132 | Recurrencia de donativos | `recurrencia` | `1` si cumple la condición (donaciones a la entidad en los dos ejercicios anteriores sin bajar de un año a otro), `2` si no |
| — | (ayuda) | `num_donaciones` | Número de donaciones sumadas; no es un campo oficial |

## Validaciones antes de exportar

Bloquean la descarga:
- NIF de la entidad declarante no válido o entidad no acogida a la Ley 49/2002.
- NIF del declarado no válido (DNI/NIE para personas físicas, CIF para jurídicas).
- Nombre o razón social vacío.
- Código postal sin código de provincia válido.
- Importe del ejercicio igual a cero.

Avisos (no bloquean):
- Personas físicas: comprobar el orden «primer apellido, segundo apellido, nombre». La aplicación guarda el nombre completo en un único campo, normalmente en el orden «nombre apellidos».
- Nombre de más de 40 caracteres: se recortaría en el fichero oficial.
- Persona física con base de 250 € o menos: se consigna el 80 %. El diseño de registro dice que, si la base no excede de 250 €, el porcentaje es «el establecido en el artículo 19»; conviene confirmar este criterio en la ayuda de la AEAT.

## Limitaciones conocidas

- **No genera el registro de tipo 1 (declarante)**, que exige el número identificativo de la declaración asignado por la AEAT, un teléfono y una persona de contacto.
- **No genera el formato de longitud fija** del diseño de registro ni se ha validado con los servicios de la AEAT.
- No contempla: claves B a G (actividades prioritarias, patrimonios protegidos, partidos políticos), donaciones en especie, revocaciones, menores de 14 años con representante, no residentes (provincia 99) ni deducciones autonómicas (posiciones 98-104).
- Un donante con donaciones a distintos porcentajes necesitaría registros separados; aquí todas las donaciones de un donante en un ejercicio comparten porcentaje, porque la recurrencia se evalúa por donante y ejercicio.

## Privacidad

- La vista previa muestra el NIF parcialmente oculto; el CSV contiene NIF completos porque los exige el modelo.
- La descarga requiere un formulario con token CSRF y se sirve con `Cache-Control: no-store`.
- En la demo todos los datos son ficticios.
