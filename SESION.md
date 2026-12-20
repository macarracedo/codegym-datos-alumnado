# Estructura de la sesión de CodeGym (≈ 5 h)

| Hora | Bloque | Objetivo | Resultado |
|---|---|---|---|
| 0:00 | Bienvenida (15′) | Contexto de la encuesta, reglas de uso de datos sensibles, código de conducta | Todo el mundo ha leído el README |
| 0:15 | **1 · Data Understanding** (45′) | Conocer el dataset antes de proponer nada | Cada persona sabe qué hay, qué falta y qué no se puede concluir |
| 1:00 | **2 · Tareas propuestas** (15′) | Presentar el catálogo de retos ([TAREAS.md](TAREAS.md) / issues) | Lista de retos a la vista |
| 1:15 | **3 · Brainstorming** (30′) | Nuevas preguntas e ideas; votación | Top 5–8 retos (issues etiquetados `votado`) |
| 1:45 | **4 · Formación de equipos** (15′) | Equipos de 3–5 con perfiles mixtos (datos, diseño, dominio) | Cada equipo con un reto, un nombre y un canal |
| 2:00 | **5 · Sprint 1** (60′) | Primer resultado mínimo | Pregunta concreta + primer análisis o prototipo |
| 3:00 | Revisión del sprint 1 (15′) | 2′ por equipo: qué tenemos, qué bloquea | Ajuste del alcance |
| 3:15 | Descanso (15′) | | |
| 3:30 | **6 · Sprint 2** (60′) | Completar y pulir | Resultado presentable + README del equipo |
| 4:30 | **7 · Cierre** (30′) | Demos de 3′, aprendizajes, siguientes pasos | Pull requests enlazados a sus issues |

## 1 · Data Understanding (45′)

Por parejas, con `notebooks/01_data_understanding.py` y el `data/diccionario.csv`:

1. **Estructura** (10′): filas, columnas, bloques temáticos, tipos de variable, primaria vs. secundaria.
2. **Calidad** (10′): valores perdidos por bloque y por curso; ¿qué variables solo tienen dato en secundaria?
3. **Distribuciones** (15′): sociodemográficas (sexo, edad, curso) y 3 métricas a elegir.
4. **Puesta en común** (10′): cada pareja comparte 1 hallazgo y 1 duda. Se anotan las dudas en un issue
   `preguntas-sobre-los-datos`.

Recordatorio: son cribados, sin pesos y de un solo territorio.

## 3 · Brainstorming (30′)

- 10′ en silencio: cada persona escribe preguntas en *post-its* (o en un issue): «¿Qué relación hay entre…?»,
  «¿Cómo explicarías… a una familia?».
- 10′ agrupar por temas y fusionar con las tareas propuestas.
- 10′ votación (3 votos por persona). Las más votadas se etiquetan `votado`.

## 4 · Formación de equipos (15′)

- Cada persona se apunta a un reto votado (máx. 5 por equipo, mín. 3).
- Roles sugeridos: *facilitador/a* (tiempo y alcance), *datos* (limpieza y análisis), *comunicación*
  (visualización y relato), *revisión ética* (lenguaje, riesgo de reidentificación, conclusiones prudentes).
- Cada equipo crea una rama `equipo-<nombre>` y se asigna su issue.

## 5–6 · Sprints

| | Sprint 1 (60′) | Sprint 2 (60′) |
|---|---|---|
| Inicio (5′) | Reformular el reto como **una pregunta concreta** y definir «hecho» | Repasar lo aprendido en la revisión |
| Trabajo (45′) | Análisis exploratorio o prototipo mínimo | Completar, validar, visualizar y documentar |
| Cierre (10′) | Commit + comentario en el issue: avance y bloqueos | Pull request con README del equipo |

Checklist de «hecho»: código que se ejecuta de principio a fin · gráfico(s) con título y fuente ·
3–5 conclusiones prudentes · limitaciones explícitas · revisión ética hecha.

## 7 · Cierre (30′)

- Demos de 3′ por equipo (pregunta → método → resultado → limitación).
- Ronda de aprendizajes: qué funcionó, qué no, qué haríamos con más tiempo o más datos.
- Siguientes pasos: issues abiertos para continuar y feedback de la sesión.
