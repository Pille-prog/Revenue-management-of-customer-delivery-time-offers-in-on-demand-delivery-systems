# Boxplot Results — DSTW Algorithm Comparison

This folder contains all boxplots produced by the post-processing analysis for the Delivery Service Time Windows (DSTW) paper. The plots compare the performance of two scheduling algorithms across 18 KPIs and 11 experimental scenarios.

---

## Algorithms Being Compared

| Algorithm | Description |
|---|---|
| **semi-myopic** | Baseline scheduling policy; makes decisions based on immediate, local information |
| **vfa.HardTW** | Value Function Approximation with Hard Time Windows; uses learned future cost estimates to make decisions |

The central question of the analysis is: **by how much, and in which scenarios, does vfa.HardTW outperform or underperform semi-myopic?**

---

## Gap Metrics — Formulas

All plots are expressed in terms of one of two derived metrics, both computed per KPI per simulation run:

### % gap decrease
```
% gap decrease = (semi-myopic − vfa.HardTW) / semi-myopic × 100
```

### % gap increase
```
% gap increase = (vfa.HardTW − semi-myopic) / semi-myopic × 100 
```

---

## Experimental Scenarios

The experiments vary one system parameter at a time around a **Baseline** configuration. There are 11 named scenarios:

| Scenario Name | Parameter Changed |
|---|---|
| Baseline | Reference configuration |
| Less vehicle capacity | Q = 2 (baseline Q = 4)|
| Greater vehicle capacity | Q = 6 (baseline Q = 4)|
| Less customer arrival rate | request arrival rate between 8-11 (baseline: between 12-15) |
| Greater customer arrival rate | request arrival rate between 16-19 (baseline: between 12-15)|
| Less courier arrival rate | Drivers arrival rate: between 0.5 - 1 (baseline: between 1-2) |
| Greater courier arrival rate | Drivers arrival rate: between 2 - 3 (baseline: between 1-2)|
| Less courier stay time | Couriers stay for shorter periods: between 1-2 hours (baseline: between 2-4 hpurs) |
| Greater courier stay time | Couriers stay for longer periods: between 4-6 hours  (baseline: between 2-4 hpurs)|
| Greater customer beta_1 | between -0.8 and 1.0 (baseline: between -1 and -1.2) |
| Less customer beta_1 | between -1.2 and -1.4 (baseline: between -1 and -1.2)|

Each scenario was run with **10 independent simulation replications**. The boxplots aggregate results across these 10 runs to show variability.

---

## KPIs Analyzed (18 total)

| KPI | Description |
|---|---|
| Cost per request | Average delivery cost per accepted request |
| Min cost per request | Minimum cost observed per request in a run |
| Max cost per request | Maximum cost observed per request in a run |
| Cost per request standard deviation | Variability of cost across requests |
| Fraction of accepted requests | Share of customer requests that were accepted |
| Occupation | Fraction of courier capacity in use |
| Routing time per accepted request | Average routing computation time per served request |
| Average time window offered | Mean length of time windows offered to customers |
| Average time window accepted | Mean length of time windows actually chosen by customers |
| Fraction of non-offered time windows | Share of requests for which no time window was offered |
| Fraction of accepted requests of offered time windows | Among offered windows, share that customers accepted |
| Average amount of loaded requests | Average number of parcels in transit per courier at any time |
| Average served requests per driver | Average deliveries completed per courier |
| Served requests per driver standard deviation | Variability in deliveries across couriers |
| Response time | Time from customer request to system response |
| Fraction of non-offered time windows due to no drivers | Non-offers caused by courier unavailability |
| Fraction of non-offered time windows due to large cost | Non-offers caused by cost being too high |
| Fraction of non-offered time windows due to other reasons | Non-offers for other reasons |



---

## Folder Structure and Plot Types

### `combined_boxplots/`

```
combined_boxplots/
  % gap decrease/   ← one PNG per KPI
  % gap increase/   ← one PNG per KPI
```

**What each plot shows:** A single figure per KPI with **11 side-by-side boxplots**, one per experimental scenario.

- Each box summarizes the distribution of the gap metric across the **10 simulation replications** for that scenario.
- The box spans the interquartile range (Q1–Q3). The horizontal line inside is the median. Whiskers extend to 1.5× IQR; points beyond are outliers.
- The x-axis labels the 11 scenarios. The y-axis is the % gap decrease (or % gap increase).

**How to read it:** Scan across the 11 boxes to see which scenarios favor VFA and which favor semi-myopic, and whether the advantage is consistent (tight box) or variable (tall box).

---

### `comparison between experiments/boxplots/`

```
comparison between experiments/boxplots/
  <KPI_name>/
    boxplot_means_<KPI>.png          ← % gap decrease summary
    boxplot_means_increase_<KPI>.png ← % gap increase summary
```

**What each plot shows:** A single boxplot per KPI that summarizes the **between-scenario variation**.

The construction is:
1. For each of the 11 scenarios, compute the **mean** % gap (decrease or increase) across the 10 replications → one mean value per scenario.
2. These 11 mean values form a single boxplot.

- The box spans Q1–Q3 of the 11 scenario means. The median line shows the typical mean gap across scenarios.
- A tight box means VFA's advantage (or disadvantage) is **consistent** across scenarios.
- A spread-out box means the gap **depends heavily** on which scenario is used.
