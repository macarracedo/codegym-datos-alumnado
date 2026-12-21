# Infografía · Perfiles y datos clave

Infografía en PDF de 2 páginas (formato A4) generada a partir de `data/microdatos.csv` para presentar perfiles agregados y relaciones clave sobre pantallas, redes y bienestar en el alumnado.

## Archivos

- [`infografia_perfiles_y_datos_clave.pdf`](infografia_perfiles_y_datos_clave.pdf): infografía lista para ver, compartir o imprimir.
- [`generar_infografia.py`](generar_infografia.py): script reproducible que calcula todas las cifras desde `data/microdatos.csv` y genera el PDF.

## Contenido de la infografía

1. **Panorama general:** tenencia de móvil con Internet, acceso a pornografía, uso del móvil de madrugada y calidad de vida media.
2. **Perfil 1 · Convivencia y bullying por edades:** acceso a pornografía y edad media de primer contacto segmentados por franja de edad (`10–11`, `12–13`, `14–15` y `16–17 años`) comparando alumnado con agresión semanal frente al resto, más impacto en víctimas.
3. **Perfil 2 · Hábitos nocturnos:** gradiente de malestar emocional (cribado), uso problemático de redes (SMD-9) y calidad de vida según el uso del móvil de madrugada.
4. **Perfil 3 · Tiempo en redes y cribado SMD-9:** curva de escalada por horas diarias entre semana (`<1 h` a `Todo el día`) y mosaico de señales asociadas al cribado positivo (`×3,1` malestar emocional, `×2,1` móvil de madrugada, `×1,9` victimización escolar, `−1,3` puntos en calidad de vida).
5. **Perfil 4 · Cajas de botín y apuestas (Secundaria):** relación descriptiva con riesgo de juego (cribado PGSI) y apuestas online.
6. **Factor protector · Normas familiares (Secundaria):** menor uso nocturno, menor acceso a pornografía y mejor calidad de vida media cuando existen normas claras de tiempo de móvil.

## Cómo regenerar el PDF

```bash
python3 infografia/generar_infografia.py
```

## Limitaciones y revisión ética

- **Asociación, no causalidad:** las relaciones mostradas son descriptivas en una encuesta transversal.
- **Cribados, no diagnósticos:** malestar emocional, SMD-9 y PGSI son indicadores de cribado, no diagnósticos clínicos.
- **Muestra sin ponderar:** encuesta autoinformada de un único territorio que incluye un porcentaje reducido de registros sintéticos.
- **Resultados agregados:** no permiten sacar conclusiones sobre personas ni centros concretos.
