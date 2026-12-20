# Estructura de la sesión de CodeGym (≈ 2 h 30′)

| Hora | Bloque | Objetivo | Resultado |
|---|---|---|---|
| 0:00 | Bienvenida (10′) | Contexto, reglas de uso de datos sensibles, código de conducta | Todo el mundo ha leído el README |
| 0:10 | **1 · Data Understanding** (25′) | Conocer el dataset antes de proponer nada | Cada persona sabe qué hay, qué falta y qué no se puede concluir |
| 0:35 | **2 · Tareas propuestas** (5′) | Presentar el catálogo de retos ([TAREAS.md](TAREAS.md) / issues) | Lista de retos a la vista |
| 0:40 | **3 · Brainstorming** (15′) | Nuevas preguntas e ideas; votación | Top 4–6 retos (issues etiquetados `votado`) |
| 0:55 | **4 · Formación de equipos** (5′) | Equipos de 3–5 con perfiles mixtos | Cada equipo con un reto y un nombre |
| 1:00 | **5 · Sprint 1** (35′) | Primer resultado mínimo | Pregunta concreta + primer análisis o prototipo |
| 1:35 | Revisión + descanso (10′) | 1′ por equipo: qué tenemos, qué bloquea | Ajuste del alcance |
| 1:45 | **6 · Sprint 2** (30′) | Completar y pulir | Resultado presentable + README del equipo |
| 2:15 | **7 · Cierre** (15–20′) | Demos de 2′, aprendizajes, siguientes pasos | Pull requests enlazados a sus issues |

Total: 2 h 30′ (2 h 35′ con un cierre largo). Para ajustarlo a **2 h**: Data Understanding 20′, brainstorming 10′ y sprints de 25′.

## 1 · Data Understanding (25′)

Por parejas, con `notebooks/01_data_understanding.py` y el `data/diccionario.csv`:

1. **Estructura y calidad** (10′): filas, columnas, bloques temáticos, primaria vs. secundaria y valores perdidos.
2. **Distribuciones** (10′): sociodemográficas (sexo, edad, curso) y 2 métricas a elegir.
3. **Puesta en común** (5′): 3–4 parejas comparten un hallazgo o una duda. Las dudas van al issue
   «Preguntas sobre los datos».

Recordatorio: son cribados, sin pesos, de un solo territorio y con un porcentaje reducido de registros sintéticos.

## 3 · Brainstorming (15′)

- 5′ en silencio: cada persona escribe preguntas en *post-its* (o en un issue).
- 5′ agrupar por temas y fusionar con las tareas propuestas.
- 5′ votación (2 votos por persona). Las más votadas se etiquetan `votado`.

## 4 · Formación de equipos (5′)

- Cada persona se apunta a un reto votado (3–5 por equipo).
- Roles sugeridos: *facilitador/a* (tiempo y alcance), *datos*, *comunicación* (visualización y relato) y
  *revisión ética* (lenguaje, riesgo de reidentificación, conclusiones prudentes).
- Cada equipo crea una rama `equipo-<nombre>` y se asigna su issue.

## 5–6 · Sprints

| | Sprint 1 (35′) | Sprint 2 (30′) |
|---|---|---|
| Inicio (3′) | Reformular el reto como **una pregunta concreta** y definir «hecho» | Repasar lo aprendido en la revisión |
| Trabajo | Análisis exploratorio o prototipo mínimo (27′) | Completar, visualizar y documentar (22′) |
| Cierre (5′) | Commit + comentario en el issue: avance y bloqueos | Pull request con README del equipo |

Checklist de «hecho»: código que se ejecuta de principio a fin · gráfico(s) con título · 3 conclusiones
prudentes · limitaciones explícitas · revisión ética hecha.

## 7 · Cierre (15–20′)

- Demos de 2′ por equipo (pregunta → resultado → limitación).
- Ronda rápida de aprendizajes y siguientes pasos: issues abiertos para continuar y feedback de la sesión.
