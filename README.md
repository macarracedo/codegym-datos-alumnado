# CodeGym · Pantallas, redes y bienestar en el alumnado

Microdatos anonimizados de una encuesta a alumnado de 5º de Primaria a FP de grado medio (10–20 años),
preparados para una sesión de CodeGym (hackatón colaborativo).

## Datos

| Fichero | Contenido |
|---|---|
| `data/microdatos.csv` | 11.435 alumnos × 179 variables. UTF-8, separador `;`, códigos numéricos. |
| `data/diccionario.csv` | Una fila por variable: bloque, descripción, instrumento, si es calculada, valores y % de perdidos. |

- Una fila = un alumno. Sin identificadores; el orden de las filas es aleatorio.
- Un porcentaje reducido de los registros es **sintético** (ver más abajo).
- **Métricas calculadas** (ansiedad, depresión, somatización, malestar emocional, riesgo suicida, bullying,
  cyberbullying, uso problemático de redes, pornografía y videojuegos, juego problemático, calidad de vida…)
  **sin los ítems** con los que se calculan.
- Muchas variables solo existen en secundaria (`solo_secundaria = s` en el diccionario): en primaria están vacías.

## Cómo se ha anonimizado

1. Submuestra de un único territorio, sin variable geográfica ni de centro.
2. Fuera las variables más sensibles, los ítems de origen de las métricas y la ponderación.
3. Agrupaciones: edad 17 = «17 o más»; Bachillerato 1º+2º (código 6); FP básica + grado medio (código 8);
   sexo «Prefiero no contestar» → vacío.
4. k-anonimato k ≥ 10 en sexo × edad × curso: se ha eliminado el alumnado con combinaciones poco frecuentes
   (edad poco habitual para su curso).
5. Datos sintéticos: un porcentaje reducido de los registros se ha generado de forma sintética, conservando las
   distribuciones generales, para proteger la fuente original. No se indica qué registros son.

## Limitaciones (léelas antes de sacar conclusiones)

- Las métricas de salud mental son **cribados, no diagnósticos**.
- **Sin pesos**: los resultados describen esta muestra, no a ninguna población.
- Falta el alumnado con desfase edad-curso y algunas categorías están agrupadas.
- Encuesta autoinformada.
- Un porcentaje reducido de registros es sintético: el efecto en resultados agregados es mínimo, pero ninguna
  fila concreta debe interpretarse como una persona real.

## Reglas de uso

- **No intentes identificar a ninguna persona ni centro**, ni cruces estos datos con otras fuentes para hacerlo.
  Al haber registros sintéticos, cualquier coincidencia aparente con una persona no es fiable.
- Trata los temas sensibles (salud mental, riesgo suicida, violencia, sexualidad) con respeto: nada de rankings
  ni mensajes alarmistas.
- Datos para uso exclusivo en la sesión del CodeGym y sus trabajos derivados.

## Empezar

```bash
pip install pandas matplotlib
python notebooks/01_data_understanding.py
```

La sesión está en [SESION.md](SESION.md) y las tareas propuestas en [TAREAS.md](TAREAS.md) (también como *issues*).
