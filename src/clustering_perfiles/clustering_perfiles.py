"""Issue #18 · Clustering no supervisado de perfiles de hábitos digitales.

Agrupa al alumnado de `data/microdatos.csv` (11.435 registros) en 5 perfiles
interpretables usando exclusivamente 9 dimensiones equilibradas de hábitos
digitales (comunes a Primaria y Secundaria), sin incluir variables de
bienestar, salud mental ni sociodemográficas para evitar circularidad.

Implementación de K-Means++ y Silhouette en NumPy puro (sin dependencias
adicionales a pandas, numpy y matplotlib).

Nota ética: los indicadores externos cruzados son cribados, no diagnósticos;
los datos carecen de pesos poblacionales y contienen un pequeño porcentaje de
registros sintéticos. Las relaciones descritas son asociaciones, no causalidad.

Ejecución desde la raíz del repositorio:
    .venv/bin/python src/clustering_perfiles/clustering_perfiles.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_PATH = Path("data/microdatos.csv")
OUT_DIR = Path("src/clustering_perfiles/output")

RRSS_COLS = [
    "INSTAGRAM",
    "TIKTOK",
    "FACEBOOK",
    "PINTEREST",
    "PEOPLE",
    "ASKFM",
    "TELEGRAM",
    "YOUTUBE",
    "WHATSAPP",
    "TINDER",
    "TUMBLR",
    "BEREAL",
    "WECHAT",
    "TWITCH",
    "BUMBLE",
    "TWITTER",
    "SNAPCHAT",
    "OTRAS",
]

DIM_LABELS = {
    "movil_nocturno_clase": "Móvil nocturno\ny en clase",
    "tiempo_rrss": "Tiempo en\nredes sociales",
    "num_rrss": "Nº de redes\nsociales",
    "exposicion_rrss": "Exposición y\npublic. RRSS",
    "sexting_desconocidos": "Sexting y\ndesconocidos",
    "pornografia": "Exposición a\npornografía",
    "videojuegos_intensidad": "Intensidad\nvideojuegos",
    "videojuegos_gasto": "Gasto en\nvideojuegos",
    "conflicto_familiar": "Conflicto y\nejemplo fam.",
}

PERFIL_ORDER = [
    "Uso digital moderado",
    "Uso moderado con conflicto familiar",
    "Uso social intensivo en redes",
    "Perfil gamer con gasto elevado",
    "Alta exposición y uso nocturno",
]


def construir_dimensiones(df: pd.DataFrame) -> pd.DataFrame:
    """Construye 9 dimensiones equilibradas de hábitos digitales (Primaria y Secundaria)."""
    d = pd.DataFrame(index=df.index)

    # 1. Uso nocturno y escolar del móvil (0–3)
    d["movil_nocturno_clase"] = df[
        ["DUERME_MÓVIL", "MÓVIL_MADRUGADA", "USAN_MÓVIL_CLASE"]
    ].mean(axis=1)

    # 2. Tiempo en redes sociales (0–5; código 6 = "No lo sé" -> NaN)
    t_sem = df["TIEMPO_RRSS_SEMANAL"].replace(6, np.nan)
    t_fin = df["TIEMPO_RRSS_FINDE"].replace(6, np.nan)
    d["tiempo_rrss"] = pd.concat([t_sem, t_fin], axis=1).mean(axis=1)

    # 3. Amplitud de redes registradas (0–18)
    d["num_rrss"] = df[RRSS_COLS].sum(axis=1, min_count=1)

    # 4. Exposición y publicación en redes (0–1)
    hab = df[["HÁBITOS_REDES1", "HÁBITOS_REDES2", "HÁBITOS_REDES3"]].mean(axis=1) / 3.0
    d["exposicion_rrss"] = pd.concat(
        [df["VARIOS_PERFILES"], df["PERFIL_PÚBLICO"], hab], axis=1
    ).mean(axis=1)

    # 5. Sexting y contacto con desconocidos (0–3)
    d["sexting_desconocidos"] = df[
        [
            "SEXTING_01",
            "SEXTING_02",
            "SEXTING_03",
            "SEXTING_04",
            "CONTACTO_D01",
            "CONTACTO_D02",
            "CONTACTO_D03",
        ]
    ].mean(axis=1)

    # 6. Pornografía (0 si no ha visto; 1 + PORNO_05/5 si ha visto; escala 0–2)
    d["pornografia"] = np.where(
        df["PORNO_01"] == 0,
        0.0,
        np.where(df["PORNO_01"] == 1, 1.0 + df["PORNO_05"].fillna(0) / 5.0, np.nan),
    )

    # 7. Intensidad de videojuegos (0–1)
    hrs = np.where(df["FRECUENCIA_JUEGO"] == 0, 0.0, df["HORAS_SEMANALES_VIDEOJUEGOS"])
    hrs_norm = np.clip(hrs, 0, 40) / 40.0
    viol = np.where(df["FRECUENCIA_JUEGO"] == 0, 0.0, df["VIDEOJUEGOS_VIOLENTOS"])
    d["videojuegos_intensidad"] = pd.concat(
        [
            df["FRECUENCIA_JUEGO"] / 3.0,
            pd.Series(hrs_norm, index=df.index),
            pd.Series(viol, index=df.index),
        ],
        axis=1,
    ).mean(axis=1)

    # 8. Gasto en videojuegos (0–4; 0 si no juega)
    gv = np.where(df["FRECUENCIA_JUEGO"] == 0, 0.0, df["GASTO_VIDEOJUEGOS"])
    mp = np.where(df["FRECUENCIA_JUEGO"] == 0, 0.0, df["MICROPAGOS"])
    d["videojuegos_gasto"] = pd.concat(
        [pd.Series(gv, index=df.index), pd.Series(mp, index=df.index)], axis=1
    ).mean(axis=1)

    # 9. Conflicto y ejemplo familiar con pantallas (0–3; 4 = "No aplica" -> NaN)
    d["conflicto_familiar"] = df[["NORMAS_08", "NORMAS_09", "NORMAS_10"]].replace(
        4, np.nan
    ).mean(axis=1)

    return d


def kmeans_pp(
    X: np.ndarray,
    k: int,
    n_init: int = 15,
    max_iter: int = 150,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, float]:
    """K-Means con inicialización K-Means++ en NumPy puro."""
    rng = np.random.default_rng(seed)
    n, m = X.shape
    best_inertia = np.inf
    best_labels = np.zeros(n, dtype=int)
    best_centers = np.zeros((k, m), dtype=float)

    for _ in range(n_init):
        centers = np.empty((k, m), dtype=float)
        centers[0] = X[rng.integers(n)]
        dist2 = np.sum((X - centers[0]) ** 2, axis=1)
        for i in range(1, k):
            total = dist2.sum()
            if total == 0:
                centers[i] = X[rng.integers(n)]
            else:
                probs = dist2 / total
                centers[i] = X[rng.choice(n, p=probs)]
            new_d2 = np.sum((X - centers[i]) ** 2, axis=1)
            dist2 = np.minimum(dist2, new_d2)

        labels = np.zeros(n, dtype=int)
        for _ in range(max_iter):
            dists = np.sum((X[:, None, :] - centers[None, :, :]) ** 2, axis=2)
            labels = np.argmin(dists, axis=1)
            new_centers = np.array(
                [
                    X[labels == j].mean(axis=0) if np.any(labels == j) else centers[j]
                    for j in range(k)
                ]
            )
            if np.allclose(centers, new_centers, atol=1e-5):
                centers = new_centers
                break
            centers = new_centers

        inertia = float(np.sum((X - centers[labels]) ** 2))
        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels.copy()
            best_centers = centers.copy()

    return best_labels, best_centers, best_inertia


def silhouette_sample(
    X: np.ndarray, labels: np.ndarray, sample_size: int = 2500, seed: int = 42
) -> float:
    """Índice de Silhouette medio sobre una muestra aleatoria."""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=min(sample_size, len(X)), replace=False)
    Xs, ls = X[idx], labels[idx]
    sq = np.sum(Xs ** 2, axis=1, keepdims=True)
    D = np.sqrt(np.maximum(sq + sq.T - 2.0 * (Xs @ Xs.T), 0.0))
    uniq = np.unique(ls)
    s = np.zeros(len(Xs), dtype=float)
    for i in range(len(Xs)):
        same = ls == ls[i]
        same[i] = False
        a = D[i, same].mean() if np.any(same) else 0.0
        b = min(D[i, ls == u].mean() for u in uniq if u != ls[i])
        denom = max(a, b)
        s[i] = (b - a) / denom if denom > 0 else 0.0
    return float(s.mean())


def etiquetar_y_ordenar_perfiles(
    centers: np.ndarray, labels: np.ndarray, dim_names: list[str]
) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Asigna nombres de forma determinista por firma de centroide y reordena 0..4."""
    idx_map = {name: i for i, name in enumerate(dim_names)}
    remaining = set(range(len(centers)))
    name_to_raw: dict[str, int] = {}

    # 1. Mayor gasto en videojuegos
    c_gamer = max(remaining, key=lambda c: centers[c, idx_map["videojuegos_gasto"]])
    name_to_raw["Perfil gamer con gasto elevado"] = c_gamer
    remaining.remove(c_gamer)

    # 2. Mayor conflicto familiar (de los restantes)
    c_conf = max(remaining, key=lambda c: centers[c, idx_map["conflicto_familiar"]])
    name_to_raw["Uso moderado con conflicto familiar"] = c_conf
    remaining.remove(c_conf)

    # 3. Mayor sexting + pornografía (de los restantes)
    c_exp = max(
        remaining,
        key=lambda c: centers[c, idx_map["sexting_desconocidos"]]
        + centers[c, idx_map["pornografia"]],
    )
    name_to_raw["Alta exposición y uso nocturno"] = c_exp
    remaining.remove(c_exp)

    # 4. Menor media global de las 9 dimensiones (de los restantes)
    c_mod = min(remaining, key=lambda c: centers[c].mean())
    name_to_raw["Uso digital moderado"] = c_mod
    remaining.remove(c_mod)

    # 5. Restante
    c_soc = remaining.pop()
    name_to_raw["Uso social intensivo en redes"] = c_soc

    # Reordenar 0..4 según PERFIL_ORDER
    ordered_raw = [name_to_raw[name] for name in PERFIL_ORDER]
    raw_to_new = {raw: new for new, raw in enumerate(ordered_raw)}

    new_labels = np.array([raw_to_new[l] for l in labels], dtype=int)
    new_centers = centers[ordered_raw]
    return new_labels, new_centers, list(PERFIL_ORDER)


def asignar_perfil(valores_dimensiones: dict, modelo: dict) -> dict:
    """Asigna el perfil más cercano a un conjunto de valores de las 9 dimensiones."""
    dims = modelo["dimensiones"]
    medianas = modelo["preprocesado"]["medianas"]
    medias = modelo["preprocesado"]["medias"]
    stds = modelo["preprocesado"]["stds"]

    z_vec = np.empty(len(dims), dtype=float)
    imputadas = []
    for i, dim in enumerate(dims):
        val = valores_dimensiones.get(dim)
        if val is None or (isinstance(val, float) and np.isnan(val)):
            val = medianas[dim]
            imputadas.append(dim)
        z_vec[i] = (float(val) - medias[dim]) / stds[dim]

    distancias = {}
    for p in modelo["perfiles"]:
        c = np.array([p["centroide_z"][dim] for dim in dims], dtype=float)
        distancias[p["nombre"]] = float(np.linalg.norm(z_vec - c))

    perfil_asignado = min(distancias, key=distancias.get)
    perfil_id = next(
        p["id"] for p in modelo["perfiles"] if p["nombre"] == perfil_asignado
    )
    inv = {k: 1.0 / (v + 1e-9) for k, v in distancias.items()}
    suma_inv = sum(inv.values())
    afinidad_relativa = {k: round(100.0 * val / suma_inv, 1) for k, val in inv.items()}

    return {
        "perfil_id": perfil_id,
        "perfil": perfil_asignado,
        "dimensiones_imputadas": imputadas,
        "distancias_euclideas": {k: round(v, 3) for k, v in distancias.items()},
        "afinidad_relativa_pct": afinidad_relativa,
    }


def _configurar_estilo() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#CCCCCC",
            "axes.linewidth": 0.8,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )


def graficar_heatmap_perfiles(
    centers: np.ndarray,
    dim_names: list[str],
    perfil_names: list[str],
    counts: list[int],
    n_total: int,
    path: Path,
) -> None:
    """Genera el mapa de calor de los centroides z-score (5 perfiles × 9 dimensiones)."""
    fig, ax = plt.subplots(figsize=(13.0, 5.8))
    vmax = float(np.ceil(np.max(np.abs(centers)) * 2) / 2)
    im = ax.imshow(centers, cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")

    xlabels = [DIM_LABELS[d] for d in dim_names]
    ylabels = [
        f"{p}\n(n = {c:,} · {100 * c / n_total:.1f}%)".replace(",", ".")
        for p, c in zip(perfil_names, counts)
    ]

    ax.set_xticks(np.arange(len(dim_names)))
    ax.set_xticklabels(xlabels, fontsize=8.8)
    ax.set_yticks(np.arange(len(perfil_names)))
    ax.set_yticklabels(ylabels, fontsize=9.5)

    for i in range(centers.shape[0]):
        for j in range(centers.shape[1]):
            val = centers[i, j]
            text_color = "white" if abs(val) > vmax * 0.55 else "#111111"
            ax.text(
                j,
                i,
                f"{val:+.2f}",
                ha="center",
                va="center",
                color=text_color,
                fontsize=9.5,
                fontweight="bold" if abs(val) >= 0.75 else "normal",
            )

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cbar.set_label("Media estandarizada (z-score respecto al conjunto analizado)", fontsize=9)

    ax.set_title(
        "Perfiles de hábitos digitales (centroides z-score · K-Means++ con k = 5)",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    fig.text(
        0.5,
        0.015,
        f"Fuente: microdatos CodeGym (n = {n_total:,}). Solo hábitos digitales (sin bienestar ni sociodemográficas). Cribados, no diagnósticos · Sin pesos · Asociación, no causalidad.".replace(
            ",", "."
        ),
        ha="center",
        fontsize=8,
        color="#555555",
    )
    fig.tight_layout(rect=[0, 0.05, 1, 0.98])
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main() -> None:
    _configurar_estilo()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH, sep=";")
    print(f"Dataset cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas")

    dims_df = construir_dimensiones(df)
    dim_names = list(dims_df.columns)

    print("\n% de valores perdidos por dimensión:")
    miss_pct = (dims_df.isna().mean() * 100).round(2)
    print(miss_pct.to_string())

    valid_mask = dims_df.notna().sum(axis=1) >= 7
    n_valid = int(valid_mask.sum())
    print(
        f"\nAlumnado incluido (≥7/9 dimensiones válidas): {n_valid:,} / {len(df):,} ({100 * n_valid / len(df):.1f}%)"
    )

    X_df = dims_df.loc[valid_mask].copy()
    medianas = X_df.median()
    for c in dim_names:
        X_df[c] = X_df[c].fillna(medianas[c])

    medias = X_df.mean()
    stds = X_df.std(ddof=0)
    X = ((X_df - medias) / stds).values

    # Evaluación de k = 3..6 (solo en consola para justificar k = 5 en el README)
    print("\nEvaluación de k (K-Means++, n_init=15, max_iter=150):")
    resultados_k = {}
    for k in (3, 4, 5, 6):
        labels_k, centers_k, inertia_k = kmeans_pp(X, k, n_init=15, max_iter=150, seed=42)
        sil_k = silhouette_sample(X, labels_k, sample_size=2500, seed=42)
        sizes_k = pd.Series(labels_k).value_counts().sort_index().to_dict()
        resultados_k[k] = (labels_k, centers_k, inertia_k, sil_k)
        print(
            f"  k={k} | inercia={inertia_k:8.0f} | silhouette={sil_k:.3f} | tamaños={sizes_k}"
        )

    # Modelo final con k = 5
    k_final = 5
    raw_labels, raw_centers, final_inertia, final_sil = resultados_k[k_final]
    labels, centers, perfil_names = etiquetar_y_ordenar_perfiles(
        raw_centers, raw_labels, dim_names
    )

    counts = [int(np.sum(labels == i)) for i in range(k_final)]
    print(f"\n=== CENTROIDES (z-score) · k={k_final} ===")
    cent_df = pd.DataFrame(centers, columns=dim_names, index=perfil_names).round(2)
    cent_df["n"] = counts
    cent_df["%"] = [round(100.0 * c / n_valid, 1) for c in counts]
    print(cent_df.to_string())

    # Validación externa (variables NO incluidas en el clustering)
    sub = df.loc[valid_mask].copy()
    sub["perfil_id"] = labels
    sub["perfil"] = [perfil_names[i] for i in labels]

    ext_rows = []
    for pid, pname in enumerate(perfil_names):
        g = sub[sub["perfil_id"] == pid]
        ext_rows.append(
            {
                "id": pid,
                "perfil": pname,
                "n": int(len(g)),
                "pct_muestra": round(100.0 * len(g) / n_valid, 1),
                "edad_med": round(float(g["EDAD"].mean()), 2),
                "pct_mujer": round(float(g["SEXO"].mean() * 100), 1),
                "pct_secundaria": round(float((g["CURSO"] >= 2).mean() * 100), 1),
                "calidad_vida": round(float(g["CALIDAD_VIDA"].mean()), 2),
                "pct_malestar": round(float(g["MALESTAR_EMOCIONAL"].mean() * 100), 1),
                "pct_smd": round(float(g["SOCIAL_MEDIA_DISORDER"].mean() * 100), 1),
                "pct_igd": round(float(g["TRASTORNO_USO_VIDEOJUEGOS"].mean() * 100), 1),
                "pct_bullying": round(float(g["VICTIMIZACIÓN_BULLYING"].mean() * 100), 1),
                "pct_cyber": round(float(g["VICTIMIZACIÓN_CYBERBULLYING"].mean() * 100), 1),
                "pct_porno_prob": round(float(g["USO_PROBLEMÁTICO_PORNO"].mean() * 100), 1),
            }
        )
    ext_df = pd.DataFrame(ext_rows)
    print("\n=== VALIDACIÓN EXTERNA (variables NO incluidas en el clustering) ===")
    print(ext_df.drop(columns=["id"]).to_string(index=False))

    # Guardar modelo JSON
    modelo = {
        "meta": {
            "fuente": str(DATA_PATH),
            "algoritmo": "K-Means++ (NumPy puro)",
            "k": k_final,
            "n_init": 15,
            "max_iter": 150,
            "seed": 42,
            "n_dataset": int(len(df)),
            "n_analizado": n_valid,
            "criterio_inclusion": "al menos 7 de 9 dimensiones válidas",
            "inercia": round(final_inertia, 2),
            "silhouette_muestra_2500": round(final_sil, 4),
            "nota_etica": "Cribados, no diagnósticos; sin pesos poblacionales; datos parcialmente sintéticos; asociación, no causalidad.",
        },
        "dimensiones": dim_names,
        "preprocesado": {
            "medianas": {c: round(float(medianas[c]), 6) for c in dim_names},
            "medias": {c: round(float(medias[c]), 6) for c in dim_names},
            "stds": {c: round(float(stds[c]), 6) for c in dim_names},
        },
        "perfiles": [],
    }
    for pid, pname in enumerate(perfil_names):
        row = ext_rows[pid]
        modelo["perfiles"].append(
            {
                "id": pid,
                "nombre": pname,
                "n": row["n"],
                "pct_muestra": row["pct_muestra"],
                "centroide_z": {
                    dim: round(float(centers[pid, j]), 6)
                    for j, dim in enumerate(dim_names)
                },
                "validacion_externa": {
                    k: v
                    for k, v in row.items()
                    if k not in ("id", "perfil", "n", "pct_muestra")
                },
            }
        )

    json_path = OUT_DIR / "modelo_clustering.json"
    json_path.write_text(
        json.dumps(modelo, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Generar el mapa de calor de los 5 perfiles con sus valores z-score
    graficar_heatmap_perfiles(
        centers, dim_names, perfil_names, counts, n_valid, OUT_DIR / "perfiles_heatmap.png"
    )

    # Demostración rápida de inferencia para un usuario nuevo
    ejemplo = {
        "movil_nocturno_clase": 2.3,
        "tiempo_rrss": 4.0,
        "num_rrss": 7,
        "exposicion_rrss": 0.7,
        "sexting_desconocidos": 0.4,
        "pornografia": 0.0,
        "videojuegos_intensidad": 0.2,
        "videojuegos_gasto": 0.0,
        "conflicto_familiar": None,  # ejemplo con valor faltante imputado con la mediana
    }
    pred = asignar_perfil(ejemplo, modelo)
    print("\n=== DEMO asignación de un perfil nuevo (inferencia) ===")
    print("Entrada:", ejemplo)
    print("Perfil más cercano:", pred["perfil"], f"(id={pred['perfil_id']})")
    print("Dimensiones imputadas con mediana:", pred["dimensiones_imputadas"])
    print("Distancias euclídeas:", pred["distancias_euclideas"])

    print(f"\nArchivos generados en {OUT_DIR}/:")
    for p in sorted(OUT_DIR.iterdir()):
        print(f"  - {p.name} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
