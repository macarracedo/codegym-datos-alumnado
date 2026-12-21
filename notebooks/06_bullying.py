"""Tarea 06 · Bullying y cyberbullying: solapamiento y calidad de vida.

Nota: cribados semanales (EBIP-Q / ECIP-Q), no diagnósticos; datos sin pesos.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

cols = [
    "CURSO",
    "SEXO",
    "VICTIMIZACIÓN_BULLYING",
    "VICTIMIZACIÓN_CYBERBULLYING",
    "PERFILES_BULLYING",
    "PERFILES_CYBERBULLYING",
    "CALIDAD_VIDA",
]
df = pd.read_csv("data/microdatos.csv", sep=";", usecols=cols).copy()
dic = pd.read_csv("data/diccionario.csv", sep=";")

etq = lambda v: dict(
    x.split("=", 1)
    for x in dic.set_index("variable").loc[v, "valores"].split(" | ")
)

orden_curso = list(etq("CURSO").values())
df["CURSO_TXT"] = df["CURSO"].astype("Int64").astype(str).map(etq("CURSO"))
df["SEXO_TXT"] = df["SEXO"].astype("Int64").astype(str).map(etq("SEXO"))

# 1. Perfiles de bullying y cyberbullying (% por curso)
for v in ("PERFILES_BULLYING", "PERFILES_CYBERBULLYING"):
    perfil = df[v].astype("Int64").astype(str).map(etq(v))
    tabla = (
        pd.crosstab(df["CURSO_TXT"], perfil, normalize="index")
        .reindex(orden_curso)
        .mul(100)
        .round(1)
    )
    print(f"\n{v} (% por curso):\n", tabla.to_string())

# 2. Solapamiento de victimización presencial y online
vic_b = df["VICTIMIZACIÓN_BULLYING"] == 1
vic_c = df["VICTIMIZACIÓN_CYBERBULLYING"] == 1

df["SOLAPAMIENTO"] = "Ninguno"
df.loc[vic_b & ~vic_c, "SOLAPAMIENTO"] = "Solo bullying"
df.loc[~vic_b & vic_c, "SOLAPAMIENTO"] = "Solo cyberbullying"
df.loc[vic_b & vic_c, "SOLAPAMIENTO"] = "Ambos"

orden = ["Ninguno", "Solo bullying", "Solo cyberbullying", "Ambos"]

resumen_total = pd.DataFrame({
    "n": df["SOLAPAMIENTO"].value_counts(),
    "%": df["SOLAPAMIENTO"].value_counts(normalize=True).mul(100).round(1),
}).reindex(orden)
print("\nSolapamiento de victimización (total):\n", resumen_total.to_string())

# 3. Solapamiento por curso y por sexo (% por fila)
tab_curso = (
    pd.crosstab(df["CURSO_TXT"], df["SOLAPAMIENTO"], normalize="index")
    .reindex(index=orden_curso, columns=orden)
    .mul(100)
    .round(1)
)
tab_sexo = (
    pd.crosstab(df["SEXO_TXT"], df["SOLAPAMIENTO"], normalize="index")
    .reindex(columns=orden)
    .mul(100)
    .round(1)
)
print("\nSolapamiento (% por curso):\n", tab_curso.to_string())
print("\nSolapamiento (% por sexo):\n", tab_sexo.to_string())

# 4. Cruce de perfiles bullying x cyberbullying (n)
p_b = df["PERFILES_BULLYING"].astype("Int64").astype(str).map(etq("PERFILES_BULLYING"))
p_c = df["PERFILES_CYBERBULLYING"].astype("Int64").astype(str).map(etq("PERFILES_CYBERBULLYING"))
cruce_perfiles = pd.crosstab(p_b, p_c)
print("\nCruce PERFILES_BULLYING x PERFILES_CYBERBULLYING (n):\n", cruce_perfiles.to_string())

# 5. Relación con calidad de vida (0-10, KIDSCREEN-27)
cv = (
    df.groupby("SOLAPAMIENTO")["CALIDAD_VIDA"]
    .agg(n="count", media="mean", mediana="median")
    .reindex(orden)
    .round(2)
)
print("\nCALIDAD_VIDA según solapamiento:\n", cv.to_string())

# 6. Gráficas
out_dir = Path(__file__).resolve().parents[1] / "resultados/06_acoso"
out_dir.mkdir(parents=True, exist_ok=True)

nota = "Fuente: microdatos CodeGym (n = 11.435). Cribados semanales EBIP-Q / ECIP-Q (no diagnósticos) · Sin pesos · Asociación, no causalidad."
orden_graf = ["Ambos", "Solo bullying", "Solo cyberbullying", "Ninguno"]
colores = {
    "Ambos": "#D55E00",
    "Solo bullying": "#E69F00",
    "Solo cyberbullying": "#0072B2",
    "Ninguno": "#D9D9D9",
}

# Gráfica 1: Solapamiento por curso y por sexo (barras apiladas al 100%)
fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(13, 5.8), gridspec_kw={"width_ratios": [1.8, 1]}
)

tab_curso[orden_graf].iloc[::-1].plot(
    kind="barh",
    stacked=True,
    color=[colores[c] for c in orden_graf],
    ax=ax1,
    edgecolor="white",
    linewidth=0.6,
    legend=False,
)
ax1.set_title("Por curso", fontsize=12, fontweight="bold", pad=10)
ax1.set_xlabel("% del alumnado")
ax1.set_ylabel("")
ax1.set_xlim(0, 100)
ax1.spines[["top", "right"]].set_visible(False)

# Etiquetas de % para "Ambos" y "Solo bullying"
for i, curso in enumerate(tab_curso.index[::-1]):
    val_ambos = tab_curso.loc[curso, "Ambos"]
    val_solo_b = tab_curso.loc[curso, "Solo bullying"]
    ax1.text(val_ambos / 2, i, f"{val_ambos:.1f}%", va="center", ha="center", color="white", fontsize=8.5, fontweight="bold")
    ax1.text(val_ambos + val_solo_b / 2, i, f"{val_solo_b:.1f}%", va="center", ha="center", color="#222222", fontsize=8.5)

tab_sexo[orden_graf].plot(
    kind="bar",
    stacked=True,
    color=[colores[c] for c in orden_graf],
    ax=ax2,
    edgecolor="white",
    linewidth=0.6,
    legend=False,
)
ax2.set_title("Por sexo", fontsize=12, fontweight="bold", pad=10)
ax2.set_ylabel("% del alumnado")
ax2.set_xlabel("")
ax2.set_ylim(0, 100)
ax2.tick_params(axis="x", rotation=0)
ax2.spines[["top", "right"]].set_visible(False)

for i, sexo in enumerate(tab_sexo.index):
    val_ambos = tab_sexo.loc[sexo, "Ambos"]
    val_solo_b = tab_sexo.loc[sexo, "Solo bullying"]
    ax2.text(i, val_ambos / 2, f"{val_ambos:.1f}%", va="center", ha="center", color="white", fontsize=9, fontweight="bold")
    ax2.text(i, val_ambos + val_solo_b / 2, f"{val_solo_b:.1f}%", va="center", ha="center", color="#222222", fontsize=9)

handles, labels = ax1.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.91))
fig.suptitle("Solapamiento de victimización: bullying y cyberbullying", fontsize=14, fontweight="bold", y=0.98)
fig.text(0.5, 0.01, nota, ha="center", fontsize=8, color="#555555")
fig.tight_layout(rect=[0, 0.04, 1, 0.87])

ruta_solap = out_dir / "06_bullying_solapamiento.png"
fig.savefig(ruta_solap, dpi=150, bbox_inches="tight")
plt.close(fig)

# Gráfica 2: Calidad de vida según solapamiento
fig, ax = plt.subplots(figsize=(8.5, 4.6))
cv_graf = cv.reindex(orden_graf[::-1])
media_global = df["CALIDAD_VIDA"].mean()

barras = ax.barh(
    cv_graf.index,
    cv_graf["media"],
    color=[colores[c] for c in cv_graf.index],
    edgecolor="white",
    height=0.58,
)
ax.axvline(media_global, color="#444444", linestyle="--", linewidth=1.2, label=f"Media de la muestra ({media_global:.2f})")

for barra, (grupo, fila) in zip(barras, cv_graf.iterrows()):
    color_txt = "#222222" if grupo == "Ninguno" else "white"
    ax.text(
        0.2,
        barra.get_y() + barra.get_height() / 2,
        f"{fila['media']:.2f}  (n = {int(fila['n']):,})".replace(",", "."),
        va="center",
        ha="left",
        fontsize=9.5,
        fontweight="bold",
        color=color_txt,
    )

ax.set_xlim(0, 10)
ax.set_xlabel("Puntuación media de calidad de vida (0–10, KIDSCREEN-27)")
ax.set_title("Calidad de vida media según perfil de victimización", fontsize=13, fontweight="bold", pad=22)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="x", linestyle=":", alpha=0.5)
ax.set_axisbelow(True)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), frameon=False)
fig.text(0.5, 0.01, nota, ha="center", fontsize=8, color="#555555")
fig.tight_layout(rect=[0, 0.05, 1, 0.98])

ruta_cv = out_dir / "06_calidad_vida.png"
fig.savefig(ruta_cv, dpi=150, bbox_inches="tight")
plt.close(fig)

# Gráfica 3: Cruce de perfiles bullying x cyberbullying (% por fila, con n)
orden_perfiles = ["No implicados", "Víctimas", "Agresores", "Vívctimas agresoras"]
etq_perfiles = [p.replace("Vívctimas", "Víctimas") for p in orden_perfiles]
cruce_ord = cruce_perfiles.reindex(index=orden_perfiles, columns=orden_perfiles, fill_value=0)
cruce_pct = cruce_ord.div(cruce_ord.sum(axis=1), axis=0).mul(100)

fig, ax = plt.subplots(figsize=(8.2, 5.4))
im = ax.imshow(cruce_pct.values, cmap="YlOrBr", vmin=0, vmax=100, aspect="auto")

ax.set_xticks(range(len(etq_perfiles)))
ax.set_xticklabels(etq_perfiles, fontsize=9.5)
ax.set_yticks(range(len(etq_perfiles)))
ax.set_yticklabels(etq_perfiles, fontsize=9.5)
ax.set_xlabel("Perfil en cyberbullying (ECIP-Q)", fontsize=10, labelpad=8)
ax.set_ylabel("Perfil en bullying (EBIP-Q)", fontsize=10, labelpad=8)
ax.set_title("Cruce de perfiles: bullying × cyberbullying\n(% dentro de cada fila y recuento n)", fontsize=12.5, fontweight="bold", pad=12)

for i in range(cruce_ord.shape[0]):
    for j in range(cruce_ord.shape[1]):
        pct = cruce_pct.iat[i, j]
        n = int(cruce_ord.iat[i, j])
        color_txt = "white" if pct >= 55 else "#222222"
        ax.text(j, i, f"{pct:.1f}%\n(n={n:,})".replace(",", "."), ha="center", va="center", color=color_txt, fontsize=8.5, fontweight="bold" if i == j else "normal")

cbar = fig.colorbar(im, ax=ax, shrink=0.85)
cbar.set_label("% dentro del perfil de bullying", fontsize=9)
fig.text(0.5, 0.01, nota, ha="center", fontsize=8, color="#555555")
fig.tight_layout(rect=[0, 0.04, 1, 1])

ruta_cruce = out_dir / "06_cruce_perfiles.png"
fig.savefig(ruta_cruce, dpi=150, bbox_inches="tight")
plt.close(fig)

print(f"\nGráficas guardadas en:\n - {ruta_solap}\n - {ruta_cv}\n - {ruta_cruce}")
