# CodeGym · Pantallas, redes y bienestar en el alumnado

Microdatos anonimizados de una encuesta a alumnado de 5º de Primaria a FP de grado medio (10–20 años),
preparados para una sesión de CodeGym (hackatón colaborativo).

## Panel común de análisis

Abre [index.html](index.html) desde la carpeta del proyecto en Edge, Chrome o Firefox actualizado. No hace falta servidor. Conserva las carpetas junto al HTML.

| Menú | Qué permite hacer |
|---|---|
| Explorador de perfiles | Comparar varios grupos y desglosar los resultados por curso, sexo, edad o etapa. |
| 06 · Acoso y ciberacoso | Ver el solapamiento de la victimización semanal y la calidad de vida. [Gráficos](resultados/06_acoso/index.html) |
| 07 · Cajas de botín y apuestas | Explorar el gasto, el cribado PGSI y las correlaciones con bienestar. [Resultados](resultados/07_videojuegos/results.md) |
| 08 · Educación afectivo-sexual | Comparar la edad del primer contacto declarado según la formación recibida. [Informe](resultados/08_educacion/informe.md) |
| Análisis e infografías | Exportar el cruce activo a PNG o SVG y descargar las [tres infografías de la sesión](resultados/infografias/). |

### Cómo interpretar un perfil

En el cruce inicial, 67 de 1.206 estudiantes con indicador de agresión escolar semanal declararon haber apostado en línea en los últimos 30 días (5,6 %). En el grupo de referencia fueron 108 de 6.980 (1,5 %). Ambas cifras describen grupos con las dos respuestas disponibles. No estiman la conducta de una persona ni prueban causalidad.

- Los filtros demográficos se aplican antes del cruce. La edad de 17 incluye edades superiores. Las preguntas solo disponibles en secundaria dejan fuera a primaria.
- En «Cambiar grupos y resultado» puedes elegir las 179 variables de la encuesta y un indicador derivado del solapamiento entre victimización presencial y en línea. Las casillas de un mismo filtro se combinan con «o» y los distintos filtros se combinan con «y». Sin casillas marcadas en un filtro demográfico se conserva toda la muestra, incluidos los valores que faltan en ese filtro.
- La gráfica separa las categorías marcadas. Ordena los niveles según el cuestionario, en sentido inverso o según los marques. El orden se conserva al exportar. El denominador de cada porcentaje incluye todas las respuestas válidas del grupo aunque ocultes una categoría. Los indicadores binarios comparan ambas respuestas. Los numéricos admiten una media o un umbral.
- Las escalas de 0 a 10 se pueden mostrar por tramos excluyentes (menos de 5, de 5 a menos de 10 y exactamente 10), por dos tramos con un corte a elegir o como media. Los cortes son descriptivos. En distribuciones completas, el redondeo por restos mayores permite que las etiquetas sumen el 100 % dentro de cada grupo. Los cálculos conservan los valores sin redondear.
- Se omiten vacíos y «No aplica». Las diferencias se calculan antes del redondeo. El explorador oculta grupos con menos de diez respuestas y omite la comparación binaria si falta una base suficiente, una cautela de visualización que no sustituye las reglas de uso.
- Los filtros del estudio 07 son propios. Desde 07, «Infografías» abre la comparación de gasto en cajas y riesgo de juego con el sexo elegido. Los gráficos originales conservan la muestra de sus informes.
- Los datos comprimidos en `panel/encuesta.js` son la misma encuesta anónima del repositorio. Se procesan en el navegador. No publiques los archivos fuera de los usos autorizados.

### Infografías y sitio estático

En `#analisis` elige una plantilla de 06, 07 u 08, o parte de un perfil. Para ver baja, media y alta simultáneamente, elige «Satisfacción vital por sexo». La vista previa explica el primer cálculo con recuentos reales. Las plantillas se recalculan con los filtros de la página. Los enlaces a los estudios y los SVG generales conservan la muestra original.

La raíz funciona como sitio estático con rutas relativas. Para preparar una carpeta independiente, ejecuta `python panel/sitio.py`. El contenido de `dist/` incluye la portada, los módulos, el estudio 07 y los recursos de 06 y 08. El navegador hace los cálculos y genera las descargas sin backend.

**Uso restringido a CodeGym.** El paquete contiene datos de la encuesta en el navegador aunque no incluya los CSV. No hagas público el sitio sin autorización para difundirlos. El proyecto no activa despliegues automáticos.

### Estructura

| Ruta | Contenido |
|---|---|
| `data/` | Encuesta y diccionario |
| `notebooks/` | Scripts de análisis por estudio |
| `panel/` | Interfaz, filtros, plantillas, exportaciones y compilación del sitio |
| `resultados/` | Informes y figuras de 06, 07, 08 e infografías |
| `tests/` | Pruebas del HTML local y del sitio estático |

### Regeneración y pruebas

Desde la raíz, ejecuta `python panel/preparar.py` para reconstruir el paquete de datos tras actualizar los CSV y `node panel/07/generar.mjs` para regenerar el estudio 07. El análisis complementario de 08 necesita SciPy además de pandas y matplotlib.

Las pruebas de navegador requieren Node.js, Playwright Core y Edge instalado. Con `npm install --no-save --no-package-lock playwright-core` y `node tests/panel.cjs` se comprueban navegación, filtros, datos y exportaciones. Para regenerar los SVG ejecuta `node tests/panel.cjs ruta_de_salida --export` con una carpeta de pruebas existente. Los SVG quedan en `resultados/infografias/`. Después de generar `dist/`, ejecuta `python tests/estatico.py` para probar el sitio bajo la ruta `/codegym-datos-alumnado/` con un servidor local temporal.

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
