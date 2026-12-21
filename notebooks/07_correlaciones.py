"""Genera gráficos y coeficientes sin ponderar para el issue 7."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = root / "resultados/07_videojuegos"
out.mkdir(exist_ok=True, parents=True)
df = pd.read_csv(root / "data/microdatos.csv", sep=";")
df = df.loc[df.NIVEL_EDUCATIVO.isin([1, 2, 3])]
labels = {
    "GASTO_LOOTBOX": "Gasto en\ncajas", "FREE_LOOTBOX": "Cajas\ngratis",
    "MICROPAGOS": "Micro-\npagos", "JUEGO_ONLINE": "Apuesta\nen línea",
    "JUEGO_PRESENCIAL": "Apuesta\npresencial", "SOCIAL_MEDIA_DISORDER": "Redes\n(SMD-9)",
    "JUEGO_PROBLEMÁTICO": "Riesgo de juego (PGSI)",
    "CALIDAD_VIDA": "Calidad de vida", "VIDA_FAMILIAR": "Vida familiar",
    "APOYO_SOCIAL": "Apoyo social", "ENTORNO_ESCOLAR": "Entorno escolar",
    "BIENESTAR_PSICOLÓGICO": "Bienestar psicológico",
    "BIENESTAR_FÍSICO": "Bienestar físico", "MALESTAR_EMOCIONAL": "Malestar emocional",
    "ANSIEDAD": "Ansiedad", "MÓVIL_MADRUGADA": "Móvil de madrugada",
}
x = list(labels)[:6]
y = [list(labels)[6], *x[3:], *list(labels)[7:]]
corr = df[list(labels)].corr(method="spearman")
valid = df[list(labels)].notna().astype(int)
counts = valid.T @ valid
table = pd.DataFrame([(a,b,corr.at[a,b],counts.at[a,b]) for a in x for b in y if a != b],
                     columns=["variable_x","variable_y","rho","n"])
table.to_csv(out / "spearman.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size":11,"text.color":"#193e42","axes.labelcolor":"#193e42",
                     "xtick.color":"#193e42","ytick.color":"#193e42"})
fig, ax = plt.subplots(figsize=(8,6.6), layout="constrained")
matrix = corr.loc[y,x].to_numpy().copy()
for i,b in enumerate(y):
    for j,a in enumerate(x):
        if a == b:
            matrix[i,j] = np.nan
        r = matrix[i,j]
        ax.text(j,i,"—" if np.isnan(r) else f"{r:+.2f}".replace(".",","),
                ha="center",va="center",color="white" if abs(r)>.39 else "#143435")
im = ax.imshow(matrix,cmap="RdBu",vmin=-.7,vmax=.7,aspect="auto")
ax.set_xticks(range(len(x)),[labels[a] for a in x])
ax.set_yticks(range(len(y)),[labels[b].replace("\n"," ") for b in y])
ax.xaxis.tick_top()
ax.tick_params(length=0,pad=7)
ax.spines[:].set_visible(False)
fig.colorbar(im,ax=ax,orientation="horizontal",fraction=.05,pad=.03,
             label="ρ de Spearman   ·   rojo: negativa    /    azul: positiva")
fig.savefig(out/"correlaciones.png",dpi=180)
plt.close(fig)

fig, axes = plt.subplots(1,2,figsize=(12,4.4),layout="constrained",sharey=True)
for ax,a in zip(axes,["VIDA_FAMILIAR","APOYO_SOCIAL"]):
    b = "BIENESTAR_PSICOLÓGICO"
    pair = df[[a,b]].dropna()
    mesh = ax.hexbin(pair[a],pair[b],gridsize=26,extent=(0,10,0,10),mincnt=1,
                     bins="log",cmap="viridis")
    ax.set(xlim=(-.2,10.2),ylim=(-.2,10.2),xlabel=labels[a])
    ax.set_title(f"ρ = {corr.at[a,b]:.2f}   ·   n = {len(pair)}".replace(".",","))
    fig.colorbar(mesh,ax=ax,label="Respuestas por celda")
axes[0].set_ylabel(labels[b])
fig.savefig(out/"dispersion.png",dpi=160)

