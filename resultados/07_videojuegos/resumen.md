# Videojuegos, cajas de botín y juego de apuestas

Análisis descriptivo de la relación entre el gasto declarado en micropagos/cajas de botín y el indicador `JUEGO_PROBLEMÁTICO`.

## Resultados

Los porcentajes se calculan dentro de cada categoría de gasto y solo con registros que tienen ambas respuestas. ‘Algún nivel de cribado’ agrupa riesgo bajo, moderado y juego problemático; no equivale a un diagnóstico.

### Micropagos dentro del juego

Respuestas válidas para ambas variables: **5,592** de 11,435; respuestas ausentes o fuera de rango en el cruce: **5,843**.

| Categoría de gasto | n válido | No problemático | Riesgo bajo | Riesgo moderado | Juego problemático | Algún nivel de cribado |
|---|---:|---:|---:|---:|---:|---:|
| Nada | 4,174 | 95.1 % | 3.6 % | 1.4 % | 0.0 % | 4.9 % |
| Menos de 10 € | 794 | 90.7 % | 6.0 % | 3.3 % | 0.0 % | 9.3 % |
| Entre 11 y 30 € | 359 | 86.6 % | 6.4 % | 7.0 % | 0.0 % | 13.4 % |
| Entre 31 y 50 € | 105 | 80.0 % | 5.7 % | 14.3 % | 0.0 % | 20.0 % |
| Más de 50 € | 160 | 77.5 % | 6.9 % | 15.6 % | 0.0 % | 22.5 % |

### Gasto en cajas de botín

Respuestas válidas para ambas variables: **5,592** de 11,435; respuestas ausentes o fuera de rango en el cruce: **5,843**.

| Categoría de gasto | n válido | No problemático | Riesgo bajo | Riesgo moderado | Juego problemático | Algún nivel de cribado |
|---|---:|---:|---:|---:|---:|---:|
| Nada | 4,853 | 95.1 % | 3.8 % | 1.1 % | 0.0 % | 4.9 % |
| Menos de 10 $ | 465 | 84.7 % | 8.2 % | 7.1 % | 0.0 % | 15.3 % |
| Entre 11 y 30 $ | 152 | 75.0 % | 6.6 % | 18.4 % | 0.0 % | 25.0 % |
| Entre 31 y 50 $ | 50 | 74.0 % | 8.0 % | 18.0 % | 0.0 % | 26.0 % |
| Más de 50 $ | 72 | 62.5 % | 2.8 % | 34.7 % | 0.0 % | 37.5 % |

## Hallazgo descriptivo

- En micropagos dentro del juego, la proporción con algún nivel de cribado fue 4.9 % en ‘Nada’ y 22.5 % en ‘Más de 50 €’.
- En gasto en cajas de botín, la proporción con algún nivel de cribado fue 4.9 % en ‘Nada’ y 37.5 % en ‘Más de 50 $’.
- No hay registros en la categoría 3 (‘Juego problemático’) en estos cruces; los porcentajes agrupados de cribado corresponden a riesgo bajo y moderado.

## Lectura y límites

- El gráfico resume una asociación descriptiva en esta muestra; no permite afirmar que el gasto cause problemas de juego.
- `JUEGO_PROBLEMÁTICO` es un cribado, no un diagnóstico clínico.
- Los análisis son sin ponderar y las respuestas ausentes no se imputan. Los tamaños de muestra varían por categoría.
- `GASTO_LOOTBOX` solo está disponible para secundaria según el diccionario; por tanto, ese cruce no representa a todo el alumnado.
- No se hacen inferencias sobre personas ni centros concretos.

## Archivos generados

- `gasto_y_juego_problematico.png`: gráfico comparativo.
- `tabla_micropagos.csv` y `tabla_gasto_lootbox.csv`: recuentos y porcentajes por categoría.
