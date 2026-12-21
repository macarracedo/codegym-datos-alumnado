"""
Issue #19 · Infografía: Perfiles y datos clave sobre pantallas, redes y bienestar
Genera un PDF de 2 páginas en formato A4 (infografia_perfiles_y_datos_clave.pdf)
calculando todos los indicadores directamente desde data/microdatos.csv.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages

# ---------------------------------------------------------------------------
# Configuración visual
# ---------------------------------------------------------------------------
CARPETA = Path(__file__).resolve().parent
RUTA_DATOS = CARPETA.parent / "data" / "microdatos.csv"
RUTA_PDF = CARPETA / "infografia_perfiles_y_datos_clave.pdf"

# Paleta sobria, accesible y sin estridencias
C_NAVY = "#143642"      # Cabecera y títulos principales
C_TEAL = "#1F7A8C"      # Color principal / referencia
C_CORAL = "#D1495B"     # Color de énfasis / riesgo
C_AMBER = "#E09F3E"     # Acento cálido
C_GREEN = "#2A9D8F"     # Factor protector
C_SLATE = "#52606D"     # Texto secundario
C_MUTED = "#829AB1"     # Barras base / referencia
C_BG = "#F5F7F8"        # Fondo general de página
C_CARD = "#FFFFFF"      # Fondo de tarjeta
C_BORDER = "#D9E2EC"    # Borde sutil de tarjeta
C_SOFT_TEAL = "#E8F4F6" # Fondo callout teal
C_SOFT_CORAL = "#FBECEF"# Fondo callout coral
C_SOFT_AMBER = "#FDF6E7"# Fondo caja ética / ámbar
C_SOFT_GRAY = "#F0F4F8" # Fondo neutro suave

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = C_BORDER
plt.rcParams["axes.linewidth"] = 0.8


def pct(series: pd.Series, cond=None) -> float:
    s = series.dropna()
    if len(s) == 0:
        return 0.0
    return float((cond(s) if cond is not None else s).mean() * 100)


def fmt_es(valor: float, dec: int = 1) -> str:
    return f"{valor:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_int(valor: int) -> str:
    return f"{int(valor):,}".replace(",", ".")


def add_card(fig, x, y, w, h, facecolor=C_CARD, edgecolor=C_BORDER, lw=1.0, radius=0.014, zorder=0.5):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        transform=fig.transFigure,
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        zorder=zorder,
    )
    fig.patches.append(patch)
    return patch


def add_badge(fig, x, y, text, facecolor=C_TEAL, textcolor="white", fontsize=8.5):
    fig.text(
        x, y, f"  {text}  ",
        fontsize=fontsize, fontweight="bold", color=textcolor,
        va="center", ha="left", zorder=5,
        bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.35", facecolor=facecolor, edgecolor="none"),
    )


def style_clean_ax(ax):
    ax.set_zorder(3)
    ax.set_facecolor(C_CARD)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(C_BORDER)
    ax.spines["bottom"].set_color(C_BORDER)
    ax.tick_params(colors=C_NAVY, labelsize=8.0, length=0)


# ---------------------------------------------------------------------------
# 1. Cálculo de todos los datos desde microdatos.csv
# ---------------------------------------------------------------------------
def calcular_metricas(df: pd.DataFrame) -> dict:
    df = df.copy()
    df["FRANJA_EDAD"] = pd.cut(
        df["EDAD"],
        bins=[9, 11, 13, 15, 20],
        labels=["10–11 años", "12–13 años", "14–15 años", "16–17 años"],
    )
    sec = df[df["NIVEL_EDUCATIVO"].isin([1, 2, 3])]

    # KPIs globales
    kpis = {
        "n_total": len(df),
        "pct_movil": pct(df["MÓVIL_PROPIO"]),
        "med_movil": df["EDAD_PRIMER_MÓVIL"].median(),
        "pct_porno": pct(df["PORNO_01"]),
        "med_porno": df["PORNO_02"].median(),
        "pct_madrugada": pct(df["MÓVIL_MADRUGADA"], lambda s: s >= 2),
        "calidad_media": df["CALIDAD_VIDA"].mean(),
    }

    # Perfil 1: Bullying segmentado por franjas de edad (10-11, 12-13, 14-15, 16-17)
    franjas = ["10–11 años", "12–13 años", "14–15 años", "16–17 años"]
    porno_sin, porno_con = [], []
    edad_porno_sin, edad_porno_con = [], []
    n_sin_list, n_con_list = [], []
    for fr in franjas:
        sub0 = df[(df["FRANJA_EDAD"] == fr) & (df["AGRESIÓN_BULLYING"] == 0)]
        sub1 = df[(df["FRANJA_EDAD"] == fr) & (df["AGRESIÓN_BULLYING"] == 1)]
        porno_sin.append(pct(sub0["PORNO_01"]))
        porno_con.append(pct(sub1["PORNO_01"]))
        edad_porno_sin.append(sub0["PORNO_02"].mean())
        edad_porno_con.append(sub1["PORNO_02"].mean())
        n_sin_list.append(len(sub0))
        n_con_list.append(len(sub1))

    vic = df[df["PERFILES_BULLYING"] == 1]
    no_imp = df[df["PERFILES_BULLYING"] == 4]

    perfil_bullying = {
        "franjas": franjas,
        "porno_sin": porno_sin,
        "porno_con": porno_con,
        "edad_porno_sin": edad_porno_sin,
        "edad_porno_con": edad_porno_con,
        "n_ag0": int((df["AGRESIÓN_BULLYING"] == 0).sum()),
        "n_ag1": int((df["AGRESIÓN_BULLYING"] == 1).sum()),
        "vic_malestar": pct(vic["MALESTAR_EMOCIONAL"]),
        "no_imp_malestar": pct(no_imp["MALESTAR_EMOCIONAL"]),
        "vic_calidad": vic["CALIDAD_VIDA"].mean(),
        "no_imp_calidad": no_imp["CALIDAD_VIDA"].mean(),
    }

    # Perfil 2: Móvil de madrugada
    mad_labels = ["Nunca /\ncasi nunca", "Alguna vez\nal mes", "Alguna vez\na la semana", "Todos / casi\ntodos los días"]
    mad_malestar, mad_smd, mad_calidad, mad_n = [], [], [], []
    for code in [0, 1, 2, 3]:
        sub = df[df["MÓVIL_MADRUGADA"] == code]
        mad_n.append(len(sub))
        mad_malestar.append(pct(sub["MALESTAR_EMOCIONAL"]))
        mad_smd.append(pct(sub["SOCIAL_MEDIA_DISORDER"]))
        mad_calidad.append(sub["CALIDAD_VIDA"].mean())
    perfil_madrugada = {
        "labels": mad_labels,
        "n": mad_n,
        "malestar": mad_malestar,
        "smd": mad_smd,
        "calidad": mad_calidad,
    }

    # Perfil 3 (refactorizado): Uso problemático de redes (SMD-9) por horas diarias + tarjetas contraste
    horas_labels = ["< 1 h", "1–2 h", "2–3 h", "3–5 h", "> 5 h", "Todo el\ndía"]
    horas_smd, horas_malestar, horas_n = [], [], []
    for code in [0, 1, 2, 3, 4, 5]:
        sub = df[df["TIEMPO_RRSS_SEMANAL"] == code]
        horas_n.append(len(sub))
        horas_smd.append(pct(sub["SOCIAL_MEDIA_DISORDER"]))
        horas_malestar.append(pct(sub["MALESTAR_EMOCIONAL"]))

    smd0 = df[df["SOCIAL_MEDIA_DISORDER"] == 0]
    smd1 = df[df["SOCIAL_MEDIA_DISORDER"] == 1]
    sub_14_15 = df[df["FRANJA_EDAD"] == "14–15 años"]
    smd_chicas_14 = pct(sub_14_15[sub_14_15["SEXO"] == 1]["SOCIAL_MEDIA_DISORDER"])
    smd_chicos_14 = pct(sub_14_15[sub_14_15["SEXO"] == 0]["SOCIAL_MEDIA_DISORDER"])

    mal_0, mal_1 = pct(smd0["MALESTAR_EMOCIONAL"]), pct(smd1["MALESTAR_EMOCIONAL"])
    mad_0, mad_1 = pct(smd0["MÓVIL_MADRUGADA"], lambda s: s >= 2), pct(smd1["MÓVIL_MADRUGADA"], lambda s: s >= 2)
    vic_0, vic_1 = pct(smd0["VICTIMIZACIÓN_BULLYING"]), pct(smd1["VICTIMIZACIÓN_BULLYING"])
    cal_0, cal_1 = smd0["CALIDAD_VIDA"].mean(), smd1["CALIDAD_VIDA"].mean()

    perfil_redes = {
        "n_smd1": len(smd1),
        "pct_smd1": pct(df["SOCIAL_MEDIA_DISORDER"]),
        "n_horas_validas": sum(horas_n),
        "horas_labels": horas_labels,
        "horas_smd": horas_smd,
        "horas_malestar": horas_malestar,
        "mal_0": mal_0, "mal_1": mal_1, "mal_ratio": mal_1 / mal_0,
        "mad_0": mad_0, "mad_1": mad_1, "mad_ratio": mad_1 / mad_0,
        "vic_0": vic_0, "vic_1": vic_1, "vic_ratio": vic_1 / vic_0,
        "cal_0": cal_0, "cal_1": cal_1, "cal_diff": cal_1 - cal_0,
        "smd_chicas_14": smd_chicas_14,
        "smd_chicos_14": smd_chicos_14,
    }

    # Perfil 4: Cajas de botín y apuestas (Secundaria, válidos con PGSI)
    lb = sec.dropna(subset=["GASTO_LOOTBOX", "JUEGO_PROBLEMÁTICO"])
    lb_nada = lb[lb["GASTO_LOOTBOX"] == 0]
    lb_algo = lb[lb["GASTO_LOOTBOX"].isin([1, 2, 3])]
    lb_alto = lb[lb["GASTO_LOOTBOX"] == 4]
    lb_con = lb[lb["GASTO_LOOTBOX"] > 0]
    perfil_lootbox = {
        "labels": [
            f"Sin gasto\n(n={fmt_int(len(lb_nada))})",
            f"Hasta 50 $\n(n={fmt_int(len(lb_algo))})",
            f"Más de 50 $\n(n={fmt_int(len(lb_alto))})",
        ],
        "pgsi": [
            pct(lb_nada["JUEGO_PROBLEMÁTICO"], lambda s: s > 0),
            pct(lb_algo["JUEGO_PROBLEMÁTICO"], lambda s: s > 0),
            pct(lb_alto["JUEGO_PROBLEMÁTICO"], lambda s: s > 0),
        ],
        "apuesta_sin": pct(lb_nada["JUEGO_ONLINE"], lambda s: s > 0),
        "apuesta_con": pct(lb_con["JUEGO_ONLINE"], lambda s: s > 0),
        "n_total": len(lb),
    }

    # Factor protector: Normas familiares de tiempo de móvil (Secundaria)
    n0 = sec[sec["NORMAS_01"] == 0]
    n3 = sec[sec["NORMAS_01"] == 3]
    perfil_normas = {
        "n_sin": len(n0),
        "n_con": len(n3),
        "labels": [
            "Móvil de madrugada\n(semanal o diario)",
            "Ha visto\npornografía",
            "Malestar emocional\n(cribado)",
        ],
        "sin_normas": [
            pct(n0["MÓVIL_MADRUGADA"], lambda s: s >= 2),
            pct(n0["PORNO_01"]),
            pct(n0["MALESTAR_EMOCIONAL"]),
        ],
        "con_normas": [
            pct(n3["MÓVIL_MADRUGADA"], lambda s: s >= 2),
            pct(n3["PORNO_01"]),
            pct(n3["MALESTAR_EMOCIONAL"]),
        ],
        "calidad_sin": n0["CALIDAD_VIDA"].mean(),
        "calidad_con": n3["CALIDAD_VIDA"].mean(),
    }

    return {
        "kpis": kpis,
        "bullying": perfil_bullying,
        "madrugada": perfil_madrugada,
        "redes": perfil_redes,
        "lootbox": perfil_lootbox,
        "normas": perfil_normas,
    }


# ---------------------------------------------------------------------------
# 2. Página 1 · Panorama + Perfil Bullying por edades + Perfil Madrugada
# ---------------------------------------------------------------------------
def crear_pagina_1(m: dict) -> plt.Figure:
    fig = plt.figure(figsize=(8.27, 11.69), facecolor=C_BG)

    # Cabecera
    add_card(fig, 0.035, 0.875, 0.93, 0.095, facecolor=C_NAVY, edgecolor="none", radius=0.016)
    fig.text(0.06, 0.942, "PANTALLAS, REDES Y BIENESTAR EN EL ALUMNADO",
             fontsize=15.5, fontweight="bold", color="white", va="center", zorder=5)
    fig.text(0.06, 0.912, "Infografía de perfiles y relaciones clave  ·  5º de Primaria a FP (10–17 años)",
             fontsize=9.5, color="#D9E2EC", va="center", zorder=5)
    fig.text(0.06, 0.889,
             f"Muestra sin ponderar: {fmt_int(m['kpis']['n_total'])} estudiantes  ·  Encuesta autoinformada  ·  Asociaciones descriptivas (no causalidad)",
             fontsize=7.8, color="#F4D35E", va="center", zorder=5)

    # Tira de 4 KPIs
    kpi_items = [
        (f"{fmt_es(m['kpis']['pct_movil'])} %", "Tiene móvil con Internet",
         f"Edad mediana: {int(m['kpis']['med_movil'])} años", C_TEAL),
        (f"{fmt_es(m['kpis']['pct_porno'])} %", "Ha visto pornografía",
         f"Edad mediana: {int(m['kpis']['med_porno'])} años", C_CORAL),
        (f"{fmt_es(m['kpis']['pct_madrugada'])} %", "Móvil de madrugada",
         "Semanalmente o a diario", C_AMBER),
        (f"{fmt_es(m['kpis']['calidad_media'])} / 10", "Calidad de vida media",
         "Escala KIDSCREEN (0–10)", C_GREEN),
    ]
    card_w = 0.221
    gap = 0.0153
    for idx, (big, title, sub, accent) in enumerate(kpi_items):
        x0 = 0.035 + idx * (card_w + gap)
        add_card(fig, x0, 0.775, card_w, 0.086, facecolor=C_CARD, edgecolor=C_BORDER, radius=0.012)
        add_card(fig, x0, 0.854, card_w, 0.007, facecolor=accent, edgecolor="none", radius=0.003, zorder=1)
        fig.text(x0 + 0.014, 0.831, big, fontsize=14.5, fontweight="bold", color=accent, va="center", zorder=5)
        fig.text(x0 + 0.014, 0.806, title, fontsize=8.3, fontweight="bold", color=C_NAVY, va="center", zorder=5)
        fig.text(x0 + 0.014, 0.788, sub, fontsize=7.3, color=C_SLATE, va="center", zorder=5)

    # -----------------------------------------------------------------------
    # TARJETA 1 · Perfil Bullying segmentado por edades
    # -----------------------------------------------------------------------
    b = m["bullying"]
    add_card(fig, 0.035, 0.405, 0.93, 0.352, facecolor=C_CARD, edgecolor=C_BORDER, radius=0.014)
    add_badge(fig, 0.055, 0.733, "PERFIL 1 · CONVIVENCIA Y BULLYING POR EDADES", facecolor=C_CORAL)
    fig.text(0.055, 0.703,
             "En todas las franjas de edad, el grupo con agresión semanal declara más acceso a pornografía",
             fontsize=9.1, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.055, 0.684,
             f"% que ha visto pornografía según agresión en bullying semanal (n={fmt_int(b['n_ag1'])}) frente al resto (n={fmt_int(b['n_ag0'])}).",
             fontsize=7.9, color=C_SLATE, va="center", zorder=5)

    # Gráfico de barras agrupadas por franja de edad (izquierda)
    ax1 = fig.add_axes([0.095, 0.448, 0.505, 0.210])
    style_clean_ax(ax1)
    x1 = np.arange(len(b["franjas"]))
    w1 = 0.35
    bars0 = ax1.bar(x1 - w1 / 2, b["porno_sin"], width=w1, color=C_MUTED, label="Sin agresión semanal")
    bars1 = ax1.bar(x1 + w1 / 2, b["porno_con"], width=w1, color=C_CORAL, label="Con agresión (bullying)")
    ax1.set_xticks(x1)
    ax1.set_xticklabels(b["franjas"], fontsize=8.2, color=C_NAVY)
    ax1.set_ylim(0, 92)
    ax1.set_ylabel("% ha visto pornografía", fontsize=7.9, color=C_SLATE)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax1.set_axisbelow(True)
    for bars, col in [(bars0, C_SLATE), (bars1, C_CORAL)]:
        for bar in bars:
            val = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, val + 1.8,
                     f"{fmt_es(val)}%", ha="center", va="bottom",
                     fontsize=7.6, fontweight="bold", color=col)
    ax1.legend(loc="upper left", frameon=True, facecolor=C_CARD, edgecolor=C_BORDER, fontsize=7.5)

    # Panel derecho superior: Edad media del primer acceso por franja de edad
    add_card(fig, 0.625, 0.532, 0.322, 0.138, facecolor=C_SOFT_CORAL, edgecolor="#F1C2C9", radius=0.012, zorder=2)
    fig.text(0.640, 0.653, "Edad media 1er acceso a pornografía",
             fontsize=8.3, fontweight="bold", color=C_CORAL, va="center", zorder=5)
    fig.text(0.640, 0.631, "Franja", fontsize=7.2, fontweight="bold", color=C_SLATE, va="center", zorder=5)
    fig.text(0.752, 0.631, "Sin agr.", fontsize=7.2, fontweight="bold", color=C_SLATE, va="center", ha="center", zorder=5)
    fig.text(0.862, 0.631, "Con agr.", fontsize=7.2, fontweight="bold", color=C_CORAL, va="center", ha="center", zorder=5)
    for idx, fr in enumerate(b["franjas"]):
        yy = 0.608 - idx * 0.020
        e0 = fmt_es(b["edad_porno_sin"][idx])
        e1 = fmt_es(b["edad_porno_con"][idx])
        fig.text(0.640, yy, fr, fontsize=7.4, color=C_NAVY, va="center", zorder=5)
        fig.text(0.752, yy, f"{e0} años", fontsize=7.4, color=C_SLATE, va="center", ha="center", zorder=5)
        fig.text(0.862, yy, f"{e1} años", fontsize=7.4, fontweight="bold", color=C_CORAL, va="center", ha="center", zorder=5)

    # Panel derecho inferior: Impacto en las víctimas
    add_card(fig, 0.625, 0.422, 0.322, 0.098, facecolor=C_SOFT_TEAL, edgecolor="#B8DCE3", radius=0.012, zorder=2)
    fig.text(0.640, 0.504, "El impacto en las víctimas", fontsize=8.4, fontweight="bold", color=C_TEAL, va="center", zorder=5)
    fig.text(0.640, 0.478, f"• Malestar emocional (cribado): {fmt_es(b['vic_malestar'])} %",
             fontsize=7.3, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.640, 0.460, f"  frente al {fmt_es(b['no_imp_malestar'])} % en alumnado no implicado.",
             fontsize=7.2, color=C_SLATE, va="center", zorder=5)
    fig.text(0.640, 0.438, f"• Calidad de vida: {fmt_es(b['vic_calidad'])} / 10 (vs. {fmt_es(b['no_imp_calidad'])} / 10).",
             fontsize=7.3, color=C_NAVY, va="center", zorder=5)

    # -----------------------------------------------------------------------
    # TARJETA 2 · Perfil Uso del móvil de madrugada
    # -----------------------------------------------------------------------
    mad = m["madrugada"]
    add_card(fig, 0.035, 0.055, 0.93, 0.332, facecolor=C_CARD, edgecolor=C_BORDER, radius=0.014)
    add_badge(fig, 0.055, 0.363, "PERFIL 2 · HÁBITOS NOCTURNOS", facecolor=C_AMBER, textcolor=C_NAVY)
    fig.text(0.055, 0.333,
             "Usar el móvil de madrugada a diario coincide con casi el triple de cribado de malestar emocional",
             fontsize=9.1, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.055, 0.314,
             "Gradiente progresivo según la frecuencia de uso del móvil después de medianoche (n = 10.990 respuestas válidas).",
             fontsize=8.0, color=C_SLATE, va="center", zorder=5)

    ax2 = fig.add_axes([0.095, 0.105, 0.555, 0.185])
    style_clean_ax(ax2)
    x = np.arange(len(mad["labels"]))
    w = 0.34
    b_mal = ax2.bar(x - w / 2, mad["malestar"], width=w, color=C_CORAL, label="Malestar emocional (cribado)")
    b_smd = ax2.bar(x + w / 2, mad["smd"], width=w, color=C_TEAL, label="Uso prob. de redes (SMD-9)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(mad["labels"], fontsize=8.0, color=C_NAVY)
    ax2.set_ylim(0, 34)
    ax2.set_ylabel("% del grupo", fontsize=8, color=C_SLATE)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax2.set_axisbelow(True)
    for bars, col in [(b_mal, C_CORAL), (b_smd, C_TEAL)]:
        for bar in bars:
            val = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.8,
                     f"{fmt_es(val)}%", ha="center", va="bottom",
                     fontsize=7.6, fontweight="bold", color=col)
    ax2.legend(loc="upper left", frameon=True, facecolor=C_CARD, edgecolor=C_BORDER, fontsize=7.6)

    # Caja resumen lateral derecha de Tarjeta 2
    add_card(fig, 0.675, 0.095, 0.27, 0.195, facecolor=C_SOFT_AMBER, edgecolor="#EBD29D", radius=0.012, zorder=2)
    fig.text(0.69, 0.268, "De 'Nunca' a 'A diario'", fontsize=9.0, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.69, 0.236, f"Malestar emocional:\n{fmt_es(mad['malestar'][0])} %  →  {fmt_es(mad['malestar'][3])} %  (×2,8)",
             fontsize=8.0, fontweight="bold", color=C_CORAL, va="center", zorder=5)
    fig.text(0.69, 0.188, f"Uso prob. de redes:\n{fmt_es(mad['smd'][0])} %  →  {fmt_es(mad['smd'][3])} %  (×6,2)",
             fontsize=8.0, fontweight="bold", color=C_TEAL, va="center", zorder=5)
    fig.text(0.69, 0.138, f"Calidad de vida media:\n{fmt_es(mad['calidad'][0])}  →  {fmt_es(mad['calidad'][3])} / 10",
             fontsize=8.0, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.69, 0.108, f"(n nunca={fmt_int(mad['n'][0])} · n diario={fmt_int(mad['n'][3])})",
             fontsize=7.0, color=C_SLATE, va="center", zorder=5)

    # Pie de página 1
    fig.text(0.035, 0.025, "CodeGym · Pantallas, redes y bienestar en el alumnado  |  Página 1 de 2",
             fontsize=7.5, color=C_SLATE, va="center")
    fig.text(0.965, 0.025, "Datos: data/microdatos.csv (muestra sin pesos)",
             fontsize=7.5, color=C_SLATE, va="center", ha="right")
    return fig


# ---------------------------------------------------------------------------
# 3. Página 2 · Perfil Redes (refactorizado) + Cajas + Normas + Ética
# ---------------------------------------------------------------------------
def crear_pagina_2(m: dict) -> plt.Figure:
    fig = plt.figure(figsize=(8.27, 11.69), facecolor=C_BG)

    # Mini cabecera página 2
    add_card(fig, 0.035, 0.918, 0.93, 0.052, facecolor=C_NAVY, edgecolor="none", radius=0.012)
    fig.text(0.055, 0.944, "PERFILES DE RIESGO, FACTORES PROTECTORES Y LECTURA ÉTICA",
             fontsize=10.8, fontweight="bold", color="white", va="center", zorder=5)
    fig.text(0.945, 0.944, "Página 2 / 2", fontsize=8.5, color="#F4D35E", va="center", ha="right", zorder=5)

    # -----------------------------------------------------------------------
    # TARJETA 3 (REFACTORIZADA) · Curva por horas en redes + Mosaico 2x2 de señales
    # -----------------------------------------------------------------------
    r = m["redes"]
    add_card(fig, 0.035, 0.590, 0.93, 0.312, facecolor=C_CARD, edgecolor=C_BORDER, radius=0.014)
    add_badge(fig, 0.055, 0.879, "PERFIL 3 · TIEMPO EN REDES Y CRIBADO SMD-9", facecolor=C_TEAL)
    fig.text(0.055, 0.850,
             "A partir de 3 horas diarias entre semana se disparan el uso problemático y el malestar",
             fontsize=9.2, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.055, 0.831,
             f"Curva de escalada según horas en redes en día laborable (n={fmt_int(r['n_horas_validas'])}) y perfil del {fmt_es(r['pct_smd1'])} % con cribado SMD-9 positivo (n={fmt_int(r['n_smd1'])}).",
             fontsize=7.6, color=C_SLATE, va="center", zorder=5)

    # Izquierda: gráfico de líneas con área sombreada por horas en redes
    ax3 = fig.add_axes([0.095, 0.630, 0.455, 0.178])
    style_clean_ax(ax3)
    xh = np.arange(len(r["horas_labels"]))
    ax3.axvspan(2.5, 5.2, color=C_SOFT_CORAL, alpha=0.55, zorder=0)
    ax3.text(3.85, 38.2, "Zona 3+ h/día", fontsize=7.2, fontweight="bold", color=C_CORAL, ha="center", va="center")
    ax3.fill_between(xh, r["horas_malestar"], color=C_CORAL, alpha=0.10, zorder=1)
    ax3.fill_between(xh, r["horas_smd"], color=C_TEAL, alpha=0.12, zorder=1)
    ax3.plot(xh, r["horas_malestar"], marker="o", linewidth=2.2, markersize=5, color=C_CORAL,
             label="Malestar emocional (cribado)", zorder=3)
    ax3.plot(xh, r["horas_smd"], marker="s", linewidth=2.2, markersize=5, color=C_TEAL,
             label="Uso prob. redes (SMD-9)", zorder=3)
    for i, (vm, vs) in enumerate(zip(r["horas_malestar"], r["horas_smd"])):
        ax3.text(i, vm + 1.5, f"{fmt_es(vm)}%", ha="center", va="bottom",
                 fontsize=7.1, fontweight="bold", color=C_CORAL)
        ax3.text(i, vs + 1.4, f"{fmt_es(vs)}%", ha="center", va="bottom",
                 fontsize=7.1, fontweight="bold", color=C_TEAL)
    ax3.set_xticks(xh)
    ax3.set_xticklabels(r["horas_labels"], fontsize=7.6, color=C_NAVY)
    ax3.set_xlim(-0.3, 5.3)
    ax3.set_ylim(0, 42)
    ax3.set_ylabel("% del alumnado", fontsize=7.8, color=C_SLATE)
    ax3.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax3.legend(loc="upper left", frameon=True, facecolor=C_CARD, edgecolor=C_BORDER, fontsize=7.1)

    # Derecha: Mosaico 2x2 de tarjetas de contraste (SMD-9 positivo vs resto)
    fig.text(0.580, 0.805, "Qué acompaña al cribado SMD-9 positivo",
             fontsize=8.3, fontweight="bold", color=C_NAVY, va="center", zorder=5)

    tiles = [
        (0.580, 0.715, f"×{fmt_es(r['mal_ratio'])}", "Malestar emocional",
         f"{fmt_es(r['mal_1'])} % vs. {fmt_es(r['mal_0'])} %", C_CORAL, C_SOFT_CORAL, "#F1C2C9"),
        (0.768, 0.715, f"×{fmt_es(r['mad_ratio'])}", "Móvil de madrugada",
         f"{fmt_es(r['mad_1'])} % vs. {fmt_es(r['mad_0'])} %", C_AMBER, C_SOFT_AMBER, "#EBD29D"),
        (0.580, 0.628, f"×{fmt_es(r['vic_ratio'])}", "Victimización bullying",
         f"{fmt_es(r['vic_1'])} % vs. {fmt_es(r['vic_0'])} %", C_TEAL, C_SOFT_TEAL, "#B8DCE3"),
        (0.768, 0.628, f"{fmt_es(r['cal_diff'])} pts", "Calidad de vida",
         f"{fmt_es(r['cal_1'])} vs. {fmt_es(r['cal_0'])} / 10", C_NAVY, C_SOFT_GRAY, C_BORDER),
    ]
    tw, th = 0.178, 0.078
    for tx, ty, big, label, detail, col, bg, bdr in tiles:
        add_card(fig, tx, ty, tw, th, facecolor=bg, edgecolor=bdr, radius=0.010, zorder=2)
        fig.text(tx + 0.012, ty + 0.056, big, fontsize=13.5, fontweight="bold", color=col, va="center", zorder=5)
        fig.text(tx + 0.012, ty + 0.032, label, fontsize=7.6, fontweight="bold", color=C_NAVY, va="center", zorder=5)
        fig.text(tx + 0.012, ty + 0.014, detail, fontsize=7.0, color=C_SLATE, va="center", zorder=5)

    fig.text(0.580, 0.606,
             f"En 14–15 años: {fmt_es(r['smd_chicas_14'])} % en chicas vs. {fmt_es(r['smd_chicos_14'])} % en chicos.",
             fontsize=7.1, color=C_SLATE, va="center", zorder=5)

    # -----------------------------------------------------------------------
    # FILA MEDIA: TARJETA 4 (Cajas de botín) + TARJETA 5 (Normas familiares)
    # -----------------------------------------------------------------------
    lb = m["lootbox"]
    add_card(fig, 0.035, 0.235, 0.452, 0.338, facecolor=C_CARD, edgecolor=C_BORDER, radius=0.014)
    add_badge(fig, 0.052, 0.549, "PERFIL 4 · CAJAS DE BOTÍN (SECUNDARIA)", facecolor=C_CORAL, fontsize=7.8)
    fig.text(0.052, 0.517, "Gastar en cajas de botín se asocia\ncon más riesgo de juego (PGSI)",
             fontsize=9.0, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.052, 0.486, f"Alumnado de ESO, Bachillerato y FP (n={fmt_int(lb['n_total'])}).",
             fontsize=7.5, color=C_SLATE, va="center", zorder=5)

    ax4 = fig.add_axes([0.09, 0.315, 0.37, 0.143])
    style_clean_ax(ax4)
    x4 = np.arange(len(lb["labels"]))
    bars4 = ax4.bar(x4, lb["pgsi"], width=0.52, color=[C_MUTED, C_AMBER, C_CORAL])
    ax4.set_xticks(x4)
    ax4.set_xticklabels(lb["labels"], fontsize=7.5, color=C_NAVY)
    ax4.set_ylim(0, 46)
    ax4.set_ylabel("% riesgo PGSI", fontsize=7.5, color=C_SLATE)
    ax4.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax4.set_axisbelow(True)
    for bar, col in zip(bars4, [C_SLATE, "#B07314", C_CORAL]):
        val = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width() / 2, val + 1.2,
                 f"{fmt_es(val)} %", ha="center", va="bottom",
                 fontsize=8.2, fontweight="bold", color=col)

    fig.text(0.052, 0.268,
             f"• Apuestas online: {fmt_es(lb['apuesta_con'])} % entre quienes gastan en cajas\n"
             f"  frente al {fmt_es(lb['apuesta_sin'])} % sin gasto. (Tramo >50 $ pequeño: cautela).",
             fontsize=7.2, color=C_SLATE, va="center", zorder=5)

    # TARJETA 5 · Factor protector: Normas familiares (Secundaria)
    nf = m["normas"]
    add_card(fig, 0.513, 0.235, 0.452, 0.338, facecolor=C_CARD, edgecolor=C_BORDER, radius=0.014)
    add_badge(fig, 0.530, 0.549, "FACTOR PROTECTOR · NORMAS EN CASA", facecolor=C_GREEN, fontsize=7.8)
    fig.text(0.530, 0.517, "Tener normas de tiempo de móvil\nse asocia con hábitos más saludables",
             fontsize=9.0, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    fig.text(0.530, 0.486,
             f"Secundaria: sin normas (n={fmt_int(nf['n_sin'])}) vs. siempre (n={fmt_int(nf['n_con'])}).",
             fontsize=7.5, color=C_SLATE, va="center", zorder=5)

    ax5 = fig.add_axes([0.662, 0.315, 0.282, 0.143])
    style_clean_ax(ax5)
    y5 = np.arange(len(nf["labels"]))
    h5 = 0.35
    b_sn = ax5.barh(y5 + h5 / 2, nf["sin_normas"], height=h5, color=C_MUTED, label="Sin normas")
    b_cn = ax5.barh(y5 - h5 / 2, nf["con_normas"], height=h5, color=C_GREEN, label="Normas siempre")
    ax5.set_yticks(y5)
    ax5.set_yticklabels(nf["labels"], fontsize=7.4, color=C_NAVY)
    ax5.invert_yaxis()
    ax5.set_xlim(0, 62)
    ax5.grid(axis="x", linestyle="--", alpha=0.35, color=C_BORDER)
    ax5.set_axisbelow(True)
    for bars, col in [(b_sn, C_SLATE), (b_cn, C_GREEN)]:
        for bar in bars:
            val = bar.get_width()
            ax5.text(val + 1.0, bar.get_y() + bar.get_height() / 2,
                     f"{fmt_es(val)}%", va="center", ha="left",
                     fontsize=7.3, fontweight="bold", color=col)
    ax5.legend(loc="lower right", frameon=True, facecolor=C_CARD, edgecolor=C_BORDER, fontsize=7.0)

    fig.text(0.530, 0.268,
             f"• El móvil de madrugada baja a menos de la mitad ({fmt_es(nf['sin_normas'][0])} % → {fmt_es(nf['con_normas'][0])} %).\n"
             f"• Calidad de vida: {fmt_es(nf['calidad_con'])} / 10 con normas vs. {fmt_es(nf['calidad_sin'])} / 10 sin ellas.",
             fontsize=7.2, color=C_SLATE, va="center", zorder=5)

    # -----------------------------------------------------------------------
    # CAJA FINAL · Cómo leer esta infografía (Revisión ética y limitaciones)
    # -----------------------------------------------------------------------
    add_card(fig, 0.035, 0.055, 0.93, 0.162, facecolor=C_SOFT_AMBER, edgecolor="#EBD29D", radius=0.014)
    fig.text(0.055, 0.197, "CÓMO LEER ESTA INFOGRAFÍA  ·  LIMITACIONES Y REVISIÓN ÉTICA",
             fontsize=8.8, fontweight="bold", color=C_NAVY, va="center", zorder=5)
    notas = (
        "1. Asociación, no causalidad: que dos conductas aparezcan juntas en un grupo no prueba que una provoque la otra.\n"
        "2. Cribados, no diagnósticos: los indicadores de malestar emocional, redes (SMD-9) y juego (PGSI) son cribados orientativos.\n"
        "3. Muestra sin ponderar y parcialmente sintética: encuesta autoinformada de un único territorio; incluye registros sintéticos por privacidad.\n"
        "4. Nunca sobre personas ni centros concretos: los datos describen tendencias de grupo y no sirven para etiquetar a ningún estudiante."
    )
    fig.text(0.055, 0.122, notas, fontsize=7.4, color=C_NAVY, va="center", linespacing=1.6, zorder=5)

    # Pie de página 2
    fig.text(0.035, 0.025, "CodeGym · Pantallas, redes y bienestar en el alumnado  |  Página 2 de 2",
             fontsize=7.5, color=C_SLATE, va="center")
    fig.text(0.965, 0.025, "Generado con infografia/generar_infografia.py",
             fontsize=7.5, color=C_SLATE, va="center", ha="right")
    return fig


def main() -> None:
    df = pd.read_csv(RUTA_DATOS, sep=";")
    metricas = calcular_metricas(df)

    with PdfPages(RUTA_PDF) as pdf:
        fig1 = crear_pagina_1(metricas)
        pdf.savefig(fig1, dpi=200)
        plt.close(fig1)

        fig2 = crear_pagina_2(metricas)
        pdf.savefig(fig2, dpi=200)
        plt.close(fig2)

        info = pdf.infodict()
        info["Title"] = "Infografía · Perfiles y datos clave (CodeGym)"
        info["Subject"] = "Pantallas, redes y bienestar en el alumnado (10–17 años)"

    print(f"Infografía PDF generada correctamente en: {RUTA_PDF}")


if __name__ == "__main__":
    main()
