"""Análisis de la tarea 08: Educación afectivo-sexual y pornografía.

Ejecutar desde cualquier ruta:
    python3 notebooks/08_educacion_sexual_pornografia.py

Solo usa la biblioteca estándar de Python (sin dependencias externas).
Genera:
    - Tablas en Markdown impresas por consola.
    - Informe esquemático en resultados/08_educacion/informe.md
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "microdatos.csv"
OUT_MD = ROOT / "resultados/08_educacion/informe.md"

NIVEL_MAP = {
    "0": "Primaria",
    "1": "ESO",
    "2": "Bachillerato",
    "3": "FP bás./GM",
}

CURSO_MAP = {
    "0": "5º Primaria",
    "1": "6º Primaria",
    "2": "1º ESO",
    "3": "2º ESO",
    "4": "3º ESO",
    "5": "4º ESO",
    "6": "Bachillerato",
    "8": "FP bás./GM",
}

CURSO_ORDER = ["0", "1", "2", "3", "4", "5", "6", "8"]
NIVEL_ORDER = ["0", "1", "2", "3"]
EDU03_MAP = {
    "0": "Nunca / casi nunca",
    "1": "Ocasionalmente",
    "2": "Con frecuencia",
}


# ---------------------------------------------------------------------------
# Utilidades numéricas y estadísticas (biblioteca estándar)
# ---------------------------------------------------------------------------

def parse_float(val: str | None) -> float:
    if not val:
        return math.nan
    try:
        return float(val.replace(",", "."))
    except ValueError:
        return math.nan


def mean(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else math.nan


def variance(vals: list[float]) -> float:
    if len(vals) < 2:
        return math.nan
    m = mean(vals)
    return sum((x - m) ** 2 for x in vals) / (len(vals) - 1)


def percentile(vals: list[float], q: float) -> float:
    if not vals:
        return math.nan
    s = sorted(vals)
    pos = (len(s) - 1) * (q / 100.0)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return s[lo]
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def fmt_es(val: float, dec: int = 1, signed: bool = False) -> str:
    if math.isnan(val):
        return "—"
    s = f"{val:+.{dec}f}" if signed else f"{val:.{dec}f}"
    return s.replace(".", ",").replace("-", "−")


def pct(num: int, den: int) -> float:
    return 100.0 * num / den if den > 0 else math.nan


def sig_stars(p: float) -> str:
    if math.isnan(p):
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""


def fmt_p(p: float) -> str:
    if math.isnan(p):
        return "—"
    if p < 0.001:
        return "<0,001"
    return fmt_es(p, 3)


def chi2_2x2_p(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    if n == 0 or r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return math.nan
    exp = [(r1 * c1) / n, (r1 * c2) / n, (r2 * c1) / n, (r2 * c2) / n]
    obs = [a, b, c, d]
    chi2 = sum((o - e) ** 2 / e for o, e in zip(obs, exp))
    return math.erfc(math.sqrt(chi2 / 2.0))


def welch_t_p(x: list[float], y: list[float]) -> float:
    if len(x) < 2 or len(y) < 2:
        return math.nan
    se = math.sqrt(variance(x) / len(x) + variance(y) / len(y))
    if se == 0:
        return 1.0
    t = abs(mean(x) - mean(y)) / se
    return math.erfc(t / math.sqrt(2.0))


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    """Eliminación gaussiana con pivoteo parcial."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        if abs(M[col][col]) < 1e-14:
            M[col][col] = 1e-14
        for r in range(col + 1, n):
            factor = M[r][col] / M[col][col]
            for j in range(col, n + 1):
                M[r][j] -= factor * M[col][j]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][j] * x[j] for j in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def invert_matrix(A: list[list[float]]) -> list[list[float]]:
    n = len(A)
    cols = []
    for j in range(n):
        e = [1.0 if i == j else 0.0 for i in range(n)]
        cols.append(solve_linear(A, e))
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def logistic_regression(
    X: list[list[float]], y: list[float], names: list[str]
) -> dict[str, tuple[float, float, float, float]]:
    """Regresión logística por Newton-Raphson (IRLS).

    Devuelve {nombre: (OR, IC95_inf, IC95_sup, p_valor)}.
    """
    n = len(y)
    k = len(X[0])
    beta = [0.0] * k

    for _ in range(50):
        grad = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for i in range(n):
            xi = X[i]
            z = sum(xi[j] * beta[j] for j in range(k))
            z = max(-30.0, min(30.0, z))
            p = 1.0 / (1.0 + math.exp(-z))
            w = max(1e-10, p * (1.0 - p))
            diff = y[i] - p
            for j in range(k):
                if xi[j] == 0.0:
                    continue
                grad[j] += xi[j] * diff
                wxi = w * xi[j]
                for m in range(j, k):
                    if xi[m] != 0.0:
                        H[j][m] += wxi * xi[m]
        for j in range(k):
            H[j][j] += 1e-9
            for m in range(j):
                H[j][m] = H[m][j]
        step = solve_linear(H, grad)
        for j in range(k):
            beta[j] += step[j]
        if max(abs(s) for s in step) < 1e-8:
            break

    # Matriz de información de Fisher final
    I = [[0.0] * k for _ in range(k)]
    for i in range(n):
        xi = X[i]
        z = max(-30.0, min(30.0, sum(xi[j] * beta[j] for j in range(k))))
        p = 1.0 / (1.0 + math.exp(-z))
        w = max(1e-10, p * (1.0 - p))
        for j in range(k):
            if xi[j] == 0.0:
                continue
            wxi = w * xi[j]
            for m in range(j, k):
                if xi[m] != 0.0:
                    I[j][m] += wxi * xi[m]
    for j in range(k):
        I[j][j] += 1e-12
        for m in range(j):
            I[j][m] = I[m][j]
    cov = invert_matrix(I)

    out = {}
    for j, nm in enumerate(names):
        b = beta[j]
        se = math.sqrt(max(0.0, cov[j][j]))
        zv = abs(b / se) if se > 0 else 0.0
        pv = math.erfc(zv / math.sqrt(2.0))
        out[nm] = (math.exp(b), math.exp(b - 1.96 * se), math.exp(b + 1.96 * se), pv)
    return out


def ols_regression(
    X: list[list[float]], y: list[float], names: list[str]
) -> dict[str, tuple[float, float, float, float]]:
    """Regresión lineal OLS. Devuelve {nombre: (beta, IC95_inf, IC95_sup, p_valor)}."""
    n = len(y)
    k = len(X[0])
    XtX = [[0.0] * k for _ in range(k)]
    Xty = [0.0] * k
    for i in range(n):
        xi = X[i]
        yi = y[i]
        for j in range(k):
            if xi[j] == 0.0:
                continue
            Xty[j] += xi[j] * yi
            for m in range(j, k):
                if xi[m] != 0.0:
                    XtX[j][m] += xi[j] * xi[m]
    for j in range(k):
        XtX[j][j] += 1e-12
        for m in range(j):
            XtX[j][m] = XtX[m][j]

    beta = solve_linear(XtX, Xty)
    sse = 0.0
    for i in range(n):
        pred = sum(X[i][j] * beta[j] for j in range(k))
        sse += (y[i] - pred) ** 2
    s2 = sse / (n - k)
    cov = invert_matrix(XtX)

    out = {}
    for j, nm in enumerate(names):
        b = beta[j]
        se = math.sqrt(max(0.0, s2 * cov[j][j]))
        tv = abs(b / se) if se > 0 else 0.0
        pv = math.erfc(tv / math.sqrt(2.0))
        out[nm] = (b, b - 1.96 * se, b + 1.96 * se, pv)
    return out


def load_rows() -> list[dict[str, str]]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


# ---------------------------------------------------------------------------
# Construcción de tablas
# ---------------------------------------------------------------------------

def tabla_1_panorama(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Curso | N | Edu. centro | Quiere más | Casa: nunca | Casa: ocasional | Casa: frec. | Porno sí | Edad 1.º (med.) | Antes curso ant. | Semanal+ (total) | BPS (total / cons.) | Peor trato muj. |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in CURSO_ORDER:
        sub = [r for r in rows if r["CURSO"] == c]
        n = len(sub)
        e1 = pct(sum(1 for r in sub if r["EDU_SEXUAL_01"] == "1"), sum(1 for r in sub if r["EDU_SEXUAL_01"] in ("0", "1")))
        e2 = pct(sum(1 for r in sub if r["EDU_SEXUAL_02"] == "1"), sum(1 for r in sub if r["EDU_SEXUAL_02"] in ("0", "1")))
        h_den = sum(1 for r in sub if r["EDU_SEXUAL_03"] in ("0", "1", "2"))
        h0 = pct(sum(1 for r in sub if r["EDU_SEXUAL_03"] == "0"), h_den)
        h1 = pct(sum(1 for r in sub if r["EDU_SEXUAL_03"] == "1"), h_den)
        h2 = pct(sum(1 for r in sub if r["EDU_SEXUAL_03"] == "2"), h_den)
        p1_den = sum(1 for r in sub if r["PORNO_01"] in ("0", "1"))
        p1 = pct(sum(1 for r in sub if r["PORNO_01"] == "1"), p1_den)

        pairs = [(parse_float(r["PORNO_02"]), parse_float(r["EDAD"])) for r in sub if r["PORNO_02"]]
        ages = [a for a, _ in pairs]
        antes = pct(sum(1 for a, ed in pairs if a <= ed - 2), len(pairs))
        sem_tot = pct(sum(1 for r in sub if r["PORNO_05"] in ("3", "4", "5")), p1_den)

        bps_den = sum(1 for r in sub if r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"))
        bps_num = sum(1 for r in sub if r["USO_PROBLEMÁTICO_PORNO"] == "1")
        bps_c_den = sum(1 for r in sub if r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1") and r["PORNO_01"] == "1")
        bps_str = f"{fmt_es(pct(bps_num, bps_den))}% / {fmt_es(pct(bps_num, bps_c_den))}%" if bps_den else "—"

        tr_den = sum(1 for r in sub if r["PORNO_TRATO"] in ("0", "1", "2"))
        tr_str = f"{fmt_es(pct(sum(1 for r in sub if r['PORNO_TRATO'] == '2'), tr_den))}%" if tr_den else "—"

        lines.append(
            f"| **{CURSO_MAP[c]}** | {fmt_int(n)}"
            + f" | {fmt_es(e1)}% | {fmt_es(e2)}% | {fmt_es(h0)}% | {fmt_es(h1)}% | {fmt_es(h2)}%"
            + f" | {fmt_es(p1)}% | {fmt_es(mean(ages), 2)} ({fmt_es(percentile(ages, 50), 1)})"
            + f" | {fmt_es(antes)}% | {fmt_es(sem_tot)}% | {bps_str} | {tr_str} |"
        )
    return "\n".join(lines)


def _fila_edu01(label: str, sub: list[dict[str, str]]) -> str:
    valid = [r for r in sub if r["EDU_SEXUAL_01"] in ("0", "1") and r["PORNO_01"] in ("0", "1")]
    g0 = [r for r in valid if r["EDU_SEXUAL_01"] == "0"]
    g1 = [r for r in valid if r["EDU_SEXUAL_01"] == "1"]

    a = sum(1 for r in g1 if r["PORNO_01"] == "1")
    c = sum(1 for r in g0 if r["PORNO_01"] == "1")
    p_por = chi2_2x2_p(a, len(g1) - a, c, len(g0) - c)
    por0, por1 = pct(c, len(g0)), pct(a, len(g1))

    ag0 = [parse_float(r["PORNO_02"]) for r in g0 if r["PORNO_02"]]
    ag1 = [parse_float(r["PORNO_02"]) for r in g1 if r["PORNO_02"]]
    _ = welch_t_p(ag1, ag0)

    w0_d = sum(1 for r in g0 if r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"))
    w0_n = sum(1 for r in g0 if r["PORNO_05"] in ("3", "4", "5"))
    w1_d = sum(1 for r in g1 if r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"))
    w1_n = sum(1 for r in g1 if r["PORNO_05"] in ("3", "4", "5"))

    bc0_d = sum(1 for r in g0 if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"))
    bc0_n = sum(1 for r in g0 if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] == "1")
    bc1_d = sum(1 for r in g1 if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"))
    bc1_n = sum(1 for r in g1 if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] == "1")
    if bc0_d and bc1_d:
        p_bps = chi2_2x2_p(bc1_n, bc1_d - bc1_n, bc0_n, bc0_d - bc0_n)
        bps_s = f"{fmt_es(pct(bc0_n, bc0_d))}% → {fmt_es(pct(bc1_n, bc1_d))}%{sig_stars(p_bps)}"
    else:
        bps_s = "—"

    t0_d = sum(1 for r in g0 if r["PORNO_TRATO"] in ("0", "1", "2"))
    t0_n = sum(1 for r in g0 if r["PORNO_TRATO"] == "2")
    t1_d = sum(1 for r in g1 if r["PORNO_TRATO"] in ("0", "1", "2"))
    t1_n = sum(1 for r in g1 if r["PORNO_TRATO"] == "2")
    if t0_d and t1_d:
        p_tr = chi2_2x2_p(t1_n, t1_d - t1_n, t0_n, t0_d - t0_n)
        diff_t = pct(t1_n, t1_d) - pct(t0_n, t0_d)
        tr_s = f"{fmt_es(pct(t0_n, t0_d))}% → {fmt_es(pct(t1_n, t1_d))}% ({fmt_es(diff_t, signed=True)} pp){sig_stars(p_tr)}"
    else:
        tr_s = "—"

    diff_p = por1 - por0
    return (
        f"| {label} | {fmt_int(len(g0))} / {fmt_int(len(g1))}"
        + f" | {fmt_es(por0)}% → {fmt_es(por1)}% ({fmt_es(diff_p, signed=True)} pp){sig_stars(p_por)}"
        + f" | {fmt_es(mean(ag0), 2)} → {fmt_es(mean(ag1), 2)}"
        + f" | {fmt_es(pct(w0_n, w0_d))}% → {fmt_es(pct(w1_n, w1_d))}%"
        + f" | {bps_s} | {tr_s} |"
    )


def tabla_2_centro(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Etapa / Curso | N (No / Sí) | Porno sí (No → Sí) | Edad 1.º (No → Sí) | Semanal+ \\| cons. | BPS \\| cons. | Peor trato muj. (No → Sí) |",
        "|---|---:|---:|---:|---:|---:|---:|",
        _fila_edu01("**Global (sin ajustar)**", rows),
        _fila_edu01("**Primaria**", [r for r in rows if r["NIVEL_EDUCATIVO"] == "0"]),
        _fila_edu01("↳ 5º Primaria", [r for r in rows if r["CURSO"] == "0"]),
        _fila_edu01("↳ 6º Primaria", [r for r in rows if r["CURSO"] == "1"]),
        _fila_edu01("**ESO**", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"]),
        _fila_edu01("↳ 1º ESO", [r for r in rows if r["CURSO"] == "2"]),
        _fila_edu01("↳ 2º ESO", [r for r in rows if r["CURSO"] == "3"]),
        _fila_edu01("↳ 3º ESO", [r for r in rows if r["CURSO"] == "4"]),
        _fila_edu01("↳ 4º ESO", [r for r in rows if r["CURSO"] == "5"]),
        _fila_edu01("**Bachillerato**", [r for r in rows if r["NIVEL_EDUCATIVO"] == "2"]),
        _fila_edu01("**FP bás./GM**", [r for r in rows if r["NIVEL_EDUCATIVO"] == "3"]),
    ]
    return "\n".join(lines)


def tabla_3_casa(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Etapa | En casa se habla | N | Porno sí | Edad 1.º | Semanal+ \\| cons. | BPS (total) | BPS \\| cons. | Peor trato muj. |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for niv in NIVEL_ORDER:
        sub = [r for r in rows if r["NIVEL_EDUCATIVO"] == niv and r["EDU_SEXUAL_03"] in ("0", "1", "2") and r["PORNO_01"] in ("0", "1")]
        for i, k in enumerate(["0", "1", "2"]):
            g = [r for r in sub if r["EDU_SEXUAL_03"] == k]
            p1 = pct(sum(1 for r in g if r["PORNO_01"] == "1"), len(g))
            ag = [parse_float(r["PORNO_02"]) for r in g if r["PORNO_02"]]
            wd = sum(1 for r in g if r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"))
            wn = sum(1 for r in g if r["PORNO_05"] in ("3", "4", "5"))
            bd = sum(1 for r in g if r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"))
            bn = sum(1 for r in g if r["USO_PROBLEMÁTICO_PORNO"] == "1")
            bcd = sum(1 for r in g if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"))
            bcn = sum(1 for r in g if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] == "1")
            td = sum(1 for r in g if r["PORNO_TRATO"] in ("0", "1", "2"))
            tn = sum(1 for r in g if r["PORNO_TRATO"] == "2")
            et = f"**{NIVEL_MAP[niv]}**" if i == 0 else ""
            lines.append(
                f"| {et} | {EDU03_MAP[k]} | {fmt_int(len(g))}"
                + f" | {fmt_es(p1)}% | {fmt_es(mean(ag), 2)} | {fmt_es(pct(wn, wd))}%"
                + f" | {f'{fmt_es(pct(bn, bd))}%' if bd else '—'}"
                + f" | {f'{fmt_es(pct(bcn, bcd))}%' if bcd else '—'}"
                + f" | {f'{fmt_es(pct(tn, td))}%' if td else '—'} |"
            )
    return "\n".join(lines)


def tabla_4_combinada_eso(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Centro (`EDU_SEXUAL_01`) | Casa (`EDU_SEXUAL_03`) | N | Porno sí | BPS \\| cons. | Peor trato muj. | % 3º–4º ESO | % Mujeres |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    eso = [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"]
    for e1 in ["0", "1"]:
        for e3 in ["0", "1", "2"]:
            g = [r for r in eso if r["EDU_SEXUAL_01"] == e1 and r["EDU_SEXUAL_03"] == e3 and r["PORNO_01"] in ("0", "1")]
            p1 = pct(sum(1 for r in g if r["PORNO_01"] == "1"), len(g))
            gb = [r for r in g if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1")]
            bp = pct(sum(1 for r in gb if r["USO_PROBLEMÁTICO_PORNO"] == "1"), len(gb))
            gt = [r for r in g if r["PORNO_01"] == "1" and r["PORNO_TRATO"] in ("0", "1", "2")]
            tr = pct(sum(1 for r in gt if r["PORNO_TRATO"] == "2"), len(gt))
            c34 = pct(sum(1 for r in g if r["CURSO"] in ("4", "5")), len(g))
            muj = pct(sum(1 for r in g if r["SEXO"] == "1"), sum(1 for r in g if r["SEXO"] in ("0", "1")))
            lines.append(
                f"| {'Sí' if e1 == '1' else 'No'} | {EDU03_MAP[e3]} | {fmt_int(len(g))}"
                + f" | {fmt_es(p1)}% | {fmt_es(bp)}% | {fmt_es(tr)}% | {fmt_es(c34)}% | {fmt_es(muj)}% |"
            )
    return "\n".join(lines)


def tabla_5_trato_sexo(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Curso | Hombres: No → Sí (dif.) | Mujeres: No → Sí (dif.) |",
        "|---|---:|---:|",
    ]
    for c in ["2", "3", "4", "5", "6", "8"]:
        celdas = []
        for sx in ["0", "1"]:
            g0 = [r for r in rows if r["CURSO"] == c and r["SEXO"] == sx and r["EDU_SEXUAL_01"] == "0" and r["PORNO_TRATO"] in ("0", "1", "2")]
            g1 = [r for r in rows if r["CURSO"] == c and r["SEXO"] == sx and r["EDU_SEXUAL_01"] == "1" and r["PORNO_TRATO"] in ("0", "1", "2")]
            p0 = pct(sum(1 for r in g0 if r["PORNO_TRATO"] == "2"), len(g0))
            p1 = pct(sum(1 for r in g1 if r["PORNO_TRATO"] == "2"), len(g1))
            celdas.append(f"{fmt_es(p0)}% → {fmt_es(p1)}% ({fmt_es(p1 - p0, signed=True)} pp)")
        lines.append(f"| **{CURSO_MAP[c]}** | {celdas[0]} | {celdas[1]} |")
    return "\n".join(lines)


def _design_matrix(
    sub: list[dict[str, str]], include_normas07: bool = False
) -> tuple[list[list[float]], list[dict[str, str]], list[str]]:
    cursos = sorted({r["CURSO"] for r in sub})
    names = ["intercept", "EDU_CENTRO", "CASA_OCAS", "CASA_FREC"]
    if include_normas07:
        names.append("NORMAS07_ALTA")
    names += ["MUJER"] + [f"C_{c}" for c in cursos[1:]]
    X, used = [], []
    for r in sub:
        if r["EDU_SEXUAL_01"] not in ("0", "1"):
            continue
        if r["EDU_SEXUAL_03"] not in ("0", "1", "2"):
            continue
        if r["SEXO"] not in ("0", "1"):
            continue
        if include_normas07 and r["NORMAS_07"] not in ("0", "1", "2", "3"):
            continue
        row = [
            1.0,
            1.0 if r["EDU_SEXUAL_01"] == "1" else 0.0,
            1.0 if r["EDU_SEXUAL_03"] == "1" else 0.0,
            1.0 if r["EDU_SEXUAL_03"] == "2" else 0.0,
        ]
        if include_normas07:
            row.append(1.0 if r["NORMAS_07"] in ("2", "3") else 0.0)
        row += [1.0 if r["SEXO"] == "1" else 0.0] + [
            1.0 if r["CURSO"] == c else 0.0 for c in cursos[1:]
        ]
        X.append(row)
        used.append(r)
    return X, used, names


def _fmt_or(t: tuple[float, float, float, float]) -> str:
    orv, lo, hi, pv = t
    return f"OR {fmt_es(orv, 2)} [{fmt_es(lo, 2)}–{fmt_es(hi, 2)}]{sig_stars(pv)}"


def tabla_6_modelos(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Resultado (muestra) | N | Edu. centro | Casa: ocasional | Casa: frecuente | Mujer vs. hombre |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    specs = [
        ("Ha visto porno (global)", rows, lambda r: r["PORNO_01"] in ("0", "1"), lambda r: r["PORNO_01"] == "1"),
        ("1.er acceso intencionado (cons.)", rows, lambda r: r["PORNO_04"] in ("0", "1"), lambda r: r["PORNO_04"] == "0"),
        ("Consumo semanal+ (cons.)", rows, lambda r: r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"), lambda r: r["PORNO_05"] in ("3", "4", "5")),
        ("Consumo diario+ (cons.)", rows, lambda r: r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"), lambda r: r["PORNO_05"] in ("4", "5")),
        ("Cribado BPS (sec. total)", rows, lambda r: r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Cribado BPS \\| cons. (sec.)", rows, lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Cribado BPS \\| cons. (ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Peor trato mujeres (sec. cons.)", rows, lambda r: r["PORNO_TRATO"] in ("0", "1", "2"), lambda r: r["PORNO_TRATO"] == "2"),
        ("Peor trato mujeres (ESO cons.)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["PORNO_TRATO"] in ("0", "1", "2"), lambda r: r["PORNO_TRATO"] == "2"),
        ("*Contraste:* conoce OnlyFans (ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["ONLYFANS_01"] in ("0", "1"), lambda r: r["ONLYFANS_01"] == "1"),
        ("*Contraste:* recibe *sexting* (ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["SEXTING_01"] in ("0", "1", "2", "3"), lambda r: r["SEXTING_01"] in ("1", "2", "3")),
    ]

    for label, sub, flt, yfn in specs:
        X, used, names = _design_matrix([r for r in sub if flt(r)])
        y = [1.0 if yfn(r) else 0.0 for r in used]
        res = logistic_regression(X, y, names)
        lines.append(
            f"| {label} | {fmt_int(len(used))}"
            + f" | {_fmt_or(res['EDU_CENTRO'])} | {_fmt_or(res['CASA_OCAS'])}"
            + f" | {_fmt_or(res['CASA_FREC'])} | {_fmt_or(res['MUJER'])} |"
        )

    # OLS: edad del primer contacto
    X_o, used_o, names_o = _design_matrix([r for r in rows if r["PORNO_02"]])
    y_o = [parse_float(r["PORNO_02"]) for r in used_o]
    res_o = ols_regression(X_o, y_o, names_o)

    def _fmt_b(t: tuple[float, float, float, float]) -> str:
        b, lo, hi, pv = t
        return f"β {fmt_es(b, 2, True)} [{fmt_es(lo, 2, True)}, {fmt_es(hi, 2, True)}] a{sig_stars(pv)}"

    lines.append(
        f"| **Edad 1.er contacto (OLS, cons.)** | {fmt_int(len(used_o))}"
        + f" | {_fmt_b(res_o['EDU_CENTRO'])} | {_fmt_b(res_o['CASA_OCAS'])}"
        + f" | {_fmt_b(res_o['CASA_FREC'])} | {_fmt_b(res_o['MUJER'])} |"
    )
    return "\n".join(lines)


def tabla_7_demanda(rows: list[dict[str, str]]) -> str:
    lines = [
        "| Perfil del alumnado | N | Quiere más edu. (`EDU_SEXUAL_02`) |",
        "|---|---:|---:|",
    ]
    perfiles = [
        ("No recibió en el centro", lambda r: r["EDU_SEXUAL_01"] == "0"),
        ("Sí recibió en el centro", lambda r: r["EDU_SEXUAL_01"] == "1"),
        ("En casa: nunca / casi nunca", lambda r: r["EDU_SEXUAL_03"] == "0"),
        ("En casa: ocasionalmente", lambda r: r["EDU_SEXUAL_03"] == "1"),
        ("En casa: con frecuencia", lambda r: r["EDU_SEXUAL_03"] == "2"),
        ("No ha visto pornografía", lambda r: r["PORNO_01"] == "0"),
        ("Ha visto pornografía (sin BPS)", lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] == "0"),
        ("Ha visto pornografía (BPS = 1)", lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
    ]
    for label, fn in perfiles:
        g = [r for r in rows if fn(r) and r["EDU_SEXUAL_02"] in ("0", "1")]
        p = pct(sum(1 for r in g if r["EDU_SEXUAL_02"] == "1"), len(g))
        lines.append(f"| {label} | {fmt_int(len(g))} | {fmt_es(p)}% |")
    return "\n".join(lines)


def tabla_8_normas07(rows: list[dict[str, str]]) -> str:
    """Ampliación con NORMAS_07 (familia habla de riesgos de Internet)."""
    lines_desc = [
        "| Etapa | % `NORMAS_07` alta | Porno sí (baja → alta) | BPS \\| cons. (baja → alta) | Peor trato muj. (baja → alta) |",
        "|---|---:|---:|---:|---:|",
    ]
    for niv in NIVEL_ORDER:
        sub = [r for r in rows if r["NIVEL_EDUCATIVO"] == niv and r["NORMAS_07"] in ("0", "1", "2", "3")]
        p_alta = pct(sum(1 for r in sub if r["NORMAS_07"] in ("2", "3")), len(sub))
        g0 = [r for r in sub if r["NORMAS_07"] in ("0", "1") and r["PORNO_01"] in ("0", "1")]
        g1 = [r for r in sub if r["NORMAS_07"] in ("2", "3") and r["PORNO_01"] in ("0", "1")]
        pr0 = pct(sum(1 for r in g0 if r["PORNO_01"] == "1"), len(g0))
        pr1 = pct(sum(1 for r in g1 if r["PORNO_01"] == "1"), len(g1))
        b0 = [r for r in g0 if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1")]
        b1 = [r for r in g1 if r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1")]
        bps_s = (
            f"{fmt_es(pct(sum(1 for r in b0 if r['USO_PROBLEMÁTICO_PORNO'] == '1'), len(b0)))}% → "
            f"{fmt_es(pct(sum(1 for r in b1 if r['USO_PROBLEMÁTICO_PORNO'] == '1'), len(b1)))}%"
            if b0 and b1
            else "—"
        )
        t0 = [r for r in g0 if r["PORNO_TRATO"] in ("0", "1", "2")]
        t1 = [r for r in g1 if r["PORNO_TRATO"] in ("0", "1", "2")]
        tr_s = (
            f"{fmt_es(pct(sum(1 for r in t0 if r['PORNO_TRATO'] == '2'), len(t0)))}% → "
            f"{fmt_es(pct(sum(1 for r in t1 if r['PORNO_TRATO'] == '2'), len(t1)))}%"
            if t0 and t1
            else "—"
        )
        lines_desc.append(
            f"| **{NIVEL_MAP[niv]}** | {fmt_es(p_alta)}% | {fmt_es(pr0)}% → {fmt_es(pr1)}% | {bps_s} | {tr_s} |"
        )

    lines_mod = [
        "",
        "**Modelos ajustados por `CURSO`, `SEXO`, `EDU_SEXUAL_01`, `EDU_SEXUAL_03` y `NORMAS_07` (a menudo/siempre vs. nunca/a veces):**",
        "",
        "| Resultado (muestra) | N | Edu. centro | Casa: ocasional | Casa: frecuente | `NORMAS_07` alta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    specs = [
        ("Ha visto porno (global)", rows, lambda r: r["PORNO_01"] in ("0", "1"), lambda r: r["PORNO_01"] == "1"),
        ("Consumo semanal+ (cons.)", rows, lambda r: r["PORNO_05"] in ("0", "1", "2", "3", "4", "5"), lambda r: r["PORNO_05"] in ("3", "4", "5")),
        ("Cribado BPS \\| cons. (sec.)", rows, lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Cribado BPS \\| cons. (ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["PORNO_01"] == "1" and r["USO_PROBLEMÁTICO_PORNO"] in ("0", "1"), lambda r: r["USO_PROBLEMÁTICO_PORNO"] == "1"),
        ("Peor trato mujeres (sec. cons.)", rows, lambda r: r["PORNO_TRATO"] in ("0", "1", "2"), lambda r: r["PORNO_TRATO"] == "2"),
        ("Peor trato mujeres (ESO cons.)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["PORNO_TRATO"] in ("0", "1", "2"), lambda r: r["PORNO_TRATO"] == "2"),
        ("*Contraste:* conoce OnlyFans (ESO)", [r for r in rows if r["NIVEL_EDUCATIVO"] == "1"], lambda r: r["ONLYFANS_01"] in ("0", "1"), lambda r: r["ONLYFANS_01"] == "1"),
    ]
    for label, sub, flt, yfn in specs:
        X, used, names = _design_matrix([r for r in sub if flt(r)], include_normas07=True)
        y = [1.0 if yfn(r) else 0.0 for r in used]
        res = logistic_regression(X, y, names)
        lines_mod.append(
            f"| {label} | {fmt_int(len(used))}"
            + f" | {_fmt_or(res['EDU_CENTRO'])} | {_fmt_or(res['CASA_OCAS'])}"
            + f" | {_fmt_or(res['CASA_FREC'])} | {_fmt_or(res['NORMAS07_ALTA'])} |"
        )
    return "\n".join(lines_desc + lines_mod)


def build_markdown(rows: list[dict[str, str]]) -> str:
    t1 = tabla_1_panorama(rows)
    t2 = tabla_2_centro(rows)
    t3 = tabla_3_casa(rows)
    t4 = tabla_4_combinada_eso(rows)
    t5 = tabla_5_trato_sexo(rows)
    t6 = tabla_6_modelos(rows)
    t7 = tabla_7_demanda(rows)
    t8 = tabla_8_normas07(rows)

    n_tot = fmt_int(len(rows))
    return f"""# Educación afectivo-sexual y pornografía por etapas

> Análisis generado automáticamente por `notebooks/08_educacion_sexual_pornografia.py` sobre `data/microdatos.csv` (`N = {n_tot}`).
> Gráficos generados por `notebooks/08_graficos_educacion_sexual.py` en `resultados/08_educacion/figuras/`.

## Síntesis ejecutiva

- **Pregunta:** ¿qué relación hay entre recibir educación afectivo-sexual (`EDU_SEXUAL_01`, `EDU_SEXUAL_03`) y la relación con la pornografía a lo largo de las etapas?
- **Respuesta breve:** **la edad media declarada del primer contacto es similar en ambos grupos**, pero **sí una asociación sólida con la mirada crítica** sobre la desigualdad de género en la pornografía y una **asociación moderada con menor uso problemático (BPS)** cuando existe conversación ocasional en casa.
- **Limitaciones clave:** encuesta transversal, autoinformada y sin pesos; registros parcialmente sintéticos; `USO_PROBLEMÁTICO_PORNO` es un **cribado (BPS), no un diagnóstico**; `EDU_SEXUAL_01` solo pregunta por el *curso anterior* (sin duración, enfoque ni calidad). **Asociación ≠ causalidad.**

```text
¿Qué se asocia con la educación afectivo-sexual (ajustado por curso y sexo)?
├── Primer contacto / edad de inicio ... La encuesta no permite establecer qué ocurrió primero
├── Percepción crítica (peor trato muj.) SÍ, fuerte y consistente (centro OR 1,60 · casa OR 1,47–1,60)
├── Cribado BPS entre consumidores ..... PARCIAL (centro ns salvo 2º ESO; casa ocasional OR 0,81 en sec. / 0,75 en ESO)
├── Contraste digital (NORMAS_07) ...... Leve menor exposición (OR 0,89*), suma crítica (OR 1,34***), NO baja BPS
└── Demanda de más formación ........... ALTA (66%–68% entre consumidores vs. 40% en no consumidores)
```

---

## 1. Panorama por etapa y curso

{t1}

- **Lectura:** en 4º ESO la cobertura escolar alcanza su máximo (83,5%), pero el **84,4%** del alumnado consumidor ya había tenido su primer contacto *antes del curso anterior*.

![Panorama de cobertura, consumo y timing del primer contacto](figuras/01_panorama_etapas.png)

---

## 2. Educación en el centro (`EDU_SEXUAL_01`) vs. pornografía

Comparación **No** vs. **Sí** (recibió educación afectivo-sexual el curso anterior). Significación: `* p < 0,05`, `** p < 0,01`, `*** p < 0,001`.

{t2}

---

## 3. Conversación en casa (`EDU_SEXUAL_03`) vs. pornografía

{t3}

---

## 4. Efecto combinado centro × casa en ESO

{t4}

- **Ojo con la confusión:** los grupos con centro + casa tienen más alumnado de 3º–4º ESO y mayor porcentaje de mujeres → ver ajuste multivariante en las secciones 6 y 8.

---

## 5. Percepción de trato desigual (`PORNO_TRATO`) por curso y sexo

Porcentaje que considera que la pornografía **trata peor a las mujeres**, según `EDU_SEXUAL_01` (No → Sí).

{t5}

![Percepción de trato desigual en la pornografía por curso y sexo](figuras/02_trato_desigual_sexo_curso.png)

---

## 6. Modelos multivariantes ajustados por `CURSO` y `SEXO`

Regresiones logísticas (`OR [IC 95%]`) y lineal (`β` en años para `PORNO_02`).

{t6}

- **Interpretación de la paradoja en `PORNO_01`:** la educación escolar también se asocia positivamente con **conocer OnlyFans** y **recibir *sexting*** → apunta a **causalidad inversa / intervención reactiva**, **madurez** o **sesgo de recuerdo y franqueza**, no a que la charla provoque el consumo.

![Forest plot de odds ratios ajustados](figuras/03_forest_plot_or.png)

---

## 7. Demanda de más educación (`EDU_SEXUAL_02`)

{t7}

---

## 8. Ampliación: mediación digital familiar (`NORMAS_07`) como contraste

`NORMAS_07` mide si la familia habla de **riesgos de Internet** en general (`baja` = nunca / a veces; `alta` = a menudo / siempre; se excluye «no aplica»). Sirve para separar la conversación específica sobre sexualidad (`EDU_SEXUAL_03`) de la mediación digital genérica.

{t8}

- **Qué aporta `NORMAS_07`:** a diferencia de `EDU_SEXUAL_*`, **no tiene sesgo positivo con OnlyFans** (`OR = 0,96` ns) y muestra una ligera asociación inversa con `PORNO_01` (`OR = 0,89*`). Suma percepción crítica (`OR = 1,34***`), pero **no se asocia a menor frecuencia de cribado positivo BPS** entre consumidores (`OR = 1,24*`, compatible con reacción familiar ante uso problemático). Una menor frecuencia de cribado positivo BPS sigue asociada con **hablar ocasionalmente de sexualidad en casa** (`OR = 0,73**` en sec.; `0,67**` en ESO).

![Efecto combinado en ESO y contraste con NORMAS_07](figuras/04_combinada_y_normas07.png)

---

## Conclusiones operativas

1. **Timing:** adelantar la educación afectivo-sexual y digital antes de 1º–2º ESO (en 5º–6º de Primaria ya hay contacto mayoritariamente accidental).
2. **Asociaciones observadas:** la formación en el centro y el diálogo familiar se asocian claramente con una **actitud crítica** frente a la desigualdad en la pornografía (especialmente en chicos de 3º–4º ESO y FP).
3. **Alianza escuela–familia:** hablar **ocasionalmente** de sexualidad en casa se asocia a menor cribado BPS entre consumidores incluso tras controlar por `NORMAS_07`; la mediación genérica sobre riesgos de Internet no sustituye ese diálogo.
4. **Demanda del alumnado:** la formación actual no sobra; dos de cada tres consumidores piden **más educación afectivo-sexual**.
"""


def main() -> None:
    rows = load_rows()
    md = build_markdown(rows)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md, encoding="utf-8")
    print(md)
    print(f"\n[OK] Informe guardado en: {OUT_MD}")


if __name__ == "__main__":
    main()
