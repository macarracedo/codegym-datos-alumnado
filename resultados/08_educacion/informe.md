# Educación afectivo-sexual y pornografía por etapas

> Análisis generado automáticamente por `notebooks/08_educacion_sexual_pornografia.py` sobre `data/microdatos.csv` (`N = 11.435`).
> Gráficos generados por `notebooks/08_graficos_educacion_sexual.py` en `resultados/08_educacion/figuras/`.

## Síntesis ejecutiva

- **Pregunta:** ¿qué relación hay entre recibir educación afectivo-sexual (`EDU_SEXUAL_01`, `EDU_SEXUAL_03`) y la relación con la pornografía a lo largo de las etapas?
- **Respuesta breve:** **la edad media declarada del primer contacto es similar en ambos grupos**, pero **sí una asociación sólida con la mirada crítica** sobre la desigualdad de género en la pornografía y una **asociación moderada con menor uso problemático (BPS)** cuando existe conversación ocasional en casa.
- **Limitaciones clave:** encuesta transversal, autoinformada y sin pesos; registros parcialmente sintéticos; `USO_PROBLEMÁTICO_PORNO` es un **cribado (BPS), no un diagnóstico**; `EDU_SEXUAL_01` solo pregunta por el *curso anterior* (sin duración, enfoque ni calidad). **Asociación ≠ causalidad.**

```text
¿Qué se asocia con la educación afectivo-sexual (ajustado por curso y sexo)?
├── Primer contacto / edad de inicio ... La encuesta no permite establecer qué ocurrió primero
├── Percepción crítica (peor trato muj.) SÍ, fuerte y consistente (centro OR 1,60 · casa OR 1,47–1,60)
├── Cribado BPS entre consumidores ..... PARCIAL (centro ns salvo 2º ESO; casa ocasional OR 0,81 en sec. / 0,75 en ESO)
├── Contraste digital (NORMAS_07) ...... Leve menor exposición (OR 0,89*), suma crítica (OR 1,34***), NO baja BPS
└── Demanda de más formación ........... ALTA (66%–68% entre consumidores vs. 40% en no consumidores)
```

---

## 1. Panorama por etapa y curso

| Curso | N | Edu. centro | Quiere más | Casa: nunca | Casa: ocasional | Casa: frec. | Porno sí | Edad 1.º (med.) | Antes curso ant. | Semanal+ (total) | BPS (total / cons.) | Peor trato muj. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **5º Primaria** | 1.130 | 27,5% | 27,4% | 81,8% | 16,0% | 2,3% | 8,3% | 9,01 (9,0) | 33,3% | 0,9% | — | — |
| **6º Primaria** | 1.020 | 50,2% | 32,8% | 75,2% | 22,7% | 2,1% | 9,5% | 9,79 (10,0) | 31,2% | 1,1% | — | — |
| **1º ESO** | 1.904 | 66,1% | 40,7% | 71,2% | 26,3% | 2,5% | 16,7% | 10,59 (11,0) | 43,7% | 3,7% | 4,0% / 24,0% | 44,3% |
| **2º ESO** | 1.595 | 75,6% | 49,1% | 65,0% | 31,9% | 3,2% | 31,0% | 11,06 (12,0) | 58,2% | 9,4% | 6,1% / 19,7% | 50,4% |
| **3º ESO** | 2.012 | 75,3% | 57,7% | 59,1% | 36,7% | 4,2% | 43,3% | 11,42 (12,0) | 70,4% | 17,5% | 10,4% / 24,1% | 59,9% |
| **4º ESO** | 1.685 | 83,5% | 61,4% | 54,7% | 39,4% | 5,9% | 52,8% | 11,91 (12,0) | 84,4% | 19,8% | 10,7% / 20,3% | 71,1% |
| **Bachillerato** | 1.530 | 66,0% | 60,8% | 52,5% | 40,6% | 7,0% | 59,5% | 12,61 (13,0) | 91,4% | 21,9% | 11,9% / 20,0% | 81,4% |
| **FP bás./GM** | 559 | 63,8% | 54,4% | 56,3% | 36,2% | 7,5% | 65,3% | 12,41 (13,0) | 87,6% | 26,8% | 13,5% / 20,7% | 64,4% |

- **Lectura:** en 4º ESO la cobertura escolar alcanza su máximo (83,5%), pero el **84,4%** del alumnado consumidor ya había tenido su primer contacto *antes del curso anterior*.

![Panorama de cobertura, consumo y timing del primer contacto](figuras/01_panorama_etapas.png)

---

## 2. Educación en el centro (`EDU_SEXUAL_01`) vs. pornografía

Comparación **No** vs. **Sí** (recibió educación afectivo-sexual el curso anterior). Significación: `* p < 0,05`, `** p < 0,01`, `*** p < 0,001`.

| Etapa / Curso | N (No / Sí) | Porno sí (No → Sí) | Edad 1.º (No → Sí) | Semanal+ \| cons. | BPS \| cons. | Peor trato muj. (No → Sí) |
|---|---:|---:|---:|---:|---:|---:|
| **Global (sin ajustar)** | 3.637 / 7.108 | 27,0% → 39,3% (+12,3 pp)*** | 11,68 → 11,68 | 34,8% → 35,0% | 22,3% → 21,1% | 59,2% → 67,5% (+8,3 pp)*** |
| **Primaria** | 1.265 / 797 | 7,0% → 11,9% (+5,0 pp)*** | 9,47 → 9,38 | 14,8% → 8,4% | — | — |
| ↳ 5º Primaria | 763 / 290 | 5,5% → 15,5% (+10,0 pp)*** | 8,90 → 9,11 | 16,7% → 6,7% | — | — |
| ↳ 6º Primaria | 502 / 507 | 9,2% → 9,9% (+0,7 pp) | 9,98 → 9,62 | 13,0% → 10,0% | — | — |
| **ESO** | 1.697 / 5.035 | 28,4% → 38,1% (+9,7 pp)*** | 11,35 → 11,43 | 35,5% → 35,2% | 24,9% → 21,2% | 47,7% → 63,1% (+15,4 pp)*** |
| ↳ 1º ESO | 610 / 1.187 | 14,1% → 18,0% (+3,9 pp)* | 10,60 → 10,58 | 22,1% → 22,0% | 23,3% → 24,3% | 38,4% → 46,7% (+8,4 pp) |
| ↳ 2º ESO | 364 / 1.126 | 25,5% → 32,8% (+7,2 pp)** | 11,12 → 11,04 | 30,1% → 30,4% | 28,0% → 17,6%* | 40,9% → 52,8% (+12,0 pp)* |
| ↳ 3º ESO | 467 / 1.427 | 40,3% → 44,2% (+4,0 pp) | 11,43 → 11,43 | 39,9% → 40,6% | 25,0% → 23,8% | 50,5% → 62,8% (+12,2 pp)** |
| ↳ 4º ESO | 256 / 1.295 | 44,9% → 54,2% (+9,3 pp)** | 11,97 → 11,91 | 42,6% → 36,9% | 23,5% → 19,8% | 55,7% → 73,8% (+18,1 pp)*** |
| **Bachillerato** | 482 / 936 | 61,0% → 58,8% (−2,2 pp) | 12,54 → 12,65 | 37,1% → 36,5% | 19,4% → 20,4% | 80,3% → 82,0% (+1,7 pp) |
| **FP bás./GM** | 193 / 340 | 60,6% → 67,9% (+7,3 pp) | 12,58 → 12,32 | 41,0% → 41,1% | 18,8% → 21,6% | 53,8% → 69,7% (+15,9 pp)** |

---

## 3. Conversación en casa (`EDU_SEXUAL_03`) vs. pornografía

| Etapa | En casa se habla | N | Porno sí | Edad 1.º | Semanal+ \| cons. | BPS (total) | BPS \| cons. | Peor trato muj. |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Primaria** | Nunca / casi nunca | 1.620 | 7,8% | 9,63 | 8,7% | — | — | — |
|  | Ocasionalmente | 397 | 12,3% | 9,00 | 14,3% | — | — | — |
|  | Con frecuencia | 45 | 15,6% | 8,57 | 42,9% | — | — | — |
| **ESO** | Nunca / casi nunca | 4.213 | 32,5% | 11,39 | 34,5% | 7,9% | 24,3% | 54,4% |
|  | Ocasionalmente | 2.254 | 39,8% | 11,59 | 35,6% | 7,4% | 18,6% | 67,3% |
|  | Con frecuencia | 264 | 49,6% | 10,53 | 40,5% | 9,8% | 19,8% | 69,5% |
| **Bachillerato** | Nunca / casi nunca | 744 | 59,1% | 12,60 | 37,0% | 13,0% | 22,0% | 79,3% |
|  | Ocasionalmente | 575 | 58,8% | 12,72 | 36,7% | 10,8% | 18,3% | 82,8% |
|  | Con frecuencia | 99 | 66,7% | 12,17 | 34,8% | 10,1% | 15,2% | 87,9% |
| **FP bás./GM** | Nunca / casi nunca | 300 | 63,0% | 12,53 | 42,9% | 12,7% | 20,1% | 59,3% |
|  | Ocasionalmente | 193 | 68,9% | 12,43 | 41,4% | 14,5% | 21,1% | 71,4% |
|  | Con frecuencia | 40 | 65,0% | 11,35 | 26,9% | 15,0% | 23,1% | 65,4% |

---

## 4. Efecto combinado centro × casa en ESO

| Centro (`EDU_SEXUAL_01`) | Casa (`EDU_SEXUAL_03`) | N | Porno sí | BPS \| cons. | Peor trato muj. | % 3º–4º ESO | % Mujeres |
|---|---|---:|---:|---:|---:|---:|---:|
| No | Nunca / casi nunca | 1.258 | 25,0% | 24,4% | 42,5% | 38,7% | 45,1% |
| No | Ocasionalmente | 388 | 36,3% | 24,8% | 58,2% | 54,6% | 55,9% |
| No | Con frecuencia | 50 | 50,0% | 28,0% | 56,0% | 48,0% | 54,2% |
| Sí | Nunca / casi nunca | 2.955 | 35,7% | 24,2% | 57,9% | 50,1% | 47,3% |
| Sí | Ocasionalmente | 1.866 | 40,5% | 17,5% | 69,0% | 58,6% | 55,0% |
| Sí | Con frecuencia | 214 | 49,5% | 17,9% | 72,6% | 69,2% | 58,5% |

- **Ojo con la confusión:** los grupos con centro + casa tienen más alumnado de 3º–4º ESO y mayor porcentaje de mujeres → ver ajuste multivariante en las secciones 6 y 8.

---

## 5. Percepción de trato desigual (`PORNO_TRATO`) por curso y sexo

Porcentaje que considera que la pornografía **trata peor a las mujeres**, según `EDU_SEXUAL_01` (No → Sí).

| Curso | Hombres: No → Sí (dif.) | Mujeres: No → Sí (dif.) |
|---|---:|---:|
| **1º ESO** | 36,4% → 39,5% (+3,1 pp) | 47,4% → 67,2% (+19,9 pp) |
| **2º ESO** | 44,3% → 48,9% (+4,6 pp) | 35,5% → 64,8% (+29,4 pp) |
| **3º ESO** | 39,8% → 57,2% (+17,4 pp) | 79,2% → 78,9% (−0,3 pp) |
| **4º ESO** | 47,4% → 68,2% (+20,8 pp) | 75,8% → 86,4% (+10,6 pp) |
| **Bachillerato** | 71,3% → 73,7% (+2,4 pp) | 92,9% → 95,3% (+2,4 pp) |
| **FP bás./GM** | 42,2% → 59,7% (+17,6 pp) | 82,4% → 87,8% (+5,5 pp) |

![Percepción de trato desigual en la pornografía por curso y sexo](figuras/02_trato_desigual_sexo_curso.png)

---

## 6. Modelos multivariantes ajustados por `CURSO` y `SEXO`

Regresiones logísticas (`OR [IC 95%]`) y lineal (`β` en años para `PORNO_02`).

| Resultado (muestra) | N | Edu. centro | Casa: ocasional | Casa: frecuente | Mujer vs. hombre |
|---|---:|---:|---:|---:|---:|
| Ha visto porno (global) | 10.594 | OR 1,32 [1,18–1,47]*** | OR 1,35 [1,22–1,50]*** | OR 1,98 [1,59–2,48]*** | OR 0,19 [0,17–0,21]*** |
| 1.er acceso intencionado (cons.) | 2.676 | OR 0,95 [0,79–1,14] | OR 1,29 [1,10–1,53]** | OR 1,41 [1,03–1,94]* | OR 0,63 [0,54–0,75]*** |
| Consumo semanal+ (cons.) | 3.724 | OR 0,95 [0,80–1,13] | OR 1,13 [0,97–1,32] | OR 1,47 [1,07–2,02]* | OR 0,14 [0,11–0,17]*** |
| Consumo diario+ (cons.) | 3.724 | OR 0,81 [0,63–1,02] | OR 0,96 [0,77–1,21] | OR 1,83 [1,22–2,75]** | OR 0,19 [0,13–0,27]*** |
| Cribado BPS (sec. total) | 8.574 | OR 1,11 [0,92–1,33] | OR 0,96 [0,81–1,14] | OR 1,25 [0,87–1,78] | OR 0,12 [0,09–0,14]*** |
| Cribado BPS \| cons. (sec.) | 3.544 | OR 0,93 [0,77–1,13] | OR 0,81 [0,68–0,96]* | OR 0,92 [0,64–1,33] | OR 0,27 [0,21–0,34]*** |
| Cribado BPS \| cons. (ESO) | 2.359 | OR 0,83 [0,65–1,06] | OR 0,75 [0,60–0,93]** | OR 0,91 [0,57–1,44] | OR 0,30 [0,23–0,40]*** |
| Peor trato mujeres (sec. cons.) | 3.545 | OR 1,60 [1,35–1,91]*** | OR 1,47 [1,25–1,72]*** | OR 1,60 [1,14–2,26]** | OR 3,12 [2,61–3,74]*** |
| Peor trato mujeres (ESO cons.) | 2.360 | OR 1,71 [1,38–2,12]*** | OR 1,55 [1,29–1,86]*** | OR 1,71 [1,13–2,59]* | OR 2,52 [2,05–3,10]*** |
| *Contraste:* conoce OnlyFans (ESO) | 6.633 | OR 1,78 [1,57–2,02]*** | OR 1,81 [1,58–2,06]*** | OR 2,30 [1,59–3,33]*** | OR 0,86 [0,76–0,96]** |
| *Contraste:* recibe *sexting* (ESO) | 6.633 | OR 1,39 [1,21–1,59]*** | OR 1,23 [1,10–1,39]*** | OR 2,31 [1,78–3,00]*** | OR 0,78 [0,70–0,87]*** |
| **Edad 1.er contacto (OLS, cons.)** | 3.724 | β −0,04 [−0,21, +0,12] a | β +0,07 [−0,08, +0,22] a | β −0,79 [−1,09, −0,48] a*** | β +0,30 [+0,15, +0,46] a*** |

- **Interpretación de la paradoja en `PORNO_01`:** la educación escolar también se asocia positivamente con **conocer OnlyFans** y **recibir *sexting*** → apunta a **causalidad inversa / intervención reactiva**, **madurez** o **sesgo de recuerdo y franqueza**, no a que la charla provoque el consumo.

![Forest plot de odds ratios ajustados](figuras/03_forest_plot_or.png)

---

## 7. Demanda de más educación (`EDU_SEXUAL_02`)

| Perfil del alumnado | N | Quiere más edu. (`EDU_SEXUAL_02`) |
|---|---:|---:|
| No recibió en el centro | 3.636 | 34,5% |
| Sí recibió en el centro | 7.108 | 56,6% |
| En casa: nunca / casi nunca | 6.876 | 40,8% |
| En casa: ocasionalmente | 3.419 | 63,1% |
| En casa: con frecuencia | 448 | 70,3% |
| No ha visto pornografía | 6.972 | 40,0% |
| Ha visto pornografía (sin BPS) | 2.821 | 66,4% |
| Ha visto pornografía (BPS = 1) | 767 | 68,1% |

---

## 8. Ampliación: mediación digital familiar (`NORMAS_07`) como contraste

`NORMAS_07` mide si la familia habla de **riesgos de Internet** en general (`baja` = nunca / a veces; `alta` = a menudo / siempre; se excluye «no aplica»). Sirve para separar la conversación específica sobre sexualidad (`EDU_SEXUAL_03`) de la mediación digital genérica.

| Etapa | % `NORMAS_07` alta | Porno sí (baja → alta) | BPS \| cons. (baja → alta) | Peor trato muj. (baja → alta) |
|---|---:|---:|---:|---:|
| **Primaria** | 55,0% | 8,7% → 8,6% | — | — |
| **ESO** | 56,6% | 37,5% → 32,6% | 21,6% → 21,7% | 56,0% → 65,7% |
| **Bachillerato** | 47,1% | 61,1% → 57,5% | 17,3% → 22,6% | 81,3% → 82,8% |
| **FP bás./GM** | 33,3% | 65,5% → 64,8% | 20,6% → 21,4% | 58,4% → 75,7% |

**Modelos ajustados por `CURSO`, `SEXO`, `EDU_SEXUAL_01`, `EDU_SEXUAL_03` y `NORMAS_07` (a menudo/siempre vs. nunca/a veces):**

| Resultado (muestra) | N | Edu. centro | Casa: ocasional | Casa: frecuente | `NORMAS_07` alta |
|---|---:|---:|---:|---:|---:|
| Ha visto porno (global) | 9.494 | OR 1,32 [1,17–1,48]*** | OR 1,37 [1,23–1,53]*** | OR 1,93 [1,52–2,46]*** | OR 0,89 [0,80–0,99]* |
| Consumo semanal+ (cons.) | 3.280 | OR 0,93 [0,77–1,11] | OR 1,18 [1,00–1,39] | OR 1,44 [1,02–2,04]* | OR 0,91 [0,77–1,07] |
| Cribado BPS \| cons. (sec.) | 3.120 | OR 0,94 [0,76–1,16] | OR 0,73 [0,60–0,89]** | OR 0,73 [0,48–1,10] | OR 1,24 [1,03–1,48]* |
| Cribado BPS \| cons. (ESO) | 2.037 | OR 0,84 [0,64–1,10] | OR 0,67 [0,53–0,85]** | OR 0,68 [0,39–1,17] | OR 1,15 [0,92–1,43] |
| Peor trato mujeres (sec. cons.) | 3.120 | OR 1,52 [1,26–1,83]*** | OR 1,39 [1,17–1,65]*** | OR 1,47 [1,01–2,14]* | OR 1,34 [1,13–1,57]*** |
| Peor trato mujeres (ESO cons.) | 2.037 | OR 1,61 [1,27–2,04]*** | OR 1,48 [1,21–1,81]*** | OR 1,60 [1,01–2,54]* | OR 1,37 [1,13–1,66]** |
| *Contraste:* conoce OnlyFans (ESO) | 5.870 | OR 1,76 [1,54–2,02]*** | OR 1,86 [1,61–2,14]*** | OR 1,99 [1,35–2,92]*** | OR 0,96 [0,85–1,09] |

- **Qué aporta `NORMAS_07`:** a diferencia de `EDU_SEXUAL_*`, **no tiene sesgo positivo con OnlyFans** (`OR = 0,96` ns) y muestra una ligera asociación inversa con `PORNO_01` (`OR = 0,89*`). Suma percepción crítica (`OR = 1,34***`), pero **no se asocia a menor frecuencia de cribado positivo BPS** entre consumidores (`OR = 1,24*`, compatible con reacción familiar ante uso problemático). Una menor frecuencia de cribado positivo BPS sigue asociada con **hablar ocasionalmente de sexualidad en casa** (`OR = 0,73**` en sec.; `0,67**` en ESO).

![Efecto combinado en ESO y contraste con NORMAS_07](figuras/04_combinada_y_normas07.png)

---

## Conclusiones operativas

1. **Timing:** adelantar la educación afectivo-sexual y digital antes de 1º–2º ESO (en 5º–6º de Primaria ya hay contacto mayoritariamente accidental).
2. **Asociaciones observadas:** la formación en el centro y el diálogo familiar se asocian claramente con una **actitud crítica** frente a la desigualdad en la pornografía (especialmente en chicos de 3º–4º ESO y FP).
3. **Alianza escuela–familia:** hablar **ocasionalmente** de sexualidad en casa se asocia a menor cribado BPS entre consumidores incluso tras controlar por `NORMAS_07`; la mediación genérica sobre riesgos de Internet no sustituye ese diálogo.
4. **Demanda del alumnado:** la formación actual no sobra; dos de cada tres consumidores piden **más educación afectivo-sexual**.
