"""Regenerate every Section 6 asset from the Excel results.

Usage:
    cd code
    python build_section6.py

Reads  resultados_experimentos_paper/excel/<exp>/<rep>/<setting>/summary.xlsx
Writes doc/section6/tables/*.tex and doc/section6/figures/savings_cdf.{pdf,png}
and prints a digest of every computed value.

Aggregation convention: each summary.xlsx already holds the per-replication
mean over the 500 test episodes; here we average those means over the 10
replications. Savings are computed per replication as
(M - VFA) / M * 100 on "Cost per request", then averaged.
"""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from section6_config import (BASE_ROWS, BASE_SCENARIO, BASE_TABLE, EXCEL_DIR,
                             FIGURE, FIGURES_DIR, M, REPLICATIONS, SAVINGS_LABEL,
                             SENS_ROWS, SENS_TABLES, TABLES_DIR, VFA)


# ---------------------------------------------------------------------------
# Loading and aggregation
# ---------------------------------------------------------------------------

def load_scenario(experiment, setting):
    """Return the list of per-replication summary frames (KPI-indexed)."""
    frames = []
    for rep in REPLICATIONS:
        path = EXCEL_DIR / str(experiment) / str(rep) / str(setting) / "summary.xlsx"
        frames.append(pd.read_excel(path, index_col=0).set_index("KPI"))
    return frames


def scenario_stats(experiment, setting):
    """Aggregate one scenario: per-KPI means over replications plus savings."""
    frames = load_scenario(experiment, setting)
    mean_vfa = pd.concat([f[VFA] for f in frames], axis=1).mean(axis=1)
    mean_m = pd.concat([f[M] for f in frames], axis=1).mean(axis=1)
    savings = [(f[M]["Cost per request"] - f[VFA]["Cost per request"])
               / f[M]["Cost per request"] * 100 for f in frames]
    return {"vfa": mean_vfa, "m": mean_m, "savings": savings,
            "mean_savings": sum(savings) / len(savings)}


# ---------------------------------------------------------------------------
# LaTeX rendering
# ---------------------------------------------------------------------------

def render_table(col_headers, rows, caption, label):
    colspec = "l" + "r" * len(col_headers)
    lines = [
        "\\begin{table}[htbp]",
        "  \\centering",
        f"  \\begin{{tabular}}{{{colspec}}}",
        "    \\toprule",
        "    KPI & " + " & ".join(col_headers) + " \\\\",
        "    \\midrule",
    ]
    for row_label, cells in rows:
        lines.append("    " + row_label + " & " + " & ".join(cells) + " \\\\")
    lines += [
        "    \\bottomrule",
        "  \\end{tabular}",
        f"  \\caption{{{caption}}}",
        f"  \\label{{{label}}}",
        "\\end{table}",
    ]
    return "\n".join(lines) + "\n"


def build_rows(row_specs, columns):
    """columns: list of (stats, policy_key) pairs, one per table column."""
    rows = []
    for spec in row_specs:
        if spec is None:  # computed savings row
            cells = ["0.00" if policy == "m" else f"{stats['mean_savings']:.2f}"
                     for stats, policy in columns]
            rows.append((SAVINGS_LABEL, cells))
        else:
            label, raw_kpi, scale, fmt = spec
            cells = [fmt.format(stats[policy][raw_kpi] * scale)
                     for stats, policy in columns]
            rows.append((label, cells))
    return rows


def write_and_digest(path, content, headers, rows):
    path.write_text(content, encoding="utf-8")
    print(f"\n== {path.relative_to(path.parents[3])} ==")
    width = max(len(r[0]) for r in rows)
    print(" " * width + "  " + "  ".join(headers))
    for label, cells in rows:
        print(f"{label:<{width}}  " + "  ".join(cells))


# ---------------------------------------------------------------------------
# Figure: exceedance curve of per-replication savings (base scenario)
# ---------------------------------------------------------------------------

def build_figure(savings):
    values = sorted(savings)
    n = len(values)
    xs = [0] + values + [FIGURE["xmax"]]
    ys = [100] + [100 * (n - i - 1) / n for i in range(n)] + [0]

    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.size"] = 14
    fig, ax = plt.subplots(figsize=(6.6, 4.8))
    ax.step(xs, ys, where="post", color="0.1", linewidth=2.5)
    ax.set_xlabel(FIGURE["xlabel"])
    ax.set_ylabel(FIGURE["ylabel"])
    ax.set_xlim(0, FIGURE["xmax"])
    ax.set_ylim(0, 105)
    ax.set_yticks(range(0, 101, 20))
    ax.set_xticks(range(0, FIGURE["xmax"] + 1, 2))
    ax.yaxis.grid(True, color="0.9")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()

    for ext in ("pdf", "png"):
        out = FIGURES_DIR / f"{FIGURE['basename']}.{ext}"
        fig.savefig(out, dpi=125)
        print(f"wrote {out.relative_to(out.parents[3])}")
    plt.close(fig)

    print("\n== savings per replication (base scenario) ==")
    for i, s in enumerate(savings):
        print(f"replication {i}: {s:.2f}%")
    print(f"min {min(savings):.2f}%  median "
          f"{(values[n // 2 - 1] + values[n // 2]) / 2:.2f}%  "
          f"max {max(savings):.2f}%")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    stats = {}  # (experiment, setting) -> aggregated scenario stats
    for table in SENS_TABLES:
        for scenario in table["scenarios"]:
            if scenario not in stats:
                stats[scenario] = scenario_stats(*scenario)

    # Base-experiment table: M and VFA side by side
    base = stats[BASE_SCENARIO]
    headers = ["M", "VFA"]
    rows = build_rows(BASE_ROWS, [(base, "m"), (base, "vfa")])
    content = render_table(headers, rows, BASE_TABLE["caption"], BASE_TABLE["label"])
    write_and_digest(TABLES_DIR / BASE_TABLE["filename"], content, headers, rows)

    # Sensitivity tables: VFA only, one column per scenario
    for table in SENS_TABLES:
        columns = [(stats[s], "vfa") for s in table["scenarios"]]
        rows = build_rows(SENS_ROWS, columns)
        content = render_table(table["headers"], rows, table["caption"], table["label"])
        write_and_digest(TABLES_DIR / table["filename"], content,
                         table["headers"], rows)

    print()
    build_figure(base["savings"])


if __name__ == "__main__":
    main()
