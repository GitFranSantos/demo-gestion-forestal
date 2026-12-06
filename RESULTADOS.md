# Resultados — Parte A

## 1. Superficie de Los Pinarejos

Se ha interpretado la geometría WKT mediante Shapely. Como el CRS original (EPSG:23030) está proyectado en metros, se ha calculado directamente su superficie y se ha dividido entre 10.000 para obtener las hectáreas.

**Resultado: 13.60 ha (136000 m²).**

Se ha comprobado el resultado descomponiendo la finca en dos rectángulos:

- 450 × 200 = 90000 m².
- 230 × 200 = 46000 m².

La suma coincide con la superficie calculada mediante Shapely.

## 2. Parcelas catastrales que ocupa la finca

Se ha transformado la finca de EPSG:23030 a EPSG:4258 mediante PyProj para consultar el servicio WFS del Catastro utilizando su rectángulo envolvente (bbox).

Se ha procesado la respuesta XML, invirtiendo el orden de las coordenadas recibidas (latitud, longitud) para adaptarlas al formato utilizado por Shapely.

Posteriormente, se han transformado la finca y las parcelas a EPSG:25830 para calcular sus intersecciones exactas y superficies en metros cuadrados.

| Referencia catastral | Ha dentro | % Finca | % Parcela |
|---|---:|---:|---:|
| 16255A50900025 | 0.3671 | 2.70 | 13.51 |
| 16255A50900026 | 1.0908 | 8.02 | 52.06 |
| 16255A50900027 | 1.9430 | 14.29 | 39.66 |
| 16255A50900041 | 2.7674 | 20.35 | 56.31 |
| 16255A50900042 | 0.6885 | 5.06 | 100.00 |
| 16255A50900043 | 1.3144 | 9.67 | 100.00 |
| 16255A50900048 | 1.4594 | 10.73 | 99.67 |
| 16255A50900049 | 1.3256 | 9.75 | 92.10 |
| 16255A50900050 | 0.5918 | 4.35 | 36.17 |
| 16255A50900051 | 0.0208 | 0.15 | 1.02 |
| 16255A50909011 | 1.6939 | 12.46 | 17.36 |
| 16255A50909015 | 0.3021 | 2.22 | 11.33 |
| 16255A51000079 | 0.0187 | 0.14 | 1.81 |
| 16255A51000080 | 0.0164 | 0.12 | 0.79 |
| **TOTAL** | **13.6000** | **100.00** | — |

De las 19 parcelas devueltas por el Catastro, 14 presentan una intersección con superficie positiva.

La suma de las intersecciones coincide con la superficie del ejercicio 1 dentro de la tolerancia establecida de 1 m². La pequeña diferencia es coherente con la transformación entre sistemas de coordenadas.

La suma de los porcentajes de la finca es prácticamente del 100 %. Las pequeñas desviaciones pueden deberse a la precisión de las geometrías, las operaciones en coma flotante y el redondeo de los resultados.

## 3. Comparación de superficies catastrales

Se han consultado ambas parcelas mediante la operación `GetParcel` del servicio WFS, obteniendo su geometría y la superficie declarada en el campo `cp:areaValue`.

Las geometrías se han transformado a los husos UTM correspondientes para calcular sus superficies en metros cuadrados.

| Concepto | Lugo | Tenerife |
|---|---:|---:|
| Referencia | 27023A14100219 | 38043A01700438 |
| CRS utilizado | EPSG:25829 | EPSG:25828 |
| Superficie calculada (m²) | 18412.72 | 1944105.31 |
| Superficie Catastro (m²) | 18409.00 | 1944084.00 |
| Diferencia (m²) | 3.72 | 21.31 |
| Diferencia (%) | 0.0202 | 0.0011 |

Las diferencias son inferiores al 0.03 % y pueden deberse a la precisión de las coordenadas, las distorsiones de las proyecciones, el redondeo o los distintos métodos de cálculo. No se conoce su causa exacta.

Para Tenerife se ha utilizado EPSG:25828 siguiendo el planteamiento del enunciado, aunque el sistema proyectado oficial de Canarias es REGCAN95 / UTM 28N (EPSG:4083).

## 4. Validación de la finca dudosa

La finca se rechaza por dos motivos:

- No se proporciona el sistema de coordenadas (CRS).
- La geometría presenta una autointersección en el punto (578150, 4456150).

Se han utilizado `is_valid` y `explain_validity` de Shapely para comprobar la geometría e identificar el error.

No se ha supuesto ningún CRS, calculado la superficie ni reparado automáticamente la geometría.

**Resultado:** finca rechazada y superficie sin determinar (`null`).

## 5. Generación de resultados.json

Los cuatro ejercicios se ejecutan desde el directorio `backend`, con el entorno virtual activado, mediante el comando:

python resultados.py

El programa genera automáticamente `resultados.json` con la estructura solicitada en el enunciado, conservando la precisión original de los cálculos.

Se ha comprobado su contenido y la salida por consola mediante la ejecución del programa.

La generación de los resultados depende de la disponibilidad del servicio WFS del Catastro.