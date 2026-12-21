"""Gráficos para el análisis de educación afectivo-sexual y pornografía (tarea 08).

Ejecutar con un entorno que tenga matplotlib:
    python notebooks/08_graficos_educacion_sexual.py

Reutiliza los datos y modelos de 08_educacion_sexual_pornografia.py y guarda
4 figuras PNG (180 dpi) en resultados/08_educacion/figuras/.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

HERE = Path(__file__).resolve().parent
FIG_DIR = HERE.parent / "resultados/08_educacion/figuras"
MOD_PATH = HERE / "08_educacion_sexual_pornografia.py"

spec = importlib.util.spec_from_file_location("edu_mod", MOD_PATH)
assert spec and spec.loader
edu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edu)

# Paleta sobria y accesible (apta para daltonismo)
C_BLUE = "#1f5a8a"
C_TEAL = "#1b8a7a"
C_AMBER = "#d9822b"
C_CORAL = "#c44536"
C_SLATE = "#4e5d6c"
C_GRAY = "#9aa5b1"
C_LIGHT = "#eef2f5"

CURSO_SHORT = {
    "0": "5º\nPrim.",
    "1": "6º\nPrim.",
    "2": "1º\nESO",
    "3": "2º\nESO",
    "4": "3º\nESO",
    "5": "4º\nESO",
    "6": "Bach.",
    "8": "FP\nb./GM",
}


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.edgecolor": "#cbd2d9",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#e4e7eb",
        "grid.linewidth": 0.7,
        "axes.axisbelow": True,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#e4e7eb",
        "figure.facecolor": "white",
    })


def fig1_panorama_etapas(rows: list[dict[str, str]]) -> None:
    xs = np.arange(len(edu.CURSO_ORDER))
    labels = [CURSO_SHORT[c] for c in edu.CURSO_ORDER]

    cov_centro, cov_casa, demanda, porno_si = [], [], [], []
    edad_act, p2_med, p2_q25, p2_q75, pct_antes = [], [], [], [], []

    for c in edu.CURSO_ORDER:
        sub = [r for r in rows if r["CURSO"] == c]
        cov_centro.append(edu.pct(sum(1 for r in sub if r["EDU_SEXUAL_01"] == "1"), sum(1 for r in sub if r["EDU_SEXUAL_01"] in ("0", "1"))))
        cov_casa.append(edu.pct(sum(1 for r in sub if r["EDU_SEXUAL_03"] in ("1", "2")), sum(1 for r in sub if r["EDU_SEXUAL_03"] in ("0", "1", "2"))))
        demanda.append(edu.pct(sum(1 for r in sub if r["EDU_SEXUAL_02"] == "1"), sum(1 for r in sub if r["EDU_SEXUAL_02"] in ("0", "1"))))
        porno_si.append(edu.pct(sum(1 for r in sub if r["PORNO_01"] == "1"), sum(1 for r in sub if r["PORNO_01"] in ("0", "1"))))

        pairs = [(edu.parse_float(r["PORNO_02"]), edu.parse_float(r["EDAD"])) for r in sub if r["PORNO_02"]]
        ages = [a for a, _ in pairs]
        edad_act.append(edu.mean([edu.parse_float(r["EDAD"]) for r in sub]))
        p2_med.append(edu.percentile(ages, 50))
        p2_q25.append(edu.percentile(ages, 25))
        p2_q75.append(edu.percentile(ages, 75))
        pct_antes.append(edu.pct(sum(1 for a, ed in pairs if a <= ed - 2), len(pairs)))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9), constrained_layout=True)

    # Panel 1: Cobertura, demanda y prevalencia
    ax1.plot(xs, cov_centro, marker="o", lw=2.2, color=C_BLUE, label="Edu. centro curso ant. (EDU_SEXUAL_01)")
    ax1.plot(xs, demanda, marker="s", lw=2.0, ls="--", color=C_TEAL, label="Quiere más edu. (EDU_SEXUAL_02)")
    ax1.plot(xs, cov_casa, marker="^", lw=1.9, color=C_AMBER, label="Se habla en casa (ocasional/frec.)")
    ax1.plot(xs, porno_si, marker="D", lw=2.4, color=C_CORAL, label="Ha visto porno (PORNO_01)")
    ax1.set_xticks(xs, labels)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Porcentaje del alumnado (%)")
    ax1.set_title("A. Cobertura educativa, demanda y consumo")
    ax1.legend(loc="upper left", fontsize=8.0)

    # Panel 2: Timing del primer contacto
    ax2.bar(xs, pct_antes, width=0.58, color="#e8eef3", edgecolor="#b0bec5", zorder=1, label="% 1.er contacto antes del curso ant.")
    ax2.set_ylabel("% antes del curso anterior", color=C_SLATE)
    ax2.set_ylim(0, 108)
    ax2.set_xticks(xs, labels)
    ax2.set_title("B. Desfase temporal: edad de 1.er contacto")
    for x, v in zip(xs, pct_antes):
        ax2.text(x, 4.0, f"{v:.0f}%", ha="center", va="bottom", fontsize=7.6, color="#334e68", fontweight="bold")

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["right"].set_color("#cbd2d9")
    ax2b.grid(False)
    ax2b.fill_between(xs, p2_q25, p2_q75, color=C_CORAL, alpha=0.16, label="IQR edad 1.er contacto")
    ax2b.plot(xs, p2_med, marker="o", lw=2.2, color=C_CORAL, label="Mediana edad 1.er contacto")
    ax2b.plot(xs, edad_act, marker="s", lw=1.8, ls=":", color=C_BLUE, label="Edad media actual")
    ax2b.set_ylabel("Edad (años)", color=C_CORAL)
    ax2b.set_ylim(7, 18)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.6)

    fig.suptitle("Panorama por curso: educación afectivo-sexual y pornografía (N = 11.435, sin pesos)", fontsize=12.5, fontweight="bold")
    fig.savefig(FIG_DIR / "01_panorama_etapas.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def fig2_trato_desigual_sexo(rows: list[dict[str, str]]) -> None:
    cursos = ["2", "3", "4", "5", "6", "8"]
    c_labels = ["1º ESO", "2º ESO", "3º ESO", "4º ESO", "Bach.", "FP b./GM"]
    xs = np.arange(len(cursos))
    w = 0.36

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.7), sharey=True, constrained_layout=True)

    for ax, sx, title in [(axes[0], "0", "Hombres (consumidores)"), (axes[1], "1", "Mujeres (consumidoras)")]:
        v_no, v_si = [], []
        for c in cursos:
            g0 = [r for r in rows if r["CURSO"] == c and r["SEXO"] == sx and r["EDU_SEXUAL_01"] == "0" and r["PORNO_TRATO"] in ("0", "1", "2")]
            g1 = [r for r in rows if r["CURSO"] == c and r["SEXO"] == sx and r["EDU_SEXUAL_01"] == "1" and r["PORNO_TRATO"] in ("0", "1", "2")]
            v_no.append(edu.pct(sum(1 for r in g0 if r["PORNO_TRATO"] == "2"), len(g0)))
            v_si.append(edu.pct(sum(1 for r in g1 if r["PORNO_TRATO"] == "2"), len(g1)))

        ax.bar(xs - w / 2, v_no, width=w, color=C_GRAY, label="No recibió edu. centro")
        ax.bar(xs + w / 2, v_si, width=w, color=C_TEAL if sx == "1" else C_BLUE, label="Sí recibió edu. centro")

        for x, n0, n1 in zip(xs, v_no, v_si):
            diff = n1 - n0
            top = max(n0, n1)
            col = C_TEAL if diff >= 10 else C_SLATE
            ax.text(x, top + 2.0, f"{diff:+.1f} pp".replace(".", ","), ha="center", va="bottom",
                    fontsize=7.8, fontweight="bold" if diff >= 10 else "normal", color=col)

        ax.set_xticks(xs, c_labels)
        ax.set_ylim(0, 110)
        ax.set_title(title)
        ax.legend(loc="upper left", fontsize=8.5)
        ax.set_xlabel("Curso (solo secundaria)")

    axes[0].set_ylabel("% que percibe peor trato hacia las mujeres")
    fig.suptitle("Mirada crítica sobre la pornografía (PORNO_TRATO = 2) según educación en el centro", fontsize=12.2, fontweight="bold")
    fig.savefig(FIG_DIR / "02_trato_desigual_sexo_curso.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def fig3_forest_plot(rows: list[dict[str, str]]) -> None:
    specs = [
        ("Ha visto porno\n(global)", rows, lambda r: r["PORNO_01"] in ("0", "1"), lambda r: r["PORNO_01"] == "1"),
        ("Consumo semanal+\n(cons.)", rows, lambda r: r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"), lambda r: r["PORNO_05"] in ("3", "4", "5")),
        ("Cribado BPS | cons.\n(secundaria)", rows, lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Cribado BPS | cons.\n(solo ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Peor trato mujeres\n(sec. cons.)", rows, lambda r: r["PORNO_TRATO"] in ("0", "1", "2"), lambda r: r["PORNO_TRATO"] == "2"),
        ("Contraste: OnlyFans\n(solo ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["ONLYFANS_01"] in ("0", "1"), lambda r: r["ONLYFANS_01"] == "1"),
    ]

    results = []
    for label, sub, flt, yfn in specs:
        X, used, names = edu._design_matrix([r for r in sub if flt(r)], include_normas07=True)
        y = [1.0 if yfn(r) else 0.0 for r in used]
        res = edu.logistic_regression(X, y, names)
        results.append((label, len(used), res))

    predictors = [
        ("EDU_CENTRO", "Edu. centro\n(EDU_SEXUAL_01)", C_BLUE),
        ("CASA_OCAS", "Casa: ocasional\n(vs. nunca)", C_TEAL),
        ("CASA_FREC", "Casa: frecuente\n(vs. nunca)", C_AMBER),
        ("NORMAS07_ALTA", "Riesgos Internet\n(NORMAS_07 alta)", C_CORAL),
    ]

    fig, axes = plt.subplots(1, 4, figsize=(13.2, 5.2), sharey=True, constrained_layout=True)
    y_pos = np.arange(len(results))[::-1]

    for ax, (key, title, color) in zip(axes, predictors):
        ax.axvline(1.0, color="#334e68", ls="--", lw=1.2, zorder=1)
        for yp, (_, _, res) in zip(y_pos, results):
            orv, lo, hi, pv = res[key]
            ax.errorbar(
                orv, yp,
                xerr=[[orv - lo], [hi - orv]],
                fmt="o", color=color, ecolor=color,
                elinewidth=2.0, capsize=3.5, markersize=6.5, zorder=3,
            )
            star = edu.sig_stars(pv)
            ax.text(orv, yp + 0.24, f"{orv:.2f}{star}".replace(".", ","),
                    ha="center", va="bottom", fontsize=7.6, color="#243b53",
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85))
        ax.set_xscale("log")
        ax.set_xlim(0.36, 3.7)
        ax.set_xticks([0.4, 0.6, 1.0, 1.5, 2.0, 3.0])
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
        ax.xaxis.set_minor_formatter(mticker.NullFormatter())
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Odds ratio ajustado (escala log)")
        ax.set_ylim(-0.6, len(results) - 0.3)

    axes[0].set_yticks(y_pos, [f"{lbl}\n(n={edu.fmt_int(n)})" for lbl, n, _ in results], fontsize=8.3)
    fig.suptitle("Modelos logísticos ajustados simultáneamente por curso, sexo y NORMAS_07 (IC 95%)", fontsize=12.0, fontweight="bold")
    fig.savefig(FIG_DIR / "03_forest_plot_or.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def fig4_combinada_y_normas07(rows: list[dict[str, str]]) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7), constrained_layout=True)

    # Panel A: Combinación Centro × Casa en ESO
    eso = [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"]
    combos = [
        ("0", "0", "No\nNunca"),
        ("0", "1", "No\nOcas."),
        ("0", "2", "No\nFrec."),
        ("1", "0", "Sí\nNunca"),
        ("1", "1", "Sí\nOcas."),
        ("1", "2", "Sí\nFrec."),
    ]
    xs = np.arange(len(combos))
    w = 0.36
    bps_vals, trato_vals = [], []
    for e1, e3, _ in combos:
        g = [r for r in eso if r["EDU_SEXUAL_01"] == e1 and r["EDU_SEXUAL_03"] == e3 and r["PORNO_01"] == "1"]
        gb = [r for r in g if r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1")]
        gt = [r for r in g if r["PORNO_TRATO"] in ("0", "1", "2")]
        bps_vals.append(edu.pct(sum(1 for r in gb if r["USO_PROBLEMÁTICO_PORNO"] == "1"), len(gb)))
        trato_vals.append(edu.pct(sum(1 for r in gt if r["PORNO_TRATO"] == "2"), len(gt)))

    ax1.bar(xs - w / 2, trato_vals, width=w, color=C_BLUE, label="Peor trato a mujeres (%)")
    ax1.bar(xs + w / 2, bps_vals, width=w, color=C_CORAL, label="Cribado BPS | cons. (%)")
    for x, vt, vb in zip(xs, trato_vals, bps_vals):
        ax1.text(x - w / 2, vt + 1.5, f"{vt:.0f}%", ha="center", va="bottom", fontsize=7.6, color=C_BLUE)
        ax1.text(x + w / 2, vb + 1.5, f"{vb:.0f}%", ha="center", va="bottom", fontsize=7.6, color=C_CORAL)
    ax1.axvline(2.5, color="#bcccdc", ls="--", lw=1.1)
    ax1.set_xticks(xs, [lbl for _, _, lbl in combos])
    ax1.set_xlabel("Centro (No / Sí)  ×  Conversación en casa")
    ax1.set_ylabel("Porcentaje entre consumidores (%)")
    ax1.set_ylim(0, 88)
    ax1.set_title("A. Combinación escuela × casa en ESO (datos brutos)")
    ax1.legend(loc="upper left", fontsize=8.3)

    # Panel B: Ampliación NORMAS_07 por etapa educativa
    nivs = ["0", "1", "2", "3"]
    n_labels = ["Primaria", "ESO", "Bachillerato", "FP bás./GM"]
    xn = np.arange(len(nivs))
    wb = 0.25

    n_alta, p_baja, p_alta = [], [], []
    for niv in nivs:
        sub = [r for r in rows if r["NIVEL_EDUCATIVO"] == niv and r["NORMAS_07"] in ("0", "1", "2", "3")]
        n_alta.append(edu.pct(sum(1 for r in sub if r["NORMAS_07"] in ("2", "3")), len(sub)))
        g0 = [r for r in sub if r["NORMAS_07"] in ("0", "1") and r["PORNO_01"] in ("0", "1")]
        g1 = [r for r in sub if r["NORMAS_07"] in ("2", "3") and r["PORNO_01"] in ("0", "1")]
        p_baja.append(edu.pct(sum(1 for r in g0 if r["PORNO_01"] == "1"), len(g0)))
        p_alta.append(edu.pct(sum(1 for r in g1 if r["PORNO_01"] == "1"), len(g1)))

    ax2.bar(xn - wb, n_alta, width=wb, color=C_TEAL, label="% con NORMAS_07 alta")
    ax2.bar(xn, p_baja, width=wb, color=C_GRAY, label="Porno sí (NORMAS_07 baja)")
    ax2.bar(xn + wb, p_alta, width=wb, color=C_AMBER, label="Porno sí (NORMAS_07 alta)")
    for x, va, v0, v1 in zip(xn, n_alta, p_baja, p_alta):
        ax2.text(x - wb, va + 1.4, f"{va:.0f}%", ha="center", va="bottom", fontsize=7.5, color=C_TEAL)
        ax2.text(x, v0 + 1.4, f"{v0:.0f}%", ha="center", va="bottom", fontsize=7.5, color=C_SLATE)
        ax2.text(x + wb, v1 + 1.4, f"{v1:.0f}%", ha="center", va="bottom", fontsize=7.5, color=C_AMBER)

    ax2.set_xticks(xn, n_labels)
    ax2.set_ylabel("Porcentaje del alumnado (%)")
    ax2.set_ylim(0, 82)
    ax2.set_title("B. NORMAS_07 (riesgos de Internet en casa) por etapa")
    ax2.legend(loc="upper left", fontsize=8.0)

    fig.suptitle("Interacción escuela × familia y contraste con mediación digital (NORMAS_07)", fontsize=12.2, fontweight="bold")
    fig.savefig(FIG_DIR / "04_combinada_y_normas07.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    setup_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    rows = edu.load_rows()
    fig1_panorama_etapas(rows)
    fig2_trato_desigual_sexo(rows)
    fig3_forest_plot(rows)
    fig4_combinada_y_normas07(rows)
    print("[OK] Figuras generadas en:", FIG_DIR)
    for p in sorted(FIG_DIR.glob("*.png")):
        print(f"  - {p.name} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
