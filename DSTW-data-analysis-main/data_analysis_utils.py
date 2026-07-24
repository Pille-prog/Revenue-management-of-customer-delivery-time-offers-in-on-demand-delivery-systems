import os
import pandas as pd

#% gap decrease: % gap reduction by vfa policy relative to semi-myopic policy" 
#% gap increase: % gap increase by vfa policy relative to semi-myopic policy.

NAME_0_N_1 = "Baseline"
NAME_0_N_0 = "Less vehicle capacity"
NAME_0_N_2 = "Greater vehicle capacity"
NAME_1_N_1 = "Less customer arrival rate"
NAME_2_N_1 = "Greater customer arrival rate"
NAME_3_N_1 = "Less courier arrival rate"
NAME_4_N_1 = "Greater courier arrival rate"
NAME_5_N_1 = "Less courier stay time"
NAME_6_N_1 = "Greater courier stay time"
NAME_7_N_1 = "Less customer beta_1"
NAME_8_N_1 = "Greater customer beta_1"

def load_summary_dataframes(
    base_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\excel",
):
    """
    Walks the nested folder structure under base_dir, reads every summary.xlsx,
    and returns a dict whose keys follow the pattern df_X_Y_Z (folder numbers).

    Example:
        dfs = load_summary_dataframes()
        df_0_0_0 = dfs["df_0_0_0"]
    """
    excluded_kpis = {
        "Rejection cost per request",
        "Travel time cost per request",
        "Fraction of on time deliveries",
        "Max delay",
        "Average assignment time window offered",
        "Max amount of loaded requests",
    }

    dataframes = {}

    for root, _dirs, files in os.walk(base_dir):
        if "summary.xlsx" in files:
            rel_path = os.path.relpath(root, base_dir)
            key = "df_" + rel_path.replace(os.sep, "_")
            df = pd.read_excel(os.path.join(root, "summary.xlsx"))
            dataframes[key] = df[~df["KPI"].isin(excluded_kpis)].reset_index(drop=True)

    return dataframes


def add_gap_column(dataframes):
    """
    Adds two columns to each DataFrame in the dict:
        %gap decrease = (semi-myopic - vfa.HardTW) / semi-myopic * 100, clipped at 0
        %gap increase = (vfa.HardTW - semi-myopic) / semi-myopic * 100, clipped at 0

    Modifies the DataFrames in-place and returns the same dict.
    """
    for df in dataframes.values():
        raw = (df["semi-myopic"] - df["vfa.HardTW"]) / df["semi-myopic"] * 100
        df["%gap decrease"] = raw
        df["%gap increase"] = (-raw).clip(lower=0)

    return dataframes


INSTANCE_NAMES = {
    ("0", "0"): NAME_0_N_0,
    ("0", "1"): NAME_0_N_1,
    ("0", "2"): NAME_0_N_2,
    ("1", "1"): NAME_1_N_1,
    ("2", "1"): NAME_2_N_1,
    ("3", "1"): NAME_3_N_1,
    ("4", "1"): NAME_4_N_1,
    ("5", "1"): NAME_5_N_1,
    ("6", "1"): NAME_6_N_1,
    ("7", "1"): NAME_7_N_1,
    ("8", "1"): NAME_8_N_1,
}


def plot_gap_decrease_boxplots(
    dataframes,
    output_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\boxplots",
):
    """
    For every KPI and every unique (first, third) folder combination, collects the
    '%gap decrease' value across all 10 second-folder variants and saves one boxplot
    per (KPI, combination).

    Output structure:
        output_dir/<first>/<kpi_safe>_boxplot/boxplot_<instance_name>_<kpi_safe>.png
    """
    import matplotlib.pyplot as plt
    from collections import defaultdict

    kpis = next(iter(dataframes.values()))["KPI"].tolist()

    for kpi in kpis:
        kpi_safe = kpi.replace(" ", "_")
        groups = defaultdict(list)

        for key, df in dataframes.items():
            _, first, _second, third = key.split("_")
            row = df[df["KPI"] == kpi]
            if not row.empty:
                groups[(first, third)].append(row["%gap decrease"].values[0])

        for (first, third), values in sorted(groups.items()):
            instance_name = INSTANCE_NAMES.get((first, third), f"{first}_{third}")
            folder = os.path.join(output_dir, "% gap decrease", first, f"{kpi_safe}_boxplot")
            os.makedirs(folder, exist_ok=True)

            fig, ax = plt.subplots()
            ax.boxplot(values, tick_labels=[instance_name])
            ax.set_title(f"% gap decrease — {kpi}\n{instance_name}")
            ax.set_ylabel("% gap decrease")
            ax.set_xlabel("Instance")

            safe_instance = instance_name.replace(" ", "_")
            fig.savefig(
                os.path.join(folder, f"boxplot_{safe_instance}_{kpi_safe}.png"),
                bbox_inches="tight",
            )
            plt.close(fig)

    print(f"Saved boxplots for {len(kpis)} KPIs to {output_dir}")


def plot_gap_increase_boxplots(
    dataframes,
    output_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\boxplots",
):
    """
    For every KPI and every unique (first, third) folder combination, collects the
    '%gap increase' value across all 10 second-folder variants and saves one boxplot
    per (KPI, combination).

    Output structure:
        output_dir/% gap increase/<first>/<kpi_safe>_boxplot/boxplot_<instance_name>_<kpi_safe>.png
    """
    import matplotlib.pyplot as plt
    from collections import defaultdict

    kpis = next(iter(dataframes.values()))["KPI"].tolist()

    for kpi in kpis:
        kpi_safe = kpi.replace(" ", "_")
        groups = defaultdict(list)

        for key, df in dataframes.items():
            _, first, _second, third = key.split("_")
            row = df[df["KPI"] == kpi]
            if not row.empty:
                groups[(first, third)].append(row["%gap increase"].values[0])

        for (first, third), values in sorted(groups.items()):
            instance_name = INSTANCE_NAMES.get((first, third), f"{first}_{third}")
            folder = os.path.join(output_dir, "% gap increase", first, f"{kpi_safe}_boxplot")
            os.makedirs(folder, exist_ok=True)

            fig, ax = plt.subplots()
            ax.boxplot(values, tick_labels=[instance_name])
            ax.set_title(f"% gap increase — {kpi}\n{instance_name}")
            ax.set_ylabel("% gap increase")
            ax.set_xlabel("Instance")

            safe_instance = instance_name.replace(" ", "_")
            fig.savefig(
                os.path.join(folder, f"boxplot_{safe_instance}_{kpi_safe}.png"),
                bbox_inches="tight",
            )
            plt.close(fig)

    print(f"Saved boxplots for {len(kpis)} KPIs to {output_dir}")


def plot_mean_gap_decrease_boxplot_all_experiments(
    dataframes,
    output_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\boxplots",
):
    """
    For each KPI and each of the 11 (first, third) combinations, computes the mean
    '%gap decrease' across the 10 second-folder experiments, then creates a single
    boxplot of those 11 means per KPI.

    Output structure:
        output_dir/comparison between experiments/boxplots/<kpi_safe>/boxplot_means_<kpi_safe>.png
    """
    import matplotlib.pyplot as plt
    from collections import defaultdict

    kpis = next(iter(dataframes.values()))["KPI"].tolist()

    for kpi in kpis:
        kpi_safe = kpi.replace(" ", "_")
        groups = defaultdict(list)

        for key, df in dataframes.items():
            _, first, _second, third = key.split("_")
            row = df[df["KPI"] == kpi]
            if not row.empty:
                groups[(first, third)].append(row["%gap decrease"].values[0])

        means = []
        for (first, third) in sorted(groups.keys()):
            means.append(sum(groups[(first, third)]) / len(groups[(first, third)]))

        folder = os.path.join(output_dir, "comparison between experiments", "boxplots", kpi_safe)
        os.makedirs(folder, exist_ok=True)

        fig, ax = plt.subplots(figsize=(6, 5))
        ax.boxplot(means, tick_labels=["Combinations"])
        ax.set_title(f"Mean % gap decrease — {kpi}\n(between experiments)")
        ax.set_ylabel("Mean % gap decrease")

        fig.savefig(
            os.path.join(folder, f"boxplot_means_{kpi_safe}.png"),
            bbox_inches="tight",
        )
        plt.close(fig)

    print(f"Saved mean % gap decrease boxplots for {len(kpis)} KPIs to {output_dir}")


def plot_mean_gap_increase_boxplot_all_experiments(
    dataframes,
    output_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\boxplots",
):
    """
    For each KPI and each of the 11 (first, third) combinations, computes the mean
    '%gap increase' across the 10 second-folder experiments, then creates a single
    boxplot of those 11 means per KPI.

    Output structure:
        output_dir/comparison between experiments/boxplots/<kpi_safe>/boxplot_means_increase_<kpi_safe>.png
    """
    import matplotlib.pyplot as plt
    from collections import defaultdict

    kpis = next(iter(dataframes.values()))["KPI"].tolist()

    for kpi in kpis:
        kpi_safe = kpi.replace(" ", "_")
        groups = defaultdict(list)

        for key, df in dataframes.items():
            _, first, _second, third = key.split("_")
            row = df[df["KPI"] == kpi]
            if not row.empty:
                groups[(first, third)].append(row["%gap increase"].values[0])

        means = []
        for (first, third) in sorted(groups.keys()):
            means.append(sum(groups[(first, third)]) / len(groups[(first, third)]))

        folder = os.path.join(output_dir, "comparison between experiments", "boxplots", kpi_safe)
        os.makedirs(folder, exist_ok=True)

        fig, ax = plt.subplots(figsize=(6, 5))
        ax.boxplot(means, tick_labels=["Combinations"])
        ax.set_title(f"Mean % gap increase — {kpi}\n(between experiments)")
        ax.set_ylabel("Mean % gap increase")

        fig.savefig(
            os.path.join(folder, f"boxplot_means_increase_{kpi_safe}.png"),
            bbox_inches="tight",
        )
        plt.close(fig)

    print(f"Saved mean % gap increase boxplots for {len(kpis)} KPIs to {output_dir}")


def plot_gap_decrease_boxplots_combined(
    dataframes,
    output_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\boxplots",
):
    """
    For every KPI, saves ONE figure with all (first, third) instance combinations
    shown as side-by-side boxplots, each box built from the 10 second-folder values.

    Output structure:
        output_dir/% gap decrease combined/<kpi_safe>.png
    """
    import matplotlib.pyplot as plt
    from collections import defaultdict

    kpis = next(iter(dataframes.values()))["KPI"].tolist()

    for kpi in kpis:
        kpi_safe = kpi.replace(" ", "_")
        groups = defaultdict(list)

        for key, df in dataframes.items():
            _, first, _second, third = key.split("_")
            row = df[df["KPI"] == kpi]
            if not row.empty:
                groups[(first, third)].append(row["%gap decrease"].values[0])

        sorted_keys = sorted(groups.keys())
        data = [groups[k] for k in sorted_keys]
        labels = [INSTANCE_NAMES.get(k, f"{k[0]}_{k[1]}") for k in sorted_keys]

        folder = os.path.join(output_dir, "combined_boxplots", "% gap decrease")
        os.makedirs(folder, exist_ok=True)

        fig, ax = plt.subplots(figsize=(16, 6))
        ax.boxplot(data, tick_labels=labels)
        ax.set_title(f"% gap decrease — {kpi}")
        ax.set_ylabel("% gap decrease")
        ax.set_xlabel("Instance")
        plt.xticks(rotation=45, ha="right")

        fig.savefig(os.path.join(folder, f"{kpi_safe}.png"), bbox_inches="tight")
        plt.close(fig)

    print(f"Saved combined % gap decrease boxplots for {len(kpis)} KPIs to {output_dir}")


def plot_gap_increase_boxplots_combined(
    dataframes,
    output_dir=r"C:\Users\ferna\OneDrive\Documentos\Klapp\DP_UltimaVersion\DP_Profe_Klapp-main\DSTW-data-analysis-main\resultados_experimentos_paper\boxplots",
):
    """
    For every KPI, saves ONE figure with all (first, third) instance combinations
    shown as side-by-side boxplots, each box built from the 10 second-folder values.

    Output structure:
        output_dir/% gap increase combined/<kpi_safe>.png
    """
    import matplotlib.pyplot as plt
    from collections import defaultdict

    kpis = next(iter(dataframes.values()))["KPI"].tolist()

    for kpi in kpis:
        kpi_safe = kpi.replace(" ", "_")
        groups = defaultdict(list)

        for key, df in dataframes.items():
            _, first, _second, third = key.split("_")
            row = df[df["KPI"] == kpi]
            if not row.empty:
                groups[(first, third)].append(row["%gap increase"].values[0])

        sorted_keys = sorted(groups.keys())
        data = [groups[k] for k in sorted_keys]
        labels = [INSTANCE_NAMES.get(k, f"{k[0]}_{k[1]}") for k in sorted_keys]

        folder = os.path.join(output_dir, "combined_boxplots", "% gap increase")
        os.makedirs(folder, exist_ok=True)

        fig, ax = plt.subplots(figsize=(16, 6))
        ax.boxplot(data, tick_labels=labels)
        ax.set_title(f"% gap increase — {kpi}")
        ax.set_ylabel("% gap increase")
        ax.set_xlabel("Instance")
        plt.xticks(rotation=45, ha="right")

        fig.savefig(os.path.join(folder, f"{kpi_safe}.png"), bbox_inches="tight")
        plt.close(fig)

    print(f"Saved combined % gap increase boxplots for {len(kpis)} KPIs to {output_dir}")
