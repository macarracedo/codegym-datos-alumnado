# Issue #18 · Perfiles de hábitos digitales (`k = 5`)

Análisis y modelo de clustering no supervisado (**K-Means++ en NumPy puro**) sobre los microdatos completos (`data/microdatos.csv`, 11.435 alumnos × 179 variables) para identificar **5 perfiles interpretables de hábitos digitales** en todo el alumnado (Primaria y Secundaria), sin incluir variables de bienestar, salud mental ni sociodemográficas durante el agrupamiento.

---

## 1. Cómo funciona (paso a paso)

1. **Resumen en 9 dimensiones equilibradas:** para evitar que las listas largas del dataset (37 videojuegos, 18 redes, 25 ítems de apuestas) o las variables `solo_secundaria` dominen el algoritmo, los hábitos comunes a todo el alumnado se agrupan en **9 dimensiones**:

   | Dimensión | Variables de origen | Escala | % perdidos |
   |---|---|---:|---:|
   | `movil_nocturno_clase` | Media de `DUERME_MÓVIL`, `MÓVIL_MADRUGADA`, `USAN_MÓVIL_CLASE` | 0–3 | 3,88% |
   | `tiempo_rrss` | Media de `TIEMPO_RRSS_SEMANAL` y `TIEMPO_RRSS_FINDE` (`6 = No lo sé → NaN`) | 0–5 | 9,16% |
   | `num_rrss` | Suma de las 18 redes sociales registradas (`min_count=1`) | 0–18 | 3,68% |
   | `exposicion_rrss` | Media de `VARIOS_PERFILES`, `PERFIL_PÚBLICO` y `mean(HÁBITOS_REDES1..3) / 3` | 0–1 | 3,87% |
   | `sexting_desconocidos` | Media de `SEXTING_01..04` y `CONTACTO_D01..03` | 0–3 | 3,90% |
   | `pornografia` | `0` si `PORNO_01 = 0`; `1 + PORNO_05 / 5` si `PORNO_01 = 1` | 0–2 | 5,97% |
   | `videojuegos_intensidad` | Media de `FRECUENCIA_JUEGO / 3`, `clip(horas, 0, 40) / 40` y `VIDEOJUEGOS_VIOLENTOS` (0 si no juega) | 0–1 | 9,15% |
   | `videojuegos_gasto` | Media de `GASTO_VIDEOJUEGOS` y `MICROPAGOS` (0 si no juega) | 0–4 | 9,41% |
   | `conflicto_familiar` | Media de `NORMAS_08`, `NORMAS_09`, `NORMAS_10` (`4 = No aplica → NaN`) | 0–3 | 12,88% |

2. **Limpieza, imputación y estandarización:** se incluye al alumnado con al menos **7 de 9 dimensiones válidas** (**10.388 / 11.435**, 90,8%). Los huecos residuales se imputan con la **mediana** de cada dimensión y las 9 columnas se estandarizan (*z-score*, `ddof=0`) para que todas pesen lo mismo.
3. **Agrupamiento (`K-Means++`):** se ejecuta K-Means++ (`n_init=15`, `max_iter=150`, `seed=42`) en NumPy puro y se evalúa `k = 3..6` con inercia y Silhouette medio (muestra `n = 2.500`).
4. **Etiquetado determinista:** los 5 centroides se nombran automáticamente según su firma en el espacio estandarizado (mayor gasto en videojuegos → mayor conflicto familiar → mayor exposición a sexting/pornografía → menor media global → uso social intensivo restante).
5. **Validación externa (sin circularidad):** los clústeres se cruzan **después** con edad, sexo, etapa, `CALIDAD_VIDA` y cribados de salud mental/acoso/usos problemáticos.
6. **Asignación de un perfil nuevo (`asignar_perfil()`):** a partir de las 9 dimensiones de una respuesta nueva, imputa faltantes con la mediana, estandariza con las medias/desviaciones guardadas en `modelo_clustering.json`, calcula la distancia euclídea a los 5 centroides y devuelve el perfil más cercano junto con sus afinidades relativas.

---

## 2. Evaluación de `k` y resultados (`k = 5`)

| k | Inercia | Silhouette medio (`n = 2.500`) | Tamaños de clúster |
|---:|---:|---:|---|
| 3 | 63.443 | 0,184 | 3.323 / 2.504 / 4.561 |
| 4 | 57.728 | 0,173 | 2.237 / 1.220 / 2.982 / 3.949 |
| **5** | **53.707** | **0,174** | **3.409 / 2.633 / 1.139 / 1.134 / 2.073** |
| 6 | 50.094 | 0,182 | 1.259 / 1.540 / 982 / 939 / 3.135 / 2.533 |

Se elige **`k = 5`** por equilibrar granularidad e interpretabilidad: además de los perfiles moderado, social intensivo, gamer y de alta exposición, separa con nitidez un grupo propio con uso digital bajo/moderado pero alto conflicto familiar (`z = +1,89`). *(Nota: valores de Silhouette alrededor de 0,17–0,18 son habituales en datos continuos de hábitos sin fronteras rígidas.)*

### Centroides estandarizados (*z-score*)

| Perfil | n (%) | Móvil noct./clase | Tiempo RRSS | Nº RRSS | Exposición RRSS | Sexting / desc. | Pornografía | Intensidad VJ | Gasto VJ | Conflicto fam. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Uso digital moderado** | 3.409 (32,8%) | −0,79 | −0,73 | −0,84 | −0,81 | −0,60 | −0,48 | −0,06 | −0,24 | −0,46 |
| **Uso moderado con conflicto familiar** | 1.139 (11,0%) | −0,47 | −0,36 | −0,35 | −0,33 | −0,27 | −0,12 | +0,07 | −0,19 | +1,89 |
| **Uso social intensivo en redes** | 2.633 (25,3%) | +0,41 | +0,44 | +0,42 | +0,51 | −0,14 | −0,51 | −0,60 | −0,41 | −0,24 |
| **Perfil gamer con gasto elevado** | 1.134 (10,9%) | +0,25 | +0,46 | +0,42 | +0,39 | +0,29 | +0,40 | +1,12 | +2,25 | +0,10 |
| **Alta exposición y uso nocturno** | 2.073 (20,0%) | +0,89 | +0,59 | +0,81 | +0,65 | +1,15 | +1,28 | +0,21 | −0,22 | −0,04 |

### Validación externa (variables NO usadas en el clustering)

| Perfil | Edad media | % Mujer | % Secundaria | Calidad de vida (0–10) | % Malestar emocional | % SMD (redes) | % IGD (juegos) | % Víctima bullying | % Víctima cyberbullying | % Uso prob. porno (BPS)\* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Uso digital moderado** | 12,37 | 50,3% | 57,3% | 7,75 | 6,8% | 1,2% | 0,3% | 19,1% | 2,8% | 2,3% |
| **Uso moderado con conflicto familiar** | 13,16 | 43,0% | 80,2% | 7,19 | 15,6% | 9,6% | 1,5% | 30,8% | 8,8% | 7,1% |
| **Uso social intensivo en redes** | 14,52 | 81,3% | 94,0% | 6,72 | 17,1% | 6,4% | 0,2% | 23,5% | 4,3% | 0,7% |
| **Perfil gamer con gasto elevado** | 13,73 | 14,7% | 84,6% | 7,18 | 15,5% | 8,6% | 8,3% | 34,8% | 20,2% | 15,4% |
| **Alta exposición y uso nocturno** | 15,38 | 39,5% | 98,8% | 6,55 | 23,0% | 13,7% | 2,9% | 37,3% | 15,3% | 22,4% |

*\*`USO_PROBLEMÁTICO_PORNO` (BPS) se recoge únicamente en Secundaria; todos los porcentajes se calculan sobre respuestas válidas de cada indicador.*

---

## 3. Tres conclusiones prudentes

1. **Los cinco perfiles muestran contrastes claros en bienestar y cribados.** *Uso digital moderado* (32,8%) presenta la calidad de vida media más alta (7,75/10) y las tasas más bajas en los cribados revisados, mientras que *Alta exposición y uso nocturno* (20,0%, edad media 15,38) concentra la menor calidad de vida (6,55/10) y mayores porcentajes de malestar emocional (23,0%), uso problemático de redes (13,7%) y victimización por bullying (37,3%).
2. **El conflicto y ejemplo familiar distingue un perfil propio con uso moderado.** Incluso con puntuaciones inferiores a la media en tiempo y exposición en redes, el grupo *Uso moderado con conflicto familiar* (11,0%; `z = +1,89` en conflicto y ejemplo familiar) muestra un 9,6% en el cribado SMD y un 15,6% en malestar emocional, lo que sugiere la relevancia de acompañar el entorno familiar más allá del simple tiempo de pantalla.
3. **Los perfiles intensivos muestran fuertes diferencias de edad y sexo, y riesgos específicos.** *Uso social intensivo en redes* (81,3% mujeres) se asocia más a malestar emocional (17,1%) y menor calidad de vida (6,72/10), mientras que *Perfil gamer con gasto elevado* (14,7% mujeres) concentra las tasas más altas de uso problemático de videojuegos (8,3%) y victimización por cyberbullying (20,2%).

---

## 4. Limitaciones y revisión ética

- **Cribados, no diagnósticos:** los indicadores externos (BSI-18, SMD-9, IGD, BPS, EBIP-Q, ECIP-Q) son cribados poblacionales, nunca diagnósticos clínicos.
- **Asociación, no causalidad:** al tratarse de una encuesta transversal autoinformada, no es posible establecer causalidad; además, la edad y el sexo difieren entre clústeres y actúan como factores de confusión.
- **Sin pesos y parcialmente sintético:** los resultados describen esta muestra anonimizada (no son extrapolables a la población general) y un porcentaje reducido de registros es sintético; ninguna fila individual representa necesariamente a una persona real.
- **Uso prudente de `asignar_perfil()`:** los perfiles representan tendencias suaves (Silhouette 0,174), no etiquetas cerradas; la función de asignación debe usarse solo de forma orientativa y nunca para clasificar clínicamente ni predecir casos individuales sensibles.
- **Alcance:** para incluir a todo el alumnado (Primaria y Secundaria), este modelo usa únicamente las 9 dimensiones comunes y deja fuera variables exclusivas de Secundaria (`JUEGO_PRESENCIAL`, `JUEGO_ONLINE`, `DESCONEXIÓN*`, `GASTO_LOOTBOX`).

---

## 5. Ejecución y archivos generados

Desde la raíz del repositorio:

```bash
.venv/bin/python src/clustering_perfiles/clustering_perfiles.py
```

Archivos generados en `src/clustering_perfiles/output/`:
- [`modelo_clustering.json`](output/modelo_clustering.json): medianas, medias, desviaciones, centroides (*z-score*) y validación externa de los 5 perfiles.
- [`perfiles_heatmap.png`](output/perfiles_heatmap.png): mapa de calor de los 5 perfiles × 9 dimensiones con los números (*z-score*).
