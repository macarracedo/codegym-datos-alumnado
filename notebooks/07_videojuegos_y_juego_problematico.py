"""Análisis agregado del gasto en micropagos/cajas de botín y juego problemático.

Ejecutar desde cualquier directorio. Lee los microdatos desde data/ y guarda
tablas, un gráfico y un resumen en resultados/07_videojuegos/.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "microdatos.csv"
OUTPUT_DIR = ROOT / "resultados" / "07_videojuegos"

SPEND_VARIABLES = {
    "MICROPAGOS": {
        "title": "Micropagos dentro del juego",
        "categories": {
            0: "Nada",
            1: "Menos de 10 €",
            2: "Entre 11 y 30 €",
            3: "Entre 31 y 50 €",
            4: "Más de 50 €",
        },
    },
    "GASTO_LOOTBOX": {
        "title": "Gasto en cajas de botín",
        "categories": {
            0: "Nada",
            1: "Menos de 10 $",
            2: "Entre 11 y 30 $",
            3: "Entre 31 y 50 $",
            4: "Más de 50 $",
        },
    },
}
OUTCOME_CATEGORIES = {
    0: "No problemático",
    1: "Riesgo bajo",
    2: "Riesgo moderado",
    3: "Juego problemático",
}


def build_table(data: pd.DataFrame, spend_variable: str) -> pd.DataFrame:
    """Devuelve el reparto del cribado dentro de cada categoría de gasto."""
    settings = SPEND_VARIABLES[spend_variable]
    paired = data[[spend_variable, "JUEGO_PROBLEMÁTICO"]].apply(
        pd.to_numeric, errors="coerce"
    ).dropna()
    paired = paired[
        paired[spend_variable].isin(settings["categories"])
        & paired["JUEGO_PROBLEMÁTICO"].isin(OUTCOME_CATEGORIES)
    ]

    counts = pd.crosstab(paired[spend_variable], paired["JUEGO_PROBLEMÁTICO"])
    counts = counts.reindex(
        index=list(settings["categories"]),
        columns=list(OUTCOME_CATEGORIES),
        fill_value=0,
    )
    totals = counts.sum(axis=1)
    percentages = counts.div(totals.replace(0, pd.NA), axis=0).mul(100)

    table = pd.DataFrame(
        {
            "gasto_codigo": list(settings["categories"]),
            "gasto_categoria": list(settings["categories"].values()),
            "n_valido": totals.to_numpy(),
            "n_no_problematico": counts[0].to_numpy(),
            "pct_no_problematico": percentages[0].to_numpy(),
            "n_riesgo_bajo": counts[1].to_numpy(),
            "pct_riesgo_bajo": percentages[1].to_numpy(),
            "n_riesgo_moderado": counts[2].to_numpy(),
            "pct_riesgo_moderado": percentages[2].to_numpy(),
            "n_juego_problematico": counts[3].to_numpy(),
            "pct_juego_problematico": percentages[3].to_numpy(),
        }
    )
    table["n_algún_nivel_cribado"] = (
        table["n_riesgo_bajo"]
        + table["n_riesgo_moderado"]
        + table["n_juego_problematico"]
    )
    table["pct_algún_nivel_cribado"] = (
        table["pct_riesgo_bajo"]
        + table["pct_riesgo_moderado"]
        + table["pct_juego_problematico"]
    )
    return table


def fmt_percent(value: object) -> str:
    if pd.isna(value):
        return "—"
    return f"{value:.1f} %"


def main() -> None:
    data = pd.read_csv(DATA_PATH, sep=";")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tables: dict[str, pd.DataFrame] = {}
    report_lines = [
        "# Videojuegos, cajas de botín y juego de apuestas",
        "",
        "Análisis descriptivo de la relación entre el gasto declarado en micropagos/cajas de botín y el indicador `JUEGO_PROBLEMÁTICO`.",
        "",
        "## Resultados",
        "",
        "Los porcentajes se calculan dentro de cada categoría de gasto y solo con registros que tienen ambas respuestas. ‘Algún nivel de cribado’ agrupa riesgo bajo, moderado y juego problemático; no equivale a un diagnóstico.",
        "",
    ]

    for variable, settings in SPEND_VARIABLES.items():
        table = build_table(data, variable)
        tables[variable] = table
        table.to_csv(
            OUTPUT_DIR / f"tabla_{variable.lower()}.csv",
            index=False,
            encoding="utf-8-sig",
            float_format="%.2f",
        )

        n_valid = int(table["n_valido"].sum())
        missing_or_invalid = len(data) - n_valid
        report_lines.extend(
            [
                f"### {settings['title']}",
                "",
                f"Respuestas válidas para ambas variables: **{n_valid:,}** de {len(data):,}; respuestas ausentes o fuera de rango en el cruce: **{missing_or_invalid:,}**.",
                "",
                "| Categoría de gasto | n válido | No problemático | Riesgo bajo | Riesgo moderado | Juego problemático | Algún nivel de cribado |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for row in table.itertuples(index=False):
            report_lines.append(
                f"| {row.gasto_categoria} | {row.n_valido:,} | "
                f"{fmt_percent(row.pct_no_problematico)} | "
                f"{fmt_percent(row.pct_riesgo_bajo)} | "
                f"{fmt_percent(row.pct_riesgo_moderado)} | "
                f"{fmt_percent(row.pct_juego_problematico)} | "
                f"{fmt_percent(row.pct_algún_nivel_cribado)} |"
            )
        report_lines.append("")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharex=True)
    bar_color = "#356b8c"
    for axis, (variable, settings) in zip(axes, SPEND_VARIABLES.items()):
        table = tables[variable]
        labels = [
            f"{category} (n={n:,})"
            for category, n in zip(table["gasto_categoria"], table["n_valido"])
        ]
        values = table["pct_algún_nivel_cribado"].fillna(0)
        bars = axis.barh(labels, values, color=bar_color, height=0.68)
        axis.set_title(settings["title"], fontsize=12, weight="bold")
        axis.set_xlim(0, 100)
        axis.set_xlabel("Respuestas con algún nivel de cribado (%)")
        axis.grid(axis="x", alpha=0.25)
        axis.set_axisbelow(True)
        axis.invert_yaxis()
        axis.tick_params(axis="y", labelsize=9)
        for bar, value, n in zip(bars, values, table["n_valido"]):
            if n:
                axis.annotate(
                    f"{value:.1f} %",
                    (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(5, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=8,
                )

    fig.suptitle(
        "Gasto en micropagos y cajas de botín según el cribado de juego problemático",
        fontsize=14,
        weight="bold",
    )
    fig.text(
        0.5,
        0.015,
        "Porcentajes entre respuestas válidas en cada grupo; datos sin ponderar. El cribado no es un diagnóstico.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    fig.savefig(OUTPUT_DIR / "gasto_y_juego_problematico.png", dpi=180)
    plt.close(fig)

    report_lines.extend(["## Hallazgo descriptivo", ""])
    for variable, settings in SPEND_VARIABLES.items():
        table = tables[variable]
        lowest_spend = table.iloc[0]
        highest_spend = table.iloc[-1]
        report_lines.append(
            f"- En {settings['title'].lower()}, la proporción con algún nivel de cribado fue "
            f"{fmt_percent(lowest_spend['pct_algún_nivel_cribado'])} en ‘{lowest_spend['gasto_categoria']}’ "
            f"y {fmt_percent(highest_spend['pct_algún_nivel_cribado'])} en ‘{highest_spend['gasto_categoria']}’."
        )
    n_problematic = sum(int(table["n_juego_problematico"].sum()) for table in tables.values())
    if n_problematic == 0:
        report_lines.append(
            "- No hay registros en la categoría 3 (‘Juego problemático’) en estos cruces; los porcentajes agrupados de cribado corresponden a riesgo bajo y moderado."
        )
    report_lines.append("")

    report_lines.extend(
        [
            "## Lectura y límites",
            "",
            "- El gráfico resume una asociación descriptiva en esta muestra; no permite afirmar que el gasto cause problemas de juego.",
            "- `JUEGO_PROBLEMÁTICO` es un cribado, no un diagnóstico clínico.",
            "- Los análisis son sin ponderar y las respuestas ausentes no se imputan. Los tamaños de muestra varían por categoría.",
            "- `GASTO_LOOTBOX` solo está disponible para secundaria según el diccionario; por tanto, ese cruce no representa a todo el alumnado.",
            "- No se hacen inferencias sobre personas ni centros concretos.",
            "",
            "## Archivos generados",
            "",
            "- `gasto_y_juego_problematico.png`: gráfico comparativo.",
            "- `tabla_micropagos.csv` y `tabla_gasto_lootbox.csv`: recuentos y porcentajes por categoría.",
        ]
    )
    (OUTPUT_DIR / "resumen.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    print(f"Resultados guardados en: {OUTPUT_DIR.relative_to(ROOT)}")
    print(f"Gráfico: {OUTPUT_DIR / 'gasto_y_juego_problematico.png'}")
    for variable, table in tables.items():
        print(f"\n{SPEND_VARIABLES[variable]['title']}:")
        print(
            table[
                [
                    "gasto_categoria",
                    "n_valido",
                    "pct_algún_nivel_cribado",
                ]
            ].to_string(index=False, float_format=lambda value: f"{value:.1f}")
        )


if __name__ == "__main__":
    main()