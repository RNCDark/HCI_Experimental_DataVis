import pytest
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from survey_visual import (
    CONSENT_COLUMN,
    FEATURE_PREFIX,
    load_survey_data,
    filter_valid_responses,
    analyze_categorical,
    analyze_rating,
    analyze_multiple_selection,
    analyze_importance_matrix,
    create_categorical_chart,
    create_multi_selection,
    create_rating_distribution,
    create_importance_chart
)


@pytest.fixture
def survey_df():
    """Create synthetic survey responses for testing."""

    return pd.DataFrame({
        CONSENT_COLUMN: [
            "Yes", "Yes", "Yes", "Yes", "No"
        ],

        "Device": [
            "Smartphone",
            "Laptop",
            "Smartphone",
            "Tablet",
            "Desktop"
        ],

        "Features": [
            "Mood Tracking, AI Feedback",
            "Mood Tracking, Privacy Controls",
            "AI Feedback",
            "Mood Tracking",
            "Voice Input"
        ],

        "Rating": [5, 4, 3, 4, 1],

        f"{FEATURE_PREFIX} [Mood Tracking]": [
            "Extremely important",
            "Very important",
            "Moderately important",
            "Not applicable / Unsure",
            "Not at all important"
        ],

        f"{FEATURE_PREFIX} [Privacy Controls]": [
            "Extremely important",
            "Extremely important",
            "Very important",
            "Very important",
            "Slightly important"
        ]
    })


@pytest.fixture
def valid_df(survey_df):
    """Return only consenting participants."""

    return filter_valid_responses(survey_df)

# SV-01
def test_load_survey_data(tmp_path, survey_df):
    file_path = tmp_path / "survey.csv"
    survey_df.to_csv(file_path, index=False)

    result = load_survey_data(file_path)

    assert len(result) == 5
    assert CONSENT_COLUMN in result.columns


# SV-02
def test_missing_survey_file(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_survey_data(file_path)


# SV-03
def test_column_name_normalization(tmp_path):
    file_path = tmp_path / "survey.csv"

    df = pd.DataFrame({
        " Device ": ["Smartphone"]
    })

    df.to_csv(file_path, index=False)

    result = load_survey_data(file_path)

    assert "Device" in result.columns
    assert " Device " not in result.columns


# SV-04
def test_filter_valid_responses(survey_df):
    result = filter_valid_responses(survey_df)

    assert len(result) == 4
    assert result[CONSENT_COLUMN].eq("Yes").all()
    assert list(result.index) == [0, 1, 2, 3]


# SV-05
def test_missing_consent_column():
    df = pd.DataFrame({
        "Device": ["Smartphone"]
    })

    with pytest.raises(ValueError):
        filter_valid_responses(df)


# SV-06
def test_no_consenting_participants():
    df = pd.DataFrame({
        CONSENT_COLUMN: ["No", None, "No"]
    })

    result = filter_valid_responses(df)

    assert result.empty

# Catergorical analysis

# SV-07
def test_categorical_frequencies(valid_df):
    result = analyze_categorical(valid_df, "Device")

    assert result.loc["Smartphone", "Count"] == 2
    assert result.loc["Laptop", "Count"] == 1
    assert result.loc["Tablet", "Count"] == 1
    assert "Desktop" not in result.index


# SV-08
def test_categorical_percentages(valid_df):
    result = analyze_categorical(valid_df, "Device")

    assert result.loc["Smartphone", "Percentage"] == 50.0
    assert result.loc["Laptop", "Percentage"] == 25.0
    assert result["Percentage"].sum() == pytest.approx(100.0)

# Multiple-selection analysis 

# SV-09
def test_multiple_selection_frequencies(valid_df):
    result = analyze_multiple_selection(
        valid_df,
        "Features"
    )

    assert result.loc["Mood Tracking", "Count"] == 3
    assert result.loc["AI Feedback", "Count"] == 2
    assert result.loc["Privacy Controls", "Count"] == 1

    assert result.loc["Mood Tracking", "Percentage"] == 75.0
    assert result.loc["AI Feedback", "Percentage"] == 50.0

    assert result["Percentage"].sum() > 100
    assert "Voice Input" not in result.index


# SV-10
def test_duplicate_selection_prevention():
    df = pd.DataFrame({
        "Features": [
            "Mood Tracking, Mood Tracking",
            "Mood Tracking"
        ]
    })

    result = analyze_multiple_selection(df, "Features")

    assert result.loc["Mood Tracking", "Count"] == 2
    assert result.loc["Mood Tracking", "Percentage"] == 100.0

# Numerical rating analysis

# SV-11
def test_rating_statistics(valid_df):
    result = analyze_rating(valid_df, "Rating")

    assert result["Responses"] == 4
    assert result["Mean"] == 4.0
    assert result["Median"] == 4.0
    assert result["Standard Deviation"] == pytest.approx(0.82)
    assert result["Minimum"] == 3
    assert result["Maximum"] == 5


# SV-12
def test_non_numerical_rating_handling():
    df = pd.DataFrame({
        "Rating": [5, 3, "Invalid", None]
    })

    result = analyze_rating(df, "Rating")

    assert result["Responses"] == 2
    assert result["Mean"] == 4.0

# Importance matrix analysis

# SV-13
def test_importance_matrix_statistics(valid_df):
    result = analyze_importance_matrix(
        valid_df,
        FEATURE_PREFIX
    )

    assert len(result) == 2

    assert result.loc["Mood Tracking", "Mean"] == 4.0
    assert result.loc["Privacy Controls", "Mean"] == 4.5

    assert result.loc[
        "Privacy Controls", "High Importance (%)"
    ] == 100.0

    assert result.index[0] == "Privacy Controls"


# SV-14
def test_unsure_response_exclusion(valid_df):
    result = analyze_importance_matrix(
        valid_df,
        FEATURE_PREFIX
    )

    mood_tracking = result.loc["Mood Tracking"]

    assert mood_tracking["Total Responses"] == 4
    assert mood_tracking["Valid Ratings"] == 3
    assert mood_tracking["N/A or Unsure"] == 1
    assert mood_tracking["Mean"] == 4.0

    assert mood_tracking["High Importance (%)"] == pytest.approx(
        66.67
    )


# SV-15
def test_invalid_importance_rating():
    df = pd.DataFrame({
        f"{FEATURE_PREFIX} [Mood Tracking]": [
            "Extremely important",
            "Invalid response"
        ]
    })

    with pytest.raises(ValueError):
        analyze_importance_matrix(df, FEATURE_PREFIX)


# SV-16
def test_missing_importance_matrix():
    df = pd.DataFrame({
        "Device": ["Smartphone"]
    })

    with pytest.raises(ValueError):
        analyze_importance_matrix(df, FEATURE_PREFIX)

# Visualization

# SV-17
def test_categorical_chart(valid_df):
    fig = create_categorical_chart(
        valid_df,
        "Device",
        "Device Distribution"
    )

    try:
        assert isinstance(fig, Figure)
        assert len(fig.axes) == 1

        ax = fig.axes[0]

        assert ax.get_title() == "Device Distribution"
        assert len(ax.patches) == 3

        widths = sorted(
            bar.get_width() for bar in ax.patches
        )

        assert widths == [1, 1, 2]

    finally:
        plt.close(fig)


# SV-18
def test_multiple_selection_chart(valid_df):
    fig = create_multi_selection(
        valid_df,
        "Features",
        "Feature Preferences"
    )

    try:
        assert isinstance(fig, Figure)

        ax = fig.axes[0]

        assert ax.get_title() == "Feature Preferences"
        assert len(ax.patches) == 3

        widths = sorted(
            bar.get_width() for bar in ax.patches
        )

        assert widths == [1, 2, 3]

    finally:
        plt.close(fig)


# SV-19
def test_rating_distribution_chart(valid_df):
    fig = create_rating_distribution(
        valid_df,
        "Rating",
        "Rating Distribution"
    )

    try:
        assert isinstance(fig, Figure)

        ax = fig.axes[0]

        assert len(ax.patches) == 5

        heights = [
            bar.get_height() for bar in ax.patches
        ]

        assert heights == [0, 0, 1, 2, 1]

    finally:
        plt.close(fig)


# SV-20
def test_importance_chart(valid_df):
    fig = create_importance_chart(
        valid_df,
        FEATURE_PREFIX,
        "Feature Importance"
    )

    try:
        assert isinstance(fig, Figure)

        ax = fig.axes[0]

        assert ax.get_title() == "Feature Importance"
        assert ax.get_xlim() == pytest.approx((0, 100))

        assert len(ax.containers) == 5

        for item_index in range(2):
            total_width = sum(
                container[item_index].get_width()
                for container in ax.containers
            )

            assert total_width == pytest.approx(100.0)

    finally:
        plt.close(fig)