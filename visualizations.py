import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from matplotlib.figure import Figure
from analytics import(
    calculate_descriptive_statistics,
    calculate_linear_regression,
    calculate_paired_t_test,
)

INTERFACE_COLORS = {
    "A": "#4477AA", #Blue
    "B": "#228833" #Green
}

METRIC_LABELS = {
    "completion_time": "Task Completion Time (seconds)",
    "errors": "Interaction Errors",
    "satisfaction": "User Satisfaction (1-5)"
}

INTERFACE_LABELS = {
    "A": "Interface A - Conventional",
    "B": "Interface B - Simplified"
}

def create_mean_comparison_chart(df: pd.DataFrame, metric: str) -> Figure:
    summary = calculate_descriptive_statistics(df, metric)

    interfaces = summary.index.tolist()

    fig, ax = plt.subplots(figsize=(8, 6))

    bars = ax.bar(
        interfaces,
        summary["mean"],
        yerr=summary["std_dev"],
        capsize=6,
        color=[INTERFACE_COLORS[i] for i in interfaces],
        alpha=0.85,
        edgecolor='black'
    )

    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=4,
    )

    ax.set_title(f"Mean Comparison: {METRIC_LABELS[metric]}")
    ax.set_xlabel("Experimental Interface")
    ax.set_ylabel(METRIC_LABELS[metric])

    ax.set_ylim(bottom=0)
    ax.set_xticks(range(len(interfaces)), [INTERFACE_LABELS[i] for i in interfaces])
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    ax.set_axisbelow(True)

    fig.text(
        0.5, 0.01,
        "Error bars represent ±1 sample standard deviation.",
        ha='center',
        fontsize=9,
        style='italic'
    )

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    return fig

def create_box_plot(df: pd.DataFrame, metric: str) -> Figure:
    interfaces = sorted(df["interface"].unique())

    grouped_data = [
        df.loc[df["interface"] == interface, metric].dropna()
        for interface in interfaces
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    box_plot = ax.boxplot(
        grouped_data,
        tick_labels=[
            INTERFACE_LABELS[i] for i in interfaces
        ],
        patch_artist=True,
        widths=0.5,
        medianprops={
            "color": "black",
            "linewidth": 2
        }
    )

    for box, interface in zip(
        box_plot["boxes"],
        interfaces
    ):
        box.set_facecolor(INTERFACE_COLORS[interface])
        box.set_alpha(0.75)

    ax.set_title(
        f"Distribution Comparison: {METRIC_LABELS[metric]}"
    )
    ax.set_xlabel("Experimental Interface")
    ax.set_ylabel(METRIC_LABELS[metric])

    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.text(
        0.5,
        0.01,
        "Boxes represent the middle 50% of observations.",
        ha="center",
        fontsize=9
    )

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    return fig

def create_histogram(df: pd.DataFrame, metric: str) -> Figure:
    interfaces = sorted(df["interface"].unique())
    values = df[metric].dropna()

    if metric in ["errors", "satisfaction"]:
        bins = np.arange(
            values.min() - 0.5,
            values.max() + 1.5,
            1
        )
    else:
        bins = np.histogram_bin_edges(
            values,
            bins=10
        )

    fig, ax = plt.subplots(figsize=(8, 5))

    for interface in interfaces:
        data = df.loc[
            df["interface"] == interface,
            metric
        ].dropna()

        ax.hist(
            data,
            bins=bins,
            alpha=0.55,
            color=INTERFACE_COLORS[interface],
            edgecolor="black",
            label=INTERFACE_LABELS[interface],
            hatch= "//" if interface == "A" else None
        )

    ax.set_title(
        f"Frequency Distribution: {METRIC_LABELS[metric]}"
    )
    ax.set_xlabel(METRIC_LABELS[metric])
    ax.set_ylabel("Frequency")

    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()

    return fig

def create_regression_plot(df: pd.DataFrame, x_metric: str = "errors", y_metric: str = "completion_time") -> Figure:
    interfaces = sorted(df["interface"].unique())

    fig, ax = plt.subplots(figsize=(8, 5))

    for interface in interfaces:
        data = df.loc[
            df["interface"] == interface,
            [x_metric, y_metric]
        ].dropna()

        regression = calculate_linear_regression(
            data,
            x_metric,
            y_metric
        )

        color = INTERFACE_COLORS[interface]

        ax.scatter(
            data[x_metric],
            data[y_metric],
            color=color,
            alpha=0.65,
            marker="o" if interface == "A" else "^",
            edgecolors="black",
            label=INTERFACE_LABELS[interface]
        )

        x_values = np.linspace(
            data[x_metric].min(),
            data[x_metric].max(),
            100
        )

        y_values = (
            regression["intercept"]
            + regression["slope"] * x_values
        )

        ax.plot(
            x_values,
            y_values,
            color=color,
            linestyle="--",
            linewidth=2,
            label=(
                f"{interface} Regression "
                f"(R² = {regression['r_squared']:.3f})"
            )
        )

    ax.set_title("Linear Regression Analysis")
    ax.set_xlabel(METRIC_LABELS[x_metric])
    ax.set_ylabel(METRIC_LABELS[y_metric])

    ax.legend(fontsize=8)
    ax.grid(linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()

    return fig

def create_confidence_interval_plot(df: pd.DataFrame, metric: str = "completion_time") -> Figure:

    result = calculate_paired_t_test(df, metric)

    mean_difference = result["mean_difference"]

    lower_error = mean_difference - result["ci_lower"]
    upper_error = result["ci_upper"] - mean_difference

    fig, ax = plt.subplots(figsize=(8, 4))

    ax.errorbar(
        mean_difference,
        0,
        xerr=[[lower_error], [upper_error]],
        fmt="o",
        color="#4477AA",
        ecolor="#4477AA",
        markersize=9,
        capsize=8,
        linewidth=2
    )

    ax.axvline(
        x=0,
        color="black",
        linestyle="--",
        label="No difference"
    )

    ax.set_yticks([])

    ax.set_title("Mean Paired Difference with 95% Confidence Interval")
    ax.set_xlabel(
        f"Mean Difference (A - B): {METRIC_LABELS[metric]}"
    )

    ax.set_ylim(-0.5, 0.5)

    ax.annotate(
        f"{mean_difference:.2f}",
        xy=(mean_difference, 0),
        xytext=(0, 15),
        textcoords="offset points",
        ha="center"
    )

    ax.legend()
    ax.grid(axis="x", linestyle="--", alpha=0.3)

    fig.text(
        0.5,
        0.01,
        (
            f"95% CI: [{result['ci_lower']:.2f}, "
            f"{result['ci_upper']:.2f}]"
            f" | p-value: {result['p_value']:.3e}"
        ),
        ha="center",
        fontsize=9
    )

    fig.tight_layout(rect=[0, 0.07, 1, 1])

    return fig

if __name__ == "__main__":
    from generate_data import DATA_PATH

    df = pd.read_csv(DATA_PATH)

    create_mean_comparison_chart(df, "completion_time")
    create_box_plot(df, "completion_time")
    create_histogram(df, "completion_time")
    create_regression_plot(df)
    create_confidence_interval_plot(df)
    plt.show()