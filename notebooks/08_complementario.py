"""
Issue #08 · Educación afectivo-sexual y pornografía
Análisis descriptivo agregado por curso y sexo (muestra sin ponderar).
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Rutas relativas al archivo actual (funciona desde cualquier directorio)
RAIZ_REPO = Path(__file__).resolve().parents[1]
CARPETA_ACTUAL = RAIZ_REPO / "resultados/08_educacion/complementario"
CARPETA_ACTUAL.mkdir(parents=True, exist_ok=True)
RUTA_DATOS = RAIZ_REPO / "data" / "microdatos.csv"

# ---------------------------------------------------------------------------
# 1. Carga y selección de variables
# ---------------------------------------------------------------------------
df = pd.read_csv(RUTA_DATOS, sep=";")

cols = [
    "SEXO",
    "EDAD",
    "CURSO",
    "EDAD_PRIMER_MÓVIL",  # Edad del primer móvil con Internet
    "EDU_SEXUAL_01",      # Recibió educación afectivo-sexual en el centro (curso anterior)
    "EDU_SEXUAL_02",      # Le gustaría recibir más educación afectivo-sexual
    "EDU_SEXUAL_03",      # Se habla de sexualidad en casa
    "PORNO_01",           # Ha visto pornografía alguna vez
    "PORNO_02",           # Edad del primer contacto con pornografía (solo si PORNO_01 == 1)
    "PORNO_04",           # Primer acceso intencionado o sin buscarlo (solo si PORNO_01 == 1)
]
datos = df[cols].copy()

print(f"Registros totales: {len(datos):,} | Columnas seleccionadas: {datos.shape[1]}")
print("\n% de valores perdidos por variable:")
print((datos.isna().mean() * 100).round(1).to_string())

# ---------------------------------------------------------------------------
# 2. Etiquetas legibles y orden de categorías
# ---------------------------------------------------------------------------
mapa_sexo = {0: "Hombre", 1: "Mujer"}
mapa_curso = {
    0: "5º Prim",
    1: "6º Prim",
    2: "1º ESO",
    3: "2º ESO",
    4: "3º ESO",
    5: "4º ESO",
    6: "Bachillerato",
    8: "FP",
}
mapa_si_no = {0: "No", 1: "Sí"}
mapa_casa = {0: "Nunca/casi nunca", 1: "Ocasionalmente", 2: "Con frecuencia"}
mapa_acceso = {0: "Intencionada", 1: "Sin buscarlo", 2: "No lo sé"}

datos["SEXO_TXT"] = datos["SEXO"].map(mapa_sexo)
datos["CURSO_TXT"] = pd.Categorical(
    datos["CURSO"].map(mapa_curso),
    categories=list(mapa_curso.values()),
    ordered=True,
)
datos["EDU_CENTRO"] = datos["EDU_SEXUAL_01"].map(mapa_si_no)
datos["HABLA_CASA"] = pd.Categorical(
    datos["EDU_SEXUAL_03"].map(mapa_casa),
    categories=list(mapa_casa.values()),
    ordered=True,
)
datos["TIPO_ACCESO"] = datos["PORNO_04"].map(mapa_acceso)

# ---------------------------------------------------------------------------
# 3. Bloque A: ¿Quién ha recibido educación afectivo-sexual?
# ---------------------------------------------------------------------------
edu_centro = (
    datos.groupby(["CURSO_TXT", "SEXO_TXT"], observed=True)["EDU_SEXUAL_01"]
    .mean()
    .mul(100)
    .round(1)
    .unstack("SEXO_TXT")
)
print("\n=== % Recibió educación afectivo-sexual en el centro (curso anterior) ===")
print(edu_centro.to_string())

edu_mas = (
    datos.groupby(["CURSO_TXT", "SEXO_TXT"], observed=True)["EDU_SEXUAL_02"]
    .mean()
    .mul(100)
    .round(1)
    .unstack("SEXO_TXT")
)
print("\n=== % Al que le gustaría recibir más educación afectivo-sexual ===")
print(edu_mas.to_string())

habla_casa = (
    pd.crosstab(datos["CURSO_TXT"], datos["HABLA_CASA"], normalize="index")
    .mul(100)
    .round(1)
)
print("\n=== % Frecuencia con la que se habla de sexualidad en casa por curso ===")
print(habla_casa.to_string())

# ---------------------------------------------------------------------------
# 4. Bloque B: Relación con acceso y edad de primer contacto con pornografía
# ---------------------------------------------------------------------------
prev_porno = (
    datos.groupby(["CURSO_TXT", "SEXO_TXT", "EDU_CENTRO"], observed=True)["PORNO_01"]
    .agg(n="count", pct_ha_visto=lambda s: round(s.mean() * 100, 1))
)
print("\n=== % Ha visto pornografía según educación en el centro (por curso y sexo) ===")
print(prev_porno.to_string())

# Filtrar SOLO a quienes respondieron Sí en PORNO_01 para analizar PORNO_02
con_porno = datos[datos["PORNO_01"] == 1].copy()

edad_porno_centro = (
    con_porno.groupby(["CURSO_TXT", "SEXO_TXT", "EDU_CENTRO"], observed=True)["PORNO_02"]
    .agg(
        n="count",
        mediana="median",
        media=lambda s: round(s.mean(), 2),
        q25=lambda s: s.quantile(0.25),
        q75=lambda s: s.quantile(0.75),
    )
)
print("\n=== Edad de primer contacto (PORNO_02) según educación en el centro ===")
print(edad_porno_centro.to_string())

edad_porno_casa = (
    con_porno.groupby(["CURSO_TXT", "HABLA_CASA"], observed=True)["PORNO_02"]
    .agg(n="count", mediana="median", media=lambda s: round(s.mean(), 2))
)
print("\n=== Edad de primer contacto (PORNO_02) según conversación en casa ===")
print(edad_porno_casa.to_string())

acceso_sexo = (
    pd.crosstab(con_porno["SEXO_TXT"], con_porno["TIPO_ACCESO"], normalize="index")
    .mul(100)
    .round(1)
)
print("\n=== Tipo de primer acceso (intencionado vs. sin buscarlo) por sexo (%) ===")
print(acceso_sexo.to_string())

# ---------------------------------------------------------------------------
# 5. Bloque C: Comparativa edad del primer móvil con Internet vs. primer acceso a pornografía
#    (Sin educación afectivo-sexual; solo alumnado con ambas edades informadas)
# ---------------------------------------------------------------------------
movil_porno = con_porno.dropna(subset=["EDAD_PRIMER_MÓVIL", "PORNO_02"]).copy()
movil_porno["DIF_ANIOS"] = movil_porno["PORNO_02"] - movil_porno["EDAD_PRIMER_MÓVIL"]
movil_porno["ORDEN_TEMPORAL"] = pd.cut(
    movil_porno["DIF_ANIOS"],
    bins=[-100, -0.5, 0.5, 100],
    labels=["Antes del primer móvil", "A la misma edad", "Después del primer móvil"],
)

corr_pearson = movil_porno["EDAD_PRIMER_MÓVIL"].corr(movil_porno["PORNO_02"])
corr_spearman = movil_porno["EDAD_PRIMER_MÓVIL"].corr(movil_porno["PORNO_02"], method="spearman")

print("\n=== Comparativa: Edad del primer móvil con Internet vs. primer acceso a pornografía ===")
print(f"n válido con ambas edades: {len(movil_porno):,}")
print(f"Correlación Pearson: {corr_pearson:.3f} | Correlación Spearman: {corr_spearman:.3f}")

resumen_movil_porno = (
    movil_porno.groupby("SEXO_TXT", observed=True)[["EDAD_PRIMER_MÓVIL", "PORNO_02", "DIF_ANIOS"]]
    .agg(["count", "median", "mean"])
    .round(2)
)
print("\nResumen por sexo (edad primer móvil, edad primer acceso a pornografía y diferencia en años):")
print(resumen_movil_porno.to_string())

por_edad_movil = (
    movil_porno.groupby("EDAD_PRIMER_MÓVIL")["PORNO_02"]
    .agg(
        n="count",
        mediana="median",
        media=lambda s: round(s.mean(), 2),
        q25=lambda s: s.quantile(0.25),
        q75=lambda s: s.quantile(0.75),
    )
)
por_edad_movil_filtrado = por_edad_movil[por_edad_movil["n"] >= 30]
print("\nEdad de primer acceso a pornografía según edad del primer móvil con Internet (n >= 30):")
print(por_edad_movil_filtrado.to_string())

orden_sexo = (
    pd.crosstab(movil_porno["SEXO_TXT"], movil_porno["ORDEN_TEMPORAL"], normalize="index")
    .mul(100)
    .round(1)
)
print("\nOrden temporal del primer acceso a pornografía respecto al primer móvil (% por sexo):")
print(orden_sexo.to_string())

# ---------------------------------------------------------------------------
# 6. Gráficos (se guardan en la misma carpeta que este script)
# ---------------------------------------------------------------------------
# Gráfico 1: % que recibió educación afectivo-sexual en el centro por curso y sexo
ax = edu_centro.plot(kind="bar", figsize=(9, 5), rot=25)
ax.set_title("Alumnado que recibió educación afectivo-sexual en el centro (curso anterior)")
ax.set_ylabel("% del alumnado (muestra sin ponderar)")
ax.set_xlabel("Curso")
ax.set_ylim(0, 100)
ax.legend(title="Sexo")
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.figtext(
    0.5, 0.01,
    "Fuente: microdatos CodeGym (encuesta autoinformada, sin pesos, incluye registros sintéticos).",
    ha="center", fontsize=8, color="gray",
)
plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig(CARPETA_ACTUAL / "grafico_01_educacion_sexual.png", dpi=150)
plt.close()

# Gráfico 2: Edad mediana de primer contacto por curso, sexo y educación en el centro
# (Se muestra desde 1º ESO porque en Primaria hay pocos casos con PORNO_01 == 1)
cursos_sec = ["1º ESO", "2º ESO", "3º ESO", "4º ESO", "Bachillerato", "FP"]
sec = con_porno[con_porno["CURSO_TXT"].isin(cursos_sec)].copy()
sec["CURSO_TXT"] = sec["CURSO_TXT"].cat.remove_unused_categories()

fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
for ax, sexo in zip(axes, ["Hombre", "Mujer"]):
    sub = sec[sec["SEXO_TXT"] == sexo]
    tabla = (
        sub.groupby(["CURSO_TXT", "EDU_CENTRO"], observed=True)["PORNO_02"]
        .median()
        .unstack("EDU_CENTRO")
    )
    tabla.plot(kind="bar", ax=ax, rot=25)
    ax.set_title(f"{sexo} (n={sub['PORNO_02'].notna().sum():,})")
    ax.set_xlabel("Curso")
    ax.set_ylabel("Edad mediana de primer contacto (años)")
    ax.set_ylim(8, 16)
    ax.legend(title="Edu. sexual centro")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

fig.suptitle(
    "Edad mediana de primer acceso a pornografía según educación afectivo-sexual\n"
    "(Solo alumnado que indica haber accedido alguna vez · asociación, no causalidad)",
    fontsize=11,
)
plt.figtext(
    0.5, 0.01,
    "Fuente: microdatos CodeGym (1º ESO a FP; encuesta autoinformada, sin pesos).",
    ha="center", fontsize=8, color="gray",
)
plt.tight_layout(rect=[0, 0.04, 1, 0.92])
plt.savefig(CARPETA_ACTUAL / "grafico_02_edad_primer_acceso.png", dpi=150)
plt.close()

# Gráfico 3: Edad del primer móvil con Internet vs. edad del primer acceso a pornografía
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Panel izquierdo: mediana y rango intercuartílico (Q25-Q75) + línea de igualdad
ax1 = axes[0]
edades_x = por_edad_movil_filtrado.index.to_numpy()
ax1.fill_between(
    edades_x,
    por_edad_movil_filtrado["q25"],
    por_edad_movil_filtrado["q75"],
    alpha=0.25,
    label="Rango intercuartílico (Q25–Q75)",
)
ax1.plot(
    edades_x,
    por_edad_movil_filtrado["mediana"],
    marker="o",
    linewidth=2,
    label="Mediana de primer acceso a pornografía",
)
ax1.plot(
    edades_x,
    edades_x,
    linestyle="--",
    color="gray",
    label="Misma edad (y = x)",
)
ax1.set_title(f"Edad de primer acceso según primer móvil (r={corr_spearman:.2f}, n={len(movil_porno):,})")
ax1.set_xlabel("Edad del primer móvil con Internet (años)")
ax1.set_ylabel("Edad del primer contacto con pornografía (años)")
ax1.set_xticks(edades_x)
ax1.set_ylim(5, 16)
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(fontsize=8, loc="upper left")

# Panel derecho: orden temporal por sexo (%)
ax2 = axes[1]
orden_sexo.plot(kind="bar", stacked=True, ax=ax2, rot=0)
for contenedor in ax2.containers:
    ax2.bar_label(contenedor, fmt="%.1f%%", label_type="center", fontsize=8, color="white", fontweight="bold")
ax2.set_title("¿Cuándo ocurrió el primer acceso respecto al primer móvil?")
ax2.set_xlabel("Sexo")
ax2.set_ylabel("% del alumnado (con ambas edades informadas)")
ax2.set_ylim(0, 122)
ax2.set_yticks([0, 20, 40, 60, 80, 100])
ax2.legend(title="Momento", fontsize=8, loc="upper center", ncol=2)
ax2.grid(axis="y", linestyle="--", alpha=0.4)

fig.suptitle(
    "Primer móvil con Internet vs. primer acceso a pornografía\n"
    "(Solo alumnado con móvil propio que indica haber accedido alguna vez · asociación, no causalidad)",
    fontsize=11,
)
plt.figtext(
    0.5, 0.01,
    "Fuente: microdatos CodeGym (variable más cercana a acceso a Internet: EDAD_PRIMER_MÓVIL; muestra sin pesos).",
    ha="center", fontsize=8, color="gray",
)
plt.tight_layout(rect=[0, 0.04, 1, 0.91])
plt.savefig(CARPETA_ACTUAL / "grafico_03_movil_vs_porno.png", dpi=150)
plt.close()

print("\nGráficos guardados en:", CARPETA_ACTUAL)
