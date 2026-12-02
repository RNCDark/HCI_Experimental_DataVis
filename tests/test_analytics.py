import numpy as np
import pandas as pd
import pytest

from generate_data import DATA_PATH

from analytics import (
    calculate_descriptive_statistics,
    calculate_linear_regression,
    calculate_paired_t_test
)


@pytest.fixture
def experimental_data():
    return pd.read_csv(DATA_PATH)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "participant_id": [
            "P001", "P001",
            "P002", "P002",
            "P003", "P003"
        ],
        "interface": [
            "A", "B",
            "A", "B",
            "A", "B"
        ],
        "completion_time": [
            10, 8,
            20, 15,
            30, 22
        ],
        "errors": [
            1, 0,
            2, 1,
            3, 2
        ],
        "satisfaction": [
            2, 3,
            3, 4,
            4, 5
        ]
    })

# Dataset Integrity Tests
def test_dataset_structure(experimental_data):
    expected_columns = {
        "participant_id",
        "interface",
        "completion_time",
        "errors",
        "satisfaction"
    }

    assert set(experimental_data.columns) == expected_columns


def test_dataset_sample_size(experimental_data):
    assert len(experimental_data) == 60
    assert experimental_data["participant_id"].nunique() == 30


def test_paired_experimental_design(experimental_data):
    pairs = experimental_data.groupby(
        "participant_id"
    )["interface"].apply(sorted)

    assert all(pair == ["A", "B"] for pair in pairs)


def test_valid_measurement_ranges(experimental_data):
    assert (experimental_data["completion_time"] > 0).all()
    assert (experimental_data["errors"] >= 0).all()
    assert experimental_data["satisfaction"].between(1, 5).all()


def test_no_missing_values(experimental_data):
    assert not experimental_data.isna().any().any()

# Descriptive Statistics Tests
def test_descriptive_statistics(sample_data):
    result = calculate_descriptive_statistics(
        sample_data,
        "completion_time"
    )

    interface_a = result.loc["A"]

    assert interface_a["count"] == 3
    assert interface_a["mean"] == pytest.approx(20)
    assert interface_a["median"] == pytest.approx(20)
    assert interface_a["variance"] == pytest.approx(100)
    assert interface_a["std_dev"] == pytest.approx(10)
    assert interface_a["min_value"] == 10
    assert interface_a["max_value"] == 30


def test_invalid_descriptive_metric(sample_data):
    with pytest.raises(ValueError):
        calculate_descriptive_statistics(
            sample_data,
            "invalid_metric"
        )

# Linear Regression Tests
def test_linear_regression(sample_data):
    interface_a = sample_data[
        sample_data["interface"] == "A"
    ]

    result = calculate_linear_regression(interface_a)

    assert result["slope"] == pytest.approx(10)
    assert result["intercept"] == pytest.approx(0)
    assert result["r_value"] == pytest.approx(1)
    assert result["r_squared"] == pytest.approx(1)


def test_regression_identical_metrics(sample_data):
    with pytest.raises(ValueError):
        calculate_linear_regression(
            sample_data,
            "errors",
            "errors"
        )


def test_regression_constant_variable(sample_data):
    data = sample_data.copy()
    data["errors"] = 1

    with pytest.raises(ValueError):
        calculate_linear_regression(data)

# Paired sample t-test Tests
def test_paired_t_test(sample_data):
    result = calculate_paired_t_test(sample_data)

    assert result["sample_size"] == 3
    assert result["degrees_of_freedom"] == 2
    assert result["mean_difference"] == pytest.approx(5)
    assert result["std_difference"] == pytest.approx(3)

    assert result["t_statistic"] == pytest.approx(
        5 / (3 / np.sqrt(3))
    )

    assert result["cohens_d"] == pytest.approx(5 / 3)
    assert result["significant"] is False


def test_paired_t_test_missing_interface(sample_data):
    interface_a = sample_data[
        sample_data["interface"] == "A"
    ]

    with pytest.raises(ValueError):
        calculate_paired_t_test(interface_a)


def test_paired_t_test_shuffled_data(sample_data):
    original = calculate_paired_t_test(sample_data)

    shuffled = sample_data.sample(
        frac=1,
        random_state=42
    )

    result = calculate_paired_t_test(shuffled)

    assert result["t_statistic"] == pytest.approx(
        original["t_statistic"]
    )


def test_experimental_hypothesis_result(experimental_data):
    result = calculate_paired_t_test(experimental_data)

    assert result["significant"] is True
    assert result["p_value"] < 0.05
    assert result["ci_lower"] > 0
    assert result["mean_difference"] == pytest.approx(
        8.27067,
        abs=0.001
    )