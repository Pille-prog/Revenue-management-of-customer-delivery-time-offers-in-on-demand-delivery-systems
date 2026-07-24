"""Single source of truth for the Section 6 assets.

Maps paper scenarios to result folders, selects and renames KPIs, and fixes
units and number formats. `build_section6.py` consumes everything defined here.

Data layout (see doc/mapeo_experimentos.md for the verified mapping):
    resultados_experimentos_paper/excel/<experiment>/<replication>/<setting>/summary.xlsx
where <experiment> in 0-8 varies one structural parameter, <replication> in 0-9,
and <setting> is the vehicle capacity (0 -> Q=2, 1 -> Q=4 baseline, 2 -> Q=6).
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths (repo-root relative; the script lives in code/)
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[1]
EXCEL_DIR = REPO_ROOT / "resultados_experimentos_paper" / "excel"
TABLES_DIR = REPO_ROOT / "doc" / "section6" / "tables"
FIGURES_DIR = REPO_ROOT / "doc" / "section6" / "figures"

# Column names inside summary.xlsx
VFA = "vfa.HardTW"
M = "semi-myopic"

REPLICATIONS = range(10)

# Baseline scenario: experiment 0, setting 1 (Q = 4)
BASE_SCENARIO = (0, 1)

# ---------------------------------------------------------------------------
# KPI rows: (paper label, raw KPI name in summary.xlsx, unit scale, format)
# Units: fractions -> % (x100), hours -> min (x60), seconds -> ms (x1000).
# ---------------------------------------------------------------------------

COST = ("Cost per request", "Cost per request", 1, "{:.3f}")
SAVINGS_LABEL = "Savings (\\%)"  # computed per replication vs. M, then averaged
ACCEPTED = ("Accepted DTWs (\\%)", "Fraction of accepted requests", 100, "{:.2f}")
NON_OFFERED = ("Non-offered DTWs (\\%)", "Fraction of non-offered time windows", 100, "{:.2f}")
NO_COURIERS = ("\\quad due to no couriers (\\%)",
               "Fraction of non-offered time windows due to no drivers", 100, "{:.2f}")
DUE_COST = ("\\quad due to cost (\\%)",
            "Fraction of non-offered time windows due to large cost", 100, "{:.2f}")
OTHER = ("\\quad due to other reasons (\\%)",
         "Fraction of non-offered time windows due to other reasons", 100, "{:.2f}")
ACCEPTED_OF_OFFERED = ("Accepted DTWs among offered (\\%)",
                       "Fraction of accepted requests of offered time windows", 100, "{:.2f}")
OCCUPANCY = ("Occupancy (\\%)", "Occupation", 100, "{:.2f}")
COURIER_TIME = ("Effective courier time per order (min)",
                "Routing time per accepted request", 60, "{:.2f}")
DEADLINE_OFFERED = ("Average delivery deadline offered (min)",
                    "Average time window offered", 60, "{:.2f}")
DEADLINE_ACCEPTED = ("Average delivery deadline accepted (min)",
                     "Average time window accepted", 60, "{:.2f}")
LOADED = ("Average loaded orders (\\#)", "Average amount of loaded requests", 1, "{:.2f}")
RESPONSE = ("Average response time (ms)", "Response time", 1000, "{:.1f}")

# Rows of the base-experiment table (both policies side by side).
# None marks the position of the computed Savings row.
BASE_ROWS = [COST, None, ACCEPTED, NON_OFFERED, NO_COURIERS, DUE_COST, OTHER,
             ACCEPTED_OF_OFFERED, OCCUPANCY, COURIER_TIME, DEADLINE_OFFERED,
             DEADLINE_ACCEPTED, LOADED, RESPONSE]

BASE_TABLE = {
    "filename": "base_experiment.tex",
    "caption": ("Average KPIs of the M and VFA policies over the 10 "
                "replications of the base scenario"),
    "label": "tab:kpis-base",
}

# Rows of the sensitivity tables (VFA policy only).
SENS_ROWS = [COST, None, ACCEPTED, NON_OFFERED, NO_COURIERS, OCCUPANCY,
             COURIER_TIME, DEADLINE_OFFERED]

# Each sensitivity table: three scenarios (low / baseline / high), one column
# each, always with the baseline (0, 1) in the middle.
SENS_TABLES = [
    {
        "filename": "sens_lambda.tex",
        "scenarios": [(1, 1), (0, 1), (2, 1)],
        "headers": ["$\\lambda \\in [8,11]$", "$\\lambda \\in [12,15]$",
                    "$\\lambda \\in [16,19]$"],
        "caption": ("VFA policy KPIs as a function of the request arrival rate "
                    "$\\lambda$ (requests/h), averaged over the 10 replications "
                    "of each scenario"),
        "label": "tab:sens-lambda",
    },
    {
        "filename": "sens_mu.tex",
        "scenarios": [(3, 1), (0, 1), (4, 1)],
        "headers": ["$\\mu \\in [0.5,1]$", "$\\mu \\in [1,2]$",
                    "$\\mu \\in [2,3]$"],
        "caption": ("VFA policy KPIs as a function of the courier connection "
                    "rate $\\mu$ (couriers/h), averaged over the 10 "
                    "replications of each scenario"),
        "label": "tab:sens-mu",
    },
    {
        "filename": "sens_los.tex",
        "scenarios": [(5, 1), (0, 1), (6, 1)],
        "headers": ["$D \\in [1,2]$", "$D \\in [2,4]$", "$D \\in [4,6]$"],
        "caption": ("VFA policy KPIs as a function of the couriers' length of "
                    "stay $D$ (h), averaged over the 10 replications of each "
                    "scenario"),
        "label": "tab:sens-los",
    },
    {
        "filename": "sens_beta.tex",
        "scenarios": [(7, 1), (0, 1), (8, 1)],
        "headers": ["$\\beta_1 = -0.9$", "$\\beta_1 = -1.1$",
                    "$\\beta_1 = -1.3$"],
        "caption": ("VFA policy KPIs as a function of the customers' deadline "
                    "sensitivity $\\beta_1$, averaged over the 10 replications "
                    "of each scenario"),
        "label": "tab:sens-beta",
    },
    {
        "filename": "sens_capacity.tex",
        "scenarios": [(0, 0), (0, 1), (0, 2)],
        "headers": ["$Q = 2$", "$Q = 4$", "$Q = 6$"],
        "caption": ("VFA policy KPIs as a function of the couriers' carrying "
                    "capacity $Q$, averaged over the 10 replications of each "
                    "scenario"),
        "label": "tab:sens-capacity",
    },
]

# ---------------------------------------------------------------------------
# Savings CDF figure (base scenario, one savings value per replication)
# ---------------------------------------------------------------------------

FIGURE = {
    "basename": "savings_cdf",  # writes .pdf and .png
    "xlabel": "savings (%)",
    "ylabel": "% of replications that exceed savings (%)",
    "xmax": 16,
}
