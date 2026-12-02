import numpy as np
import pandas as pd
from scipy import stats

METRICS = ["completion_time", "errors", "satisfaction"]

SIGNIFICANCE_LEVEL = 0.05

# Function to calculate descriptive statistics for a selected metric, grouped by interface
def calculate_descriptive_statistics(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    if metric not in METRICS:
        raise ValueError(f"Metric '{metric}' is not valid. Choose from {METRICS}.")

    descriptive_stats = df.groupby("interface")[metric].agg(
        count="count",
        mean="mean",
        median="median",
        variance="var",
        std_dev="std",
        min_value="min",
        max_value="max"
    )

    return descriptive_stats.round(3)

def calculate_linear_regression(df: pd.DataFrame, x_metric: str = "errors", y_metric: str = "completion_time") -> dict:
    if x_metric not in METRICS or y_metric not in METRICS:
        raise ValueError(f"Metrics must be chosen from {METRICS}.")

    if x_metric == y_metric:
        raise ValueError("x_metric and y_metric must be different.")

    data = df[[x_metric, y_metric]].dropna()

    if len(data) < 3:
        raise ValueError("Not enough data points to perform linear regression.")

    if data[x_metric].nunique() < 2:
        raise ValueError(f"Not enough unique values in '{x_metric}' to perform linear regression.")

    result = stats.linregress(data[x_metric], data[y_metric])

    return {
        "slope": float(result.slope),
        "intercept": float(result.intercept),
        "r_value": float(result.rvalue),
        'r_squared': float(result.rvalue ** 2),
        "p_value": float(result.pvalue),
        "std_err": float(result.stderr)
    }

def calculate_paired_t_test(df: pd.DataFrame, metric: str = "completion_time") -> dict:
    if metric not in METRICS:
        raise ValueError(f"Metric '{metric}' is not valid. Choose from {METRICS}.")

    paired_data = df.pivot(
        index="participant_id",
        columns="interface",
        values=metric
    )

    if not {"A", "B"}.issubset(paired_data.columns):
        raise ValueError("Both interfaces 'A' and 'B' must be present in the data.")

    paired_data = paired_data[["A", "B"]].dropna()

    if len(paired_data) < 2:
        raise ValueError("Not enough paired data points to perform a paired t-test.")

    interface_a = paired_data["A"]
    interface_b = paired_data["B"]

    differences = interface_a - interface_b

    mean_diff = differences.mean()
    std_diff = differences.std(ddof=1)

    if std_diff == 0:
        raise ValueError("Standard deviation of differences is zero; cannot perform t-test.")

    result = stats.ttest_rel(interface_a, interface_b)

    confidence_interval = result.confidence_interval(
        confidence_level=0.95
    )

    cohens_d = mean_diff / std_diff

    return {
        "sample_size": len(paired_data),
        "mean_a": float(interface_a.mean()),
        "mean_b": float(interface_b.mean()),
        "mean_difference": float(mean_diff),
        "std_difference": float(std_diff),
        "t_statistic": float(result.statistic),
        "p_value": float(result.pvalue),
        "degrees_of_freedom": len(paired_data) - 1,
        "ci_lower": float(confidence_interval.low),
        "ci_upper": float(confidence_interval.high),
        "cohens_d": float(cohens_d),
        "significant": bool(result.pvalue < SIGNIFICANCE_LEVEL)
    }

if __name__ == "__main__":
    from generate_data import DATA_PATH

    df = pd.read_csv(DATA_PATH)

    for metric in METRICS:
        print(f"\nDescriptive statistics: {metric}")
        print(calculate_descriptive_statistics(df, metric).to_string())

    for interface in ["A", "B"]:
        interface_data = df[df["interface"] == interface]

        regression = calculate_linear_regression(interface_data)

        print(f"\nLinear regression: Interface {interface}")

        for key, value in regression.items():
            print(f"{key}: {value:.4f}")

    print("\nPaired-samples t-test: Completion Time")

    test_result = calculate_paired_t_test(df)

    for key, value in test_result.items():
        if isinstance(value, float):
            print(f"{key}: {value:.6g}")
        else:
            print(f"{key}: {value}")

    if test_result["significant"]:
        print("\nDecision: Reject the null hypothesis.")
    else:
        print("\nDecision: Fail to reject the null hypothesis.")