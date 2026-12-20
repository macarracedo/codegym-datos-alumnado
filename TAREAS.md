# Tareas propuestas

Cada tarea es también un *issue* del repositorio (carpeta `issues/`). Durante el brainstorming se pueden añadir nuevas.

| # | Tarea | Etiquetas |
|---|---|---|
| 01 | Panorama del bienestar digital por curso y sexo | dashboard,principiante |
| 02 | Edad del primer móvil y bienestar | analisis |
| 03 | Hábitos nocturnos con el móvil y salud mental | analisis |
| 04 | Uso problemático de redes: perfiles de riesgo | modelado,avanzado |
| 05 | Mediación parental: ¿qué normas marcan la diferencia? | analisis |
| 06 | Bullying y cyberbullying: solapamiento | analisis |
| 07 | Videojuegos, cajas de botín y juego de apuestas | analisis |
| 08 | Educación afectivo-sexual y pornografía | analisis,sensible |
| 09 | Diccionario y guía de datos mejorados | documentacion,principiante |
| 10 | Visualizaciones accesibles para alumnado y familias | visualizacion,comunicacion |
| 11 | Datos sintéticos para docencia | avanzado,privacidad |
| 12 | Preguntas sobre los datos | dudas |

## Detalle

### 01 · Panorama del bienestar digital por curso y sexo

Construir un panel (Streamlit, Observable, Dash…) con los principales indicadores (móvil propio, horas de redes, uso problemático, calidad de vida) por curso y sexo.

**Resultado esperado:** Panel navegable con 6–8 indicadores, filtros por curso y sexo, notas de limitaciones (sin pesos).

### 02 · Edad del primer móvil y bienestar

¿Se relaciona la edad a la que se tuvo el primer móvil (`EDAD_PRIMER_MÓVIL`) con la calidad de vida o el malestar emocional?

**Resultado esperado:** Análisis descriptivo + modelo sencillo controlando curso y sexo; conclusiones como asociación, no causalidad.

### 03 · Hábitos nocturnos con el móvil y salud mental

Dormir con el móvil (`DUERME_MÓVIL`) o usarlo de madrugada (`MÓVIL_MADRUGADA`) frente a ansiedad, depresión y somatización.

**Resultado esperado:** Tablas y gráficos por curso; tamaño del efecto; limitaciones explícitas.

### 04 · Uso problemático de redes: perfiles de riesgo

Clustering o árboles de decisión para describir perfiles asociados a `SOCIAL_MEDIA_DISORDER` (tiempo, nº de redes, hábitos, normas familiares).

**Resultado esperado:** Perfiles interpretables y descritos en lenguaje claro; sin predecir casos individuales.

### 05 · Mediación parental: ¿qué normas marcan la diferencia?

Relación entre las normas familiares (`NORMAS_01–10`) y el uso de pantallas, redes y videojuegos.

**Resultado esperado:** Ranking de normas asociadas a menor uso problemático, con intervalos de confianza.

### 06 · Bullying y cyberbullying: solapamiento

¿Cuánto se solapan la victimización presencial y online? Perfiles víctima/agresor/ambos (`PERFILES_BULLYING`, `PERFILES_CYBERBULLYING`).

**Resultado esperado:** Diagrama de solapamiento por curso y sexo; relación con calidad de vida.

### 07 · Videojuegos, cajas de botín y juego de apuestas

Relación entre gasto en videojuegos y cajas de botín (`GASTO_LOOTBOX`, `MICROPAGOS`) y `JUEGO_PROBLEMÁTICO`.

**Resultado esperado:** Análisis descriptivo y gráfico explicativo para familias y docentes.

### 08 · Educación afectivo-sexual y pornografía

¿Quién ha recibido educación afectivo-sexual (`EDU_SEXUAL_*`) y cómo se relaciona con la edad de primer acceso a la pornografía?

**Resultado esperado:** Resultados agregados por curso y sexo; revisión ética del lenguaje antes de publicar.

### 09 · Diccionario y guía de datos mejorados

Mejorar `data/diccionario.csv`: agrupar por bloques, explicar cada métrica (instrumento, puntos de corte) y cómo tratar los perdidos.

**Resultado esperado:** Guía en Markdown o web estática enlazada desde el README.

### 10 · Visualizaciones accesibles para alumnado y familias

Traducir 3–4 hallazgos a infografías comprensibles para alumnado de 12–16 años y familias.

**Resultado esperado:** Infografías con fuente, sin alarmismo y revisadas por el rol de revisión ética.

### 11 · Datos sintéticos para docencia

Generar un dataset sintético que conserve las distribuciones y relaciones principales, para usar en clase sin datos reales.

**Resultado esperado:** Dataset sintético + informe de utilidad (comparación de distribuciones) y de privacidad.

### 12 · Preguntas sobre los datos

Issue abierto para recoger dudas durante el Data Understanding (definiciones, perdidos, codificación).

**Resultado esperado:** Dudas respondidas o documentadas en el diccionario.
