"""Análisis estadístico y figuras a partir de results/raw/*.csv.

Uso:  python experiments/analyze.py
Genera en results/: summary.csv, h1_jps_vs_astar.csv, h2_theta_vs_astar.csv,
complexity.csv, discarded.csv, report.json y figures/*.png
"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES = os.environ.get("PATHBENCH_RESULTS", os.path.join(ROOT, "results"))
FIG = os.path.join(RES, "figures")
ALGS = ["Dijkstra", "A*", "Theta*", "JPS"]
# Paleta categórica validada (orden fijo) + marcador distinto por algoritmo
COLORS = {"Dijkstra": "#257de0", "A*": "#f47230", "Theta*": "#00b894", "JPS": "#f2a600"}
MARKERS = {"Dijkstra": "o", "A*": "s", "Theta*": "^", "JPS": "D"}
B = 2000          # remuestreos bootstrap
SEED = 2026


def bootstrap_ci(values, stat=np.median, B=B, seed=SEED):
    rng = np.random.default_rng(seed)
    v = np.asarray(values)
    idx = rng.integers(0, len(v), size=(B, len(v)))
    boots = np.array([stat(v[i]) for i in idx])
    return float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def holm(pvals):
    p = np.asarray(pvals, dtype=float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def load():
    files = sorted(glob.glob(os.path.join(RES, "raw", "*.csv")))
    if not files:
        sys.exit("No hay resultados en results/raw. Ejecute run_experiments.py primero.")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["inst"] = (df["size"].astype(str) + "_" + df["density"].astype(str) + "_"
                  + df["map_id"].astype(str) + "_" + df["pair_id"].astype(str))
    return df


def wide(df, col):
    return df.pivot_table(index=["size", "density", "inst"], columns="algorithm",
                          values=col).reset_index()


def main():
    os.makedirs(FIG, exist_ok=True)
    df = load()
    report = {"instances": int(df["inst"].nunique()), "rows": int(len(df))}

    # --- verificación de optimalidad -------------------------------------
    opt = {}
    for a in ALGS:
        d = df[df.algorithm == a]
        opt[a] = {
            "max_rel_excess_vs_dijkstra": float(((d.cost - d.optimal_cost) / d.optimal_cost).max()),
            "min_rel_excess_vs_dijkstra": float(((d.cost - d.optimal_cost) / d.optimal_cost).min()),
        }
    report["optimality"] = opt

    # --- resumen por configuración (medianas) -----------------------------
    summ = (df.groupby(["size", "density", "algorithm"])
              [["time_ms", "expanded", "generated", "touched", "memory_kib", "length", "turns"]]
              .median().reset_index())
    summ.to_csv(os.path.join(RES, "summary.csv"), index=False)

    # Resumen agregado por algoritmo (todas las instancias)
    T = wide(df, "time_ms")
    agg = {}
    for a in ALGS:
        d = df[df.algorithm == a]
        s = T["Dijkstra"] / T[a]
        agg[a] = {
            "time_ms_median": float(d.time_ms.median()),
            "expanded_median": float(d.expanded.median()),
            "generated_median": float(d.generated.median()),
            "memory_kib_median": float(d.memory_kib.median()),
            "turns_median": float(d.turns.median()),
            "speedup_vs_dijkstra_median": float(s.median()),
        }
    report["aggregate"] = agg

    # aceleración S(X) por configuración
    sp_rows = []
    for (size, dens), g in T.groupby(["size", "density"]):
        for a in ["A*", "Theta*", "JPS"]:
            sp_rows.append({"size": size, "density": dens, "algorithm": a,
                            "S_median": float((g["Dijkstra"] / g[a]).median())})
    sp = pd.DataFrame(sp_rows)
    sp.to_csv(os.path.join(RES, "speedup.csv"), index=False)

    # --- H1: JPS vs A* en tiempo ------------------------------------------
    h1 = []
    for (size, dens), g in T.groupby(["size", "density"]):
        diff = g["A*"] - g["JPS"]
        rt = g["A*"] / g["JPS"]
        w = stats.wilcoxon(diff, alternative="two-sided")
        lo, hi = bootstrap_ci(rt.values)
        h1.append({"size": size, "density": dens, "n": len(g), "RT_median": float(rt.median()),
                   "RT_ci_low": lo, "RT_ci_high": hi, "jps_faster_frac": float((diff > 0).mean()),
                   "W": float(w.statistic), "p": float(w.pvalue)})
    h1 = pd.DataFrame(h1)
    h1["p_holm"] = holm(h1["p"])
    h1["winner"] = np.where(h1["p_holm"] >= 0.05, "sin diferencia",
                            np.where(h1["RT_median"] > 1, "JPS", "A*"))
    h1.to_csv(os.path.join(RES, "h1_jps_vs_astar.csv"), index=False)

    # Ajuste de umbral: R_T vs densidad (pooled por densidad)
    pooled = []
    for dens, g in T.groupby("density"):
        rt = g["A*"] / g["JPS"]
        lo, hi = bootstrap_ci(rt.values)
        pooled.append({"density": dens, "RT_median": float(rt.median()), "ci": [lo, hi]})
    report["h1_by_density"] = pooled

    # Nodos: N_exp(A*)/N_exp(JPS)
    E = wide(df, "expanded")
    report["expanded_ratio_astar_over_jps_median"] = float((E["A*"] / E["JPS"]).median())
    Tc = wide(df, "touched")
    report["touched_ratio_jps_over_astar_median"] = float((Tc["JPS"] / Tc["A*"]).median())

    # --- H2: Theta* vs A* --------------------------------------------------
    L = wide(df, "length")
    h2 = []
    for (size, dens), g in L.groupby(["size", "density"]):
        tg = T[(T["size"] == size) & (T["density"] == dens)]
        diff = g["A*"] - g["Theta*"]
        rho = g["Theta*"] / g["A*"]
        w = stats.wilcoxon(diff, alternative="greater")
        tr = tg["Theta*"] / tg["A*"]
        rlo, rhi = bootstrap_ci(rho.values)
        tlo, thi = bootstrap_ci(tr.values)
        h2.append({"size": size, "density": dens, "n": len(g), "rho_median": float(rho.median()),
                   "rho_ci_low": rlo, "rho_ci_high": rhi, "p": float(w.pvalue),
                   "time_ratio_median": float(tr.median()), "time_ratio_ci_low": tlo,
                   "time_ratio_ci_high": thi,
                   "comparable": bool(tlo >= 0.8 and thi <= 1.25)})
    h2 = pd.DataFrame(h2)
    h2["p_holm"] = holm(h2["p"])
    h2.to_csv(os.path.join(RES, "h2_theta_vs_astar.csv"), index=False)
    rho_all = (L["Theta*"] / L["A*"])
    tr_all = (T["Theta*"] / T["A*"])
    report["h2_pooled"] = {"rho_median": float(rho_all.median()), "rho_ci": bootstrap_ci(rho_all.values),
                           "rho_min": float(rho_all.min()), "rho_max": float(rho_all.max()),
                           "time_ratio_median": float(tr_all.median()),
                           "time_ratio_ci": bootstrap_ci(tr_all.values)}
    G = wide(df, "turns")
    report["turns_median"] = {a: float(G[a].median()) for a in ALGS}
    report["turns_theta_over_astar_median"] = float((G["Theta*"] / G["A*"].replace(0, np.nan)).median())

    # --- Complejidad empírica: log T = log c + k log|V| --------------------
    comp = []
    rng = np.random.default_rng(SEED)
    for metric in ["time_ms", "expanded", "memory_kib"]:
        for a in ALGS:
            for dens in sorted(df.density.unique()):
                d = df[(df.algorithm == a) & (df.density == dens)]
                x = np.log(d.n_free.values.astype(float))
                y = np.log(d[metric].values.astype(float))
                k, c = np.polyfit(x, y, 1)
                idx = rng.integers(0, len(x), size=(B, len(x)))
                ks = np.array([np.polyfit(x[i], y[i], 1)[0] for i in idx])
                r2 = np.corrcoef(x, y)[0, 1] ** 2
                comp.append({"metric": metric, "algorithm": a, "density": dens, "n": len(d),
                             "k": float(k), "k_ci_low": float(np.percentile(ks, 2.5)),
                             "k_ci_high": float(np.percentile(ks, 97.5)), "r2": float(r2)})
    comp = pd.DataFrame(comp)
    comp.to_csv(os.path.join(RES, "complexity.csv"), index=False)

    # --- Pares descartados -------------------------------------------------
    inst = pd.read_csv(os.path.join(RES, "instances.csv"))
    disc = inst.groupby("density")[["tries", "disconnected"]].sum().reset_index()
    disc["discarded_frac"] = disc.disconnected / disc.tries
    disc.to_csv(os.path.join(RES, "discarded.csv"), index=False)

    with open(os.path.join(RES, "report.json"), "w") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)

    figures(df, summ, h1, h2, comp)
    print(json.dumps(report, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------------------
def _style(plt):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#888888",
        "axes.linewidth": 0.6, "axes.grid": True, "grid.color": "#e6e6e6",
        "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": "#555555", "ytick.color": "#555555", "axes.labelcolor": "#333333",
        "legend.frameon": False, "savefig.dpi": 200, "lines.linewidth": 2,
    })


def figures(df, summ, h1, h2, comp):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _style(plt)
    sizes = sorted(df["size"].unique())
    dens = sorted(df.density.unique())

    # Figuras 3 y 4: tiempo y nodos medianos vs tamaño, un panel por densidad
    for metric, fname, ylabel in [("time_ms", "fig3_tiempo.png", "Tiempo de búsqueda, mediana (ms)"),
                                  ("expanded", "fig4_nodos.png", "Nodos expandidos, mediana")]:
        fig, axes = plt.subplots(1, 4, figsize=(9.5, 2.9), sharey=True)
        for ax, d in zip(axes, dens):
            for a in ALGS:
                s = summ[(summ.algorithm == a) & (summ.density == d)].sort_values("size")
                ax.plot(s["size"], s[metric], color=COLORS[a], marker=MARKERS[a],
                        markersize=5, label=a, markeredgecolor="white", markeredgewidth=0.8)
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_xticks(sizes)
            ax.set_xticklabels([str(s) for s in sizes])
            ax.set_title(f"Densidad {int(d * 100)} %", fontsize=9, color="#333333")
            ax.set_xlabel("Lado del mapa (celdas)")
        axes[0].set_ylabel(ylabel)
        axes[0].legend(loc="upper left", fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, fname))
        plt.close(fig)

    # Figura 5: R_T = T(A*)/T(JPS) por densidad, una línea por tamaño (escala secuencial azul)
    seq = ["#9dc8f7", "#519ced", "#2370cd", "#0e3d7e"]
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for c, s in zip(seq, sizes):
        g = h1[h1["size"] == s].sort_values("density")
        x = g.density * 100
        ax.errorbar(x, g.RT_median, yerr=[g.RT_median - g.RT_ci_low, g.RT_ci_high - g.RT_median],
                    color=c, marker="o", markersize=5, capsize=3, label=f"{s} × {s}", lw=2)
    ax.axhline(1.0, color="#666666", lw=1, ls="--")
    ax.text(10, 1.005, "igual tiempo (R_T = 1)", va="bottom", fontsize=8, color="#555555")
    ax.set_xticks([10, 20, 30, 40])
    ax.set_xlabel("Densidad de obstáculos (%)")
    ax.set_ylabel("R_T = T(A*) / T(JPS), mediana")
    ax.legend(title="Tamaño", fontsize=8, title_fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig5_rt_jps.png"))
    plt.close(fig)

    # Figura 6: H2, rho y razón de tiempos por densidad (dos paneles, mismo eje x)
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.0))
    for c, s in zip(seq, sizes):
        g = h2[h2["size"] == s].sort_values("density")
        x = g.density * 100
        axes[0].errorbar(x, g.rho_median, yerr=[g.rho_median - g.rho_ci_low, g.rho_ci_high - g.rho_median],
                         color=c, marker="o", markersize=5, capsize=3, label=f"{s} × {s}", lw=2)
        axes[1].errorbar(x, g.time_ratio_median,
                         yerr=[g.time_ratio_median - g.time_ratio_ci_low, g.time_ratio_ci_high - g.time_ratio_median],
                         color=c, marker="o", markersize=5, capsize=3, label=f"{s} × {s}", lw=2)
    axes[0].set_ylabel("ρ = L(Theta*) / L(A*), mediana")
    axes[1].set_ylabel("T(Theta*) / T(A*), mediana")
    axes[1].axhspan(0.8, 1.25, color="#efefef", zorder=0)
    axes[1].text(10, 1.22, "margen de comparabilidad [0,8; 1,25]", fontsize=7, color="#555555", va="top")
    for ax in axes:
        ax.set_xticks([10, 20, 30, 40])
        ax.set_xlabel("Densidad de obstáculos (%)")
    axes[0].legend(title="Tamaño", fontsize=8, title_fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig6_theta.png"))
    plt.close(fig)

    # Figura 7: exponente k de escalamiento del tiempo con IC 95 %
    fig, ax = plt.subplots(figsize=(5.6, 3.1))
    c = comp[comp.metric == "time_ms"]
    offs = {"Dijkstra": -1.8, "A*": -0.6, "Theta*": 0.6, "JPS": 1.8}
    for a in ALGS:
        g = c[c.algorithm == a].sort_values("density")
        x = g.density * 100 + offs[a]
        ax.errorbar(x, g.k, yerr=[g.k - g.k_ci_low, g.k_ci_high - g.k], fmt=MARKERS[a],
                    color=COLORS[a], markersize=6, capsize=3, label=a,
                    markeredgecolor="white", markeredgewidth=0.8, lw=1.5)
    ax.set_xticks([10, 20, 30, 40])
    ax.set_xlabel("Densidad de obstáculos (%)")
    ax.set_ylabel("Exponente k (T ≈ c·|V|^k)")
    ax.legend(fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.15))
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig7_exponente.png"))
    plt.close(fig)


if __name__ == "__main__":
    main()
