# Tarea 06 · Bullying y cyberbullying: solapamiento y calidad de vida

Análisis de la muestra `data/microdatos.csv` (11.435 estudiantes de 5º de Primaria a FP de grado medio) para el reto [issues/06.md](../issues/06.md).

## Cómo reproducir

Ejecutar desde la raíz del repositorio:

```bash
.venv/bin/python src/bullying.py
```

El script imprime las tablas resumen por consola y genera tres gráficas en `output/`.

---

## Visualizaciones

### 1. Solapamiento de victimización por curso y sexo

![Solapamiento de victimización presencial y online por curso y sexo](../output/06_bullying_solapamiento.png)

### 2. Calidad de vida media según solapamiento

![Calidad de vida media según perfil de victimización](../output/06_calidad_vida.png)

### 3. Cruce de perfiles (bullying × cyberbullying)

![Cruce de perfiles de bullying y cyberbullying](../output/06_cruce_perfiles.png)

---

## 3 conclusiones prudentes

1. **La victimización online rara vez aparece aislada:** el 6,5 % del alumnado (`n = 748`) refiere haber sufrido **ambos** tipos de victimización en la última semana frente a solo un 2,0 % (`n = 229`) en *solo cyberbullying*. En otras palabras, en esta muestra aproximadamente 3 de cada 4 estudiantes con cribado positivo de cyberbullying también presentan victimización presencial.
2. **Diferencias descriptivas por curso y sexo:** el porcentaje en el grupo *Ambos* alcanza sus valores más altos en **3º ESO (8,6 %)** y **FP (7,9 %)**, y es mayor en chicos (**8,1 %**) que en chicas (**4,8 %**), mientras que *Solo bullying* es muy similar en ambos sexos (20,7 % frente a 20,4 %).
3. **Asociación clara con menor calidad de vida:** la puntuación media en `CALIDAD_VIDA` (KIDSCREEN-27, 0–10) desciende de **7,35** en el grupo *Ninguno* (`n = 8.106`) a **6,86** en *Solo cyberbullying* (`n = 229`), **6,58** en *Solo bullying* (`n = 2.352`) y **6,20** en *Ambos* (`n = 748`). Se trata de una **asociación descriptiva**, no de una relación causal demostrada.

---

## Limitaciones explícitas

- **Cribados, no diagnósticos:** las variables de bullying (`EBIP-Q`) y cyberbullying (`ECIP-Q`) reflejan cribados semanales autoinformados; no sustituyen evaluaciones profesionales ni protocolos escolares.
- **Sin pesos muestrales:** los resultados describen únicamente esta muestra y no son extrapolables al conjunto de la población escolar.
- **Anonimización y registros sintéticos:** un porcentaje reducido de filas es sintético y se han eliminado combinaciones poco frecuentes edad × curso (k-anonimato). Además, `SEXO` presenta un 1,5 % de valores perdidos (`n = 167`, «Prefiero no contestar»).
- **Asociación, no causalidad:** el diseño transversal impide determinar dirección causal ni controlar factores contextuales no incluidos en este análisis.
- **Nota del diccionario:** la etiqueta `Vívctimas agresoras` en `data/diccionario.csv` contiene una errata tipográfica heredada en los ejes generados directamente desde el diccionario.

---

## Revisión ética

- [x] Sin intentos de reidentificación de personas ni centros; solo resultados agregados.
- [x] Lenguaje prudente y no alarmista; sin rankings ni juicios sobre grupos o cursos.
- [x] Se especifica que son cribados autoinformados y no diagnósticos.
- [x] Se indica que los hallazgos expresan **asociación**, no causalidad.
- [x] Se documentan los datos sin pesos y el carácter parcialmente sintético de la muestra.
