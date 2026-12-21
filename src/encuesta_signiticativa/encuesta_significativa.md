# Encuesta Significativa: Análisis y Propuesta de Reducción

Este documento resume el análisis del dataset original (`data/microdatos.csv`, 11.435 alumnos × 179 variables; descrito en `data/diccionario.csv`) con el objetivo de **diseñar una encuesta mucho más corta y significativa**, manteniendo las preguntas con mayor valor informativo y eliminando redundancias o ítems que apenas aportan señal.

- **Original:** 179 variables en el dataset → **150 preguntas directas** (`es_calculada = n`) + **29 variables calculadas/cribados** (`es_calculada = s`).
- **Propuesta reducida:** **30 preguntas directas** (**−80%** de longitud), conservando los indicadores con mayor asociación real con el bienestar y los principales riesgos digitales.

---

## 1. Qué preguntas hay realmente en el dataset original

Antes de recortar, conviene entender cómo se reparten las **179 columnas**:

### A. Preguntas directas (150 ítems)

| Bloque | Nº ítems | Qué preguntan originalmente |
|---|---:|---|
| **Sociodemográficas** | 3 | `SEXO`, `EDAD`, `CURSO`. |
| **Teléfono móvil** | 6 | Tenencia de móvil propio (`MÓVIL_PROPIO`), edad del primero (`EDAD_PRIMER_MÓVIL`), dormir con él (`DUERME_MÓVIL`), uso de madrugada (`MÓVIL_MADRUGADA`), llevarlo a clase (`MÓVIL_CLASE`) y mirarlo en clase (`USAN_MÓVIL_CLASE`). |
| **Redes sociales** | 30 | Checklist de **18 redes concretas** (`INSTAGRAM`, `TIKTOK`, `FACEBOOK`, `PINTEREST`, `PEOPLE`, `ASKFM`, `TELEGRAM`, `YOUTUBE`, `WHATSAPP`, `TINDER`, `TUMBLR`, `BEREAL`, `WECHAT`, `TWITCH`, `BUMBLE`, `TWITTER`, `SNAPCHAT`, `OTRAS`), tener varios perfiles (`VARIOS_PERFILES`), perfil público (`PERFIL_PÚBLICO`), tiempo entre semana y fin de semana (`TIEMPO_RRSS_SEMANAL`, `TIEMPO_RRSS_FINDE`), 3 hábitos de publicación (`HÁBITOS_REDES1..3`) y 5 ítems de desconexión digital (`DESCONEXIÓN1..5`, solo secundaria). |
| **Influencers** *(solo secundaria)* | 8 | Si sigue influencers (`SEGUIR_INFLUENCER`), 5 ítems de consumo e implicación emocional (`INFLUENCER1..5`), aspiración (`ASPIRACIÓN_INFLUENCER`) y dedicación (`DEDICACIÓN_INFLUENCER`). |
| **Sexting y contacto con desconocidos** | 7 | 4 ítems de sexting —recibir/enviar mensajes o imágenes eróticas (`SEXTING_01..04`)— y 3 de contacto con desconocidos —hablar, aceptar y quedar en persona (`CONTACTO_D01..03`). |
| **Pornografía** | 6 | Si ha visto alguna vez (`PORNO_01`), edad del primer contacto (`PORNO_02`), facilidad de acceso (`PORNO_03`), acceso intencionado/accidental (`PORNO_04`), frecuencia (`PORNO_05`) y percepción de trato desigual (`PORNO_TRATO`, solo secundaria). |
| **OnlyFans** *(solo secundaria)* | 2 | Si conoce la plataforma (`ONLYFANS_01`) y si conoce a alguien que haya ganado dinero en ella (`ONLYFANS_02`). |
| **Educación afectivo-sexual** | 3 | Si la recibió en el centro (`EDU_SEXUAL_01`), si le gustaría recibir más (`EDU_SEXUAL_02`) y si se habla de sexualidad en casa (`EDU_SEXUAL_03`). |
| **Videojuegos** | 50 | Tenencia de consola (`CONSOLA`), edad primera consola (`EDAD_PRIMERA_CONSOLA`), frecuencia (`FRECUENCIA_JUEGO`), horas semanales (`HORAS_SEMANALES_VIDEOJUEGOS`), **5 dispositivos** (`DISPOSITIVO_*`), checklist de **37 títulos concretos** (`VG01_BRAWLSTARS`… `VG37_OTROS`), gasto en juegos (`GASTO_VIDEOJUEGOS`), micropagos (`MICROPAGOS`), gasto en lootboxes (`GASTO_LOOTBOX`) y lootboxes gratis (`FREE_LOOTBOX`). |
| **Juego y apuestas** *(solo secundaria)* | 25 | Apuestas presenciales (`JUEGO_PRESENCIAL`), online (`JUEGO_ONLINE`), percepción de facilidad de ganar (`PROBABILIDAD_GANAR_JUEGO`), y **22 sub-ítems condicionales** (DNI, gasto, ganancias, con quién apuesta, canales online, medios de pago y motivaciones) que solo responde el 4–8% que apuesta. |
| **Mediación parental** | 10 | 7 ítems de normas y supervisión (`NORMAS_01..07`: límites de móvil, videojuegos, Internet, redes, contraseñas y charlas de riesgos), 2 de conflicto (`NORMAS_08` discusiones, `NORMAS_09` castigos) y 1 de ejemplo familiar (`NORMAS_10` uso del móvil en las comidas). |

### B. Variables calculadas y cribados (29 columnas)

No son preguntas directas del CSV, sino puntuaciones ya calculadas a partir de otras variables o de escalas validadas (cuyos ítems originales no están incluidos en el dataset):
- **Bienestar y calidad de vida (7):** `CALIDAD_VIDA` y 5 subescalas (KIDSCREEN-27) + `NIVELES_SATISFACCIÓN`.
- **Salud mental — cribados (5):** `MALESTAR_EMOCIONAL`, `ANSIEDAD`, `DEPRESIÓN`, `SOMATIZACIÓN` (BSI-18) y `RIESGO_SUICIDA` (Paykel, solo secundaria).
- **Violencia y acoso (8):** bullying (`EBIP-Q`), cyberbullying (`ECIP-Q`), violencia filioparental y ciberviolencia en pareja.
- **Usos problemáticos — cribados (4):** `SOCIAL_MEDIA_DISORDER` (SMD-9), `TRASTORNO_USO_VIDEOJUEGOS` (IGD), `USO_PROBLEMÁTICO_PORNO` (BPS) y `JUEGO_PROBLEMÁTICO` (PGSI).
- **Derivadas simples (5):** `NIVEL_EDUCATIVO`, `REGISTRADO_ALGUNA_RS`, `REGISTRADO_3RS`, `VIDEOJUEGOS_VIOLENTOS` y `VIDEOJUEGOS_PEGI18`.

---

## 2. Análisis sencillo: por qué hemos seleccionado estas preguntas

Para decidir qué mantener y qué descartar de las 150 preguntas directas, aplicamos **cuatro fundamentos estadísticos y de diseño de encuestas**:

### Fundamento 1 · Varianza y prevalencia (eliminar preguntas cuasi-constantes)
Una pregunta donde casi todo el alumnado marca la misma respuesta aporta muy poca información discriminativa:
- **6 redes sociales** tienen menos de un 2,5% de usuarios (`ASKFM` 0,35%, `BUMBLE` 0,35%, `PEOPLE` 0,41%, `TUMBLR` 1,23%, `TINDER` 1,37%, `WECHAT` 2,23%).
- **10 videojuegos** tienen menos de un 5% de jugadores (`VG30_FINALFANTASY` 2,7% hasta `VG27_GODOFWAR` 4,9%) y `DISPOSITIVO_OTROS` un 5,0%.
- En sentido contrario, `SEGUIR_INFLUENCER` la marca el 78,7% y `YOUTUBE` el 81,1%, por lo que apenas distinguen perfiles.

### Fundamento 2 · Redundancia y colinealidad (fusionar preguntas que miden lo mismo)
Detectamos pares y bloques con correlaciones de Spearman muy altas ($|r| \ge 0{,}55$) que alargan el cuestionario sin añadir información nueva:
- `EDAD` y `CURSO` ($r = 0{,}971$) → basta con `CURSO`.
- `TIEMPO_RRSS_SEMANAL` y `TIEMPO_RRSS_FINDE` ($r = 0{,}761$) → se unifican en una sola pregunta de uso diario habitual.
- `NORMAS_01..06` ($r = 0{,}51\text{–}0{,}72$ entre sí) → seis preguntas muy solapadas.
- `SEXTING_01..04` ($r = 0{,}59\text{–}0{,}67$) → se resumen en 2 ítems (recibir vs. enviar contenido erótico).
- `DESCONEXIÓN1` y `DESCONEXIÓN2` ($r = 0{,}644$); `CONSOLA` y `DISPOSITIVO_CONSOLA` ($r = 0{,}604$); `FRECUENCIA_JUEGO` y `HORAS_SEMANALES_VIDEOJUEGOS` ($r = 0{,}564$); `GASTO_VIDEOJUEGOS` / `MICROPAGOS` / `GASTO_LOOTBOX` ($r \approx 0{,}55$).

### Fundamento 3 · Asociación real controlando por `CURSO` y `SEXO` (evitar falsas asociaciones)
En bruto, muchas preguntas parecen relacionarse con `CALIDAD_VIDA`, pero solo porque dependen de la edad o el sexo (la calidad de vida disminuye en cursos superiores y difiere entre chicos y chicas). Al calcular la **correlación parcial ajustando por `CURSO` y `SEXO`** frente a los 9 indicadores clave de bienestar y riesgo:
- **Listas de plataformas y juegos pierden peso:** los 37 videojuegos individuales y los 5 dispositivos caen casi todos por debajo de $|r_{\text{parcial}}| < 0{,}08$ (además, los títulos quedan obsoletos rápido). Lo mismo pasa con la lista de 18 redes sociales ($|r_{\text{parcial}}| \le 0{,}11$). **Importa mucho más *cómo y cuánto* usan las pantallas que *qué app o juego concreto* tienen.**
- **En mediación parental, pesa más el conflicto y el ejemplo que las normas:** `NORMAS_01..07` caen a $|r_{\text{parcial}}| = 0{,}029\text{–}0{,}062$, mientras que las discusiones (`NORMAS_08`, 0,170), los castigos (`NORMAS_09`, 0,143) y que la familia use el móvil en las comidas (`NORMAS_10`, 0,129) mantienen una asociación clara.
- **Bloques con muy baja asociación global:** `EDU_SEXUAL_01..03` ($0{,}035\text{–}0{,}088$), `SEGUIR_INFLUENCER` (0,042), `INFLUENCER1` (0,074) y `PORNO_TRATO` (0,060).
- **Qué sí mantiene asociación consistente:** apuestas (`0,16–0,63`), consumo/frecuencia de pornografía (`0,30–0,31`), contacto con desconocidos y sexting (`0,15–0,21`), micropagos/lootboxes (`0,15–0,20`), tiempo en redes (`0,17–0,18`), uso del móvil de madrugada (`0,176`), discusiones familiares (`0,170`) y capacidad de desconexión (`0,159`).

### Fundamento 4 · Calidad de respuesta y carga para el alumnado
- `PORNO_04` tiene un **28,2% de «No lo sé»** y baja señal ($0{,}080$), por lo que se descarta.
- En **Juego y apuestas**, 21 de las 25 preguntas tienen entre un **92,3% y un 95,9% de valores perdidos** porque solo aplican a quien apuesta; basta con mantener las preguntas filtro y el gasto condicional.

---

## 3. Propuesta final: las 30 preguntas con las que nos quedamos

Esta propuesta reduce las **150 preguntas directas a 30** (21 para todo el alumnado + 9 específicas de secundaria o condicionales).

### Bloque 1 · Sociodemográficas (2 preguntas)
1. **Curso actual** (`CURSO`) — *5º Primaria, 6º Primaria, 1º ESO, 2º ESO, 3º ESO, 4º ESO, Bachillerato, FP.* *(Todo el alumnado)*
2. **Sexo** (`SEXO`) — *Hombre / Mujer / Prefiero no contestar.* *(Todo el alumnado)*

### Bloque 2 · Uso del teléfono móvil (4 preguntas)
3. **¿Tienes teléfono móvil propio con acceso a Internet?** (`MÓVIL_PROPIO`) — *Sí / No.* *(Todo el alumnado; actúa como filtro)*
4. **¿Duermes con el móvil en tu habitación?** (`DUERME_MÓVIL`) — *Nunca o casi nunca / Alguna vez al mes / Alguna vez a la semana / Todos o casi todos los días.* *(Todo el alumnado)*
5. **¿Usas el móvil de madrugada (cuando ya deberías estar durmiendo)?** (`MÓVIL_MADRUGADA`) — *Misma escala de 4 opciones.* *(Todo el alumnado)*
6. **¿Miras o usas el móvil durante las clases?** (`USAN_MÓVIL_CLASE`) — *Misma escala de 4 opciones.* *(Todo el alumnado)*

### Bloque 3 · Redes sociales y desconexión (6 preguntas)
7. **¿Cuánto tiempo al día sueles pasar en redes sociales de media?** *(Fusión de `TIEMPO_RRSS_SEMANAL` y `TIEMPO_RRSS_FINDE`)* — *No uso / Menos de 1 h / 1–2 h / 2–3 h / 3–5 h / Más de 5 h.* *(Todo el alumnado)*
8. **¿Tienes más de un perfil o cuenta en alguna red social?** (`VARIOS_PERFILES`) — *Sí / No.* *(Todo el alumnado)*
9. **¿Tienes algún perfil público (visible para cualquier persona)?** (`PERFIL_PÚBLICO`) — *Sí / No.* *(Todo el alumnado)*
10. **¿Participas en retos virales o subes contenidos propios buscando interacción?** *(Síntesis de `HÁBITOS_REDES1` y `HÁBITOS_REDES3`)* — *Nunca o casi nunca / Alguna vez al mes / Alguna vez a la semana / Todos o casi todos los días.* *(Todo el alumnado)*
11. **¿Evitas que el móvil se vuelva demasiado importante en tu día a día?** (`DESCONEXIÓN3`) — *Sí / No.* *(Secundaria)*
12. **¿Sientes que decides tú cuándo te pueden contactar por el móvil?** (`DESCONEXIÓN4`) — *Sí / No.* *(Secundaria)*

### Bloque 4 · Influencers (2 preguntas · *solo secundaria*)
13. **¿Echas de menos a algún/a influencer cuando deja de publicar?** (`INFLUENCER4`) — *Nunca o casi nunca / Alguna vez al mes / Alguna vez a la semana / Todos o casi todos los días.* *(Secundaria)*
14. **¿Interactuar con influencers (comentar, etiquetar o seguirles) te ayuda a mostrarte como eres?** *(Síntesis de `INFLUENCER2` y `INFLUENCER5`)* — *Misma escala de 4 opciones.* *(Secundaria)*

### Bloque 5 · Sexting y contacto con desconocidos (4 preguntas)
15. **¿Has hablado o aceptado solicitudes de personas desconocidas por Internet?** *(Síntesis de `CONTACTO_D01` y `CONTACTO_D02`)* — *Nunca / Alguna vez en la vida / Último año / Último mes.* *(Todo el alumnado)*
16. **¿Has quedado en persona con alguien que conociste por Internet?** (`CONTACTO_D03`) — *Misma escala de 4 opciones.* *(Todo el alumnado)*
17. **¿Has recibido mensajes o imágenes de contenido erótico o sexual?** *(Fusión de `SEXTING_01` y `SEXTING_03`)* — *Misma escala de 4 opciones.* *(Todo el alumnado)*
18. **¿Has enviado mensajes o imágenes propias de contenido erótico o sexual?** *(Fusión de `SEXTING_02` y `SEXTING_04`)* — *Misma escala de 4 opciones.* *(Todo el alumnado)*

### Bloque 6 · Pornografía (2 preguntas)
19. **¿Has visto pornografía alguna vez?** (`PORNO_01`) — *Sí / No.* *(Todo el alumnado; actúa como filtro)*
20. **Si respondiste Sí: ¿con qué frecuencia consumes pornografía?** (`PORNO_05`) — *Nunca o casi nunca / Alguna vez al año / Alguna vez al mes / Alguna vez a la semana / Casi todos los días o más.* *(Condicional a pregunta 19)*

### Bloque 7 · Videojuegos (4 preguntas)
21. **¿Con qué frecuencia juegas a videojuegos?** (`FRECUENCIA_JUEGO`) — *Nunca o casi nunca / Alguna vez al mes / Alguna vez a la semana / Todos o casi todos los días.* *(Todo el alumnado; actúa como filtro)*
22. **¿Sueles jugar a videojuegos con contenido violento o clasificados PEGI 18?** *(Sustituye la lista de 37 títulos, conservando `VIDEOJUEGOS_VIOLENTOS` / `VIDEOJUEGOS_PEGI18`)* — *Sí / No.* *(Condicional a pregunta 21)*
23. **¿Cuánto dinero gastas al mes en micropagos dentro de videojuegos (skins, monedas, pases)?** (`MICROPAGOS`) — *Nada / Menos de 10 € / 11–30 € / 31–50 € / Más de 50 €.* *(Condicional a pregunta 21)*
24. **¿Cuánto dinero gastas al mes en cajas de botín (loot boxes)?** (`GASTO_LOOTBOX`) — *Misma escala de gasto.* *(Secundaria, condicional a pregunta 21)*

### Bloque 8 · Juego y apuestas (3 preguntas · *solo secundaria*)
25. **¿Has apostado dinero de forma presencial o por Internet (casas de apuestas, apps, videojuegos, etc.)?** *(Fusión de `JUEGO_PRESENCIAL` y `JUEGO_ONLINE`)* — *No, nunca / Sí, hace más de un año / Sí, en el último año / Sí, en los últimos 30 días.* *(Secundaria)*
26. **¿Crees que es fácil ganar dinero apostando?** (`PROBABILIDAD_GANAR_JUEGO`) — *Nada probable / Poco probable / Bastante probable / Muy probable.* *(Secundaria)*
27. **Si has apostado: ¿cuánto dinero gastas al mes en apuestas?** (`GASTO_JUEGO`) — *Nada / Menos de 10 € / 11–30 € / 31–50 € / Más de 50 €.* *(Secundaria, condicional a pregunta 25)*

### Bloque 9 · Clima familiar y mediación parental (3 preguntas)
28. **¿Con qué frecuencia hay discusiones en casa por el uso de pantallas?** (`NORMAS_08`) — *Nunca o casi nunca / A veces / A menudo / Siempre o casi siempre.* *(Todo el alumnado)*
29. **¿Con qué frecuencia recibes castigos relacionados con el uso de pantallas?** (`NORMAS_09`) — *Misma escala de 4 opciones.* *(Todo el alumnado)*
30. **¿Con qué frecuencia tu familia usa el móvil durante las comidas?** (`NORMAS_10`) — *Misma escala de 4 opciones.* *(Todo el alumnado)*

> **Nota sobre los bloques de bienestar, salud mental y acoso:** si la encuesta también necesita medir bienestar, malestar emocional o acoso (que en el dataset vienen ya calculados), se recomienda añadir **versiones breves validadas** en lugar de los cuestionarios completos originales (por ejemplo, **KIDSCREEN-10** en lugar de KIDSCREEN-27, y ítems breves de cribado de bullying/cyberbullying).

---

## 4. Limitaciones y consideraciones éticas

- **Asociación, no causalidad:** la selección se basa en asociaciones estadísticas en una encuesta transversal autoinformada; no implica relación causa-efecto.
- **Cribados, no diagnósticos:** las variables de salud mental y usos problemáticos empleadas como referencia son cribados poblacionales, nunca diagnósticos clínicos.
- **Muestra no ponderada y parcialmente sintética:** los resultados describen esta muestra concreta (sin pesos poblacionales y con un pequeño porcentaje de registros sintéticos para proteger la privacidad).
- **Criterio descriptivo:** eliminar un ítem por baja correlación con bienestar no impide reincorporarlo si el equipo necesita medirlo por un objetivo descriptivo o educativo concreto (por ejemplo, `EDU_SEXUAL_02` para planificar talleres escolares).
