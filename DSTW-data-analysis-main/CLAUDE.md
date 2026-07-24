# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Post-processing data analysis and paper writing for a Delivery Service Time Windows (DSTW) research paper. Compares two scheduling policies — **semi-myopic** (called **Myopic (M)** in the paper text) vs. **VFA with hard time windows (vfa.HardTW)** — across KPIs and 11 experimental scenarios. Outputs are publication-ready boxplots, LaTeX tables/figures, and the manuscript's Section 6.

See **`CONTEXT.md`** for the naming conventions and domain glossary (policy names, experimento/réplica/setting, courier participation rule). See **`doc/mapeo_experimentos.md`** for the verified map of which parameter each experiment folder varies, and **`doc/diferencias_metodologicas.md`** for the methodological differences between the baseline paper and the current system (hard TWs, no postponement, mean-beta information, private disconnection times, BestTheta model selection, one-at-a-time experimental design).

## Two Analysis Pipelines

### 1. Section 6 assets (current, preferred)

```bash
cd code
python build_section6.py   # regenerates all LaTeX tables + figures from the Excel results
```

- `code/section6_config.py` — single source of truth: scenario→folder mapping, KPI rows, units (fractions→%, hours→min, s→ms), formats.
- `code/build_section6.py` — reads `resultados_experimentos_paper/excel/`, writes `doc/section6/tables/*.tex` and `doc/section6/figures/savings_cdf.{pdf,png}`, and prints a digest of every computed value.
- `doc/section6/section6.tex` — the rewritten Section 6 (English, booktabs, mirrors the structure of the baseline paper in `doc/baseline paper/mendieta2024revenue.pdf`, minus §6.4 which is unreproducible — training outputs were deleted by the cluster pipeline).
- `doc/section6/main_preview.tex` — standalone wrapper (`pdflatex main_preview.tex`; no LaTeX is installed locally, compile in Overleaf).
- Aggregation convention: per-replication mean over 500 test episodes → mean over the 10 replications; savings computed per replication vs. M, then averaged; χ = 1 so cost per request = fraction of rejected requests.

### 2. Legacy boxplots (paper exploration)

1. `python unzip_files.py` — unpacks nested ZIPs into `resultados_experimentos_paper/excel/`
2. `python eliminate_zip_files.py` — deletes leftover `.zip` files
3. Run `data_analysis.ipynb` top-to-bottom (thin orchestration over `data_analysis_utils.py`)

`data_analysis_utils.py` provides `load_summary_dataframes()`, `add_gap_column()` (`%gap decrease = (semi-myopic − vfa.HardTW)/semi-myopic × 100`), and the boxplot generators writing to `resultados_experimentos_paper/boxplots/`.

⚠️ **Known bug (legacy, not fixed):** `INSTANCE_NAMES` in `data_analysis_utils.py` has experiments 7 and 8 swapped relative to the actual parameter files: exp 7 is β₁ = −0.9 (more flexible customers), exp 8 is β₁ = −1.3 (more demanding). The Section 6 pipeline does not use `INSTANCE_NAMES` and labels columns numerically.

## Data Structure

```
resultados_experimentos_paper/excel/
  <experiment 0-8>/     # which structural parameter is varied (0 = baseline; see doc/mapeo_experimentos.md)
    <replication 0-9>/  # 10 independent replications (rates resampled within the experiment's ranges)
      <setting>/        # vehicle capacity Q: 0→Q=2, 1→Q=4 (baseline), 2→Q=6
        summary.xlsx       # per-KPI means over 500 test episodes, columns: vfa.HardTW | semi-myopic
        semi-myopic.xlsx   # one row per test episode (realizations 15500–15999)
        vfa.HardTW.xlsx
```

Only experiment 0 has settings 0/1/2; experiments 1–8 exist only under setting 1. Total: 11 scenarios × 10 replications = 110 `summary.xlsx`.

Hard-time-windows consequences (why several KPIs are trivial): on-time deliveries ≡ 100%, delays ≡ 0, travel cost ≡ 0 → total cost = rejection penalties only; there is no order postponement.

## Sibling Repos

- `../delivery-service-time-windows-main/` — simulation + training engine that produced these results (`run_all_experiment_pipeline_profe.py`). Note: it deletes `training/` and `results/` after each run, so no training-phase data (θ, episode errors, per-episode KPIs) survives.
- `../DSTW-input-files-main/` — realization/parameter generator; `parameters/<experiment>/<replication>.json` is the ground truth for what each experiment varies.

## Dependencies

Requires: `pandas`, `numpy`, `matplotlib`, `openpyxl`, `jupyter` (notebook only). The parent repo's `requirements.txt` (in `DP_Profe_Klapp-main/`) lists the full simulation-engine dependency set.
