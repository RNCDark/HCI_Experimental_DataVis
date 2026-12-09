from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Project configuration
BASE_DIR = Path(__file__).resolve().parent
SURVEY_DATA_PATH = BASE_DIR / "data" / "survey_responses.csv"
OUTPUT_DIR = BASE_DIR / "output"

MIN_PARTICIPANTS = 10  # Minimum number of participants required for analysis

CONSENT_COLUMN = (
    "I confirm that I have read the information above, "
    "and voluntarily agree to participate in this survey."
)

IMPORTANCE_SCALE = {
    "Not at all important": 1,
    "Slightly important": 2,
    "Moderately important": 3,
    "Very important": 4,
    "Extremely important": 5
}

FEATURE_PREFIX = (
    "How important would each of the following "
    "features be to you in a journaling application?"
)

USABILITY_PREFIX = (
    "How important are the following characteristics "
    "when using a digital journaling application?"
)

JOURNAL_EXPERIENCE_COLUMN = (
    "Have you ever maintained a personal journal, "
    "either digitally or on paper?"
)

AI_EXPERIENCE_COLUMN = (
    "Have you previously used an AI assistant or chatbot, "
    "such as ChatGPT, Google Gemini, Microsoft Copilot, or Claude?"
)

def load_survey_data(file_path: Path) -> pd.DataFrame:
    """Load survey responses and normalize column names."""

    if not file_path.exists():
        raise FileNotFoundError(f"Survey data file not found: {file_path}")

    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip()
    return df

def filter_valid_responses(df: pd.DataFrame) -> pd.DataFrame:
    """Filter out responses that did not give consent"""

    if CONSENT_COLUMN not in df.columns:
        raise ValueError(f"Consent column '{CONSENT_COLUMN}' not found in data.")

    consent = (
        df[CONSENT_COLUMN]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    valid_df = df.loc[consent.eq("yes").fillna(False)].copy()
    return valid_df.reset_index(drop=True)

def analyze_categorical(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Calculate frequencies and percentages."""
    responses = df[column].dropna()
    counts = responses.value_counts()

    summary = pd.DataFrame({
        "Count": counts,
        "Percentage": (counts / len(responses) * 100).round(2)
    })

    summary.index.name = 'Response'
    return summary

# Function to analyze numerical rating data
def analyze_rating(df: pd.DataFrame, column: str) -> pd.Series:
    """Calculate descriptive statistics for ratings."""

    ratings = pd.to_numeric(df[column], errors='coerce').dropna()

    return pd.Series({
        "Responses": len(ratings),
        "Mean": ratings.mean(),
        "Median": ratings.median(),
        "Standard Deviation": ratings.std(),
        "Minimum": ratings.min(),
        "Maximum": ratings.max()
    }).round(2)

# Function to analyze multiple selection questions
def analyze_multiple_selection(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Calculate frequencies and percentages for checkbox questions."""

    responses = df[column].dropna().astype(str).str.strip()
    responses = responses[responses.ne("")]

    selections = responses.str.split(r";|,(?![^()]*\))", regex=True).explode().str.strip()

    selections = selections[selections.ne('')]

    # Prevent duplicate selections from the same respondent
    selections = selections.reset_index()
    selections = selections.drop_duplicates()

    counts = selections[column].value_counts()

    summary = pd.DataFrame({
        "Count": counts,
        "Percentage": (counts / len(responses) * 100).round(2)
    })

    summary.index.name = 'Selection'
    return summary

def analyze_importance_matrix(df: pd.DataFrame, question_prefix: str) -> pd.DataFrame:
    """Calculate descriptive statistics for importance ratings."""

    columns = [
        column for column in df.columns
        if column.startswith(question_prefix)
    ]

    if not columns:
        raise ValueError(
            f"No matrix columns found for: {question_prefix}"
        )

    results = []

    for column in columns:

        item = (
            column.split("[", 1)[-1]
            .rstrip("]")
            .strip()
        )

        responses = df[column].dropna().astype(str).str.strip()

        # Count non-numerical responses separately
        unsure_count = responses.eq(
            "Not applicable / Unsure"
        ).sum()

        # Validate response labels
        valid_options = [
            *IMPORTANCE_SCALE.keys(),
            "Not applicable / Unsure"
        ]

        unknown = responses[
            ~responses.isin(valid_options)
        ]

        if not unknown.empty:
            raise ValueError(
                f"Unexpected ratings for {item}: "
                f"{unknown.unique()}"
            )

        # Convert applicable responses to numerical ratings
        ratings = responses.map(IMPORTANCE_SCALE).dropna()

        results.append({
            "Item": item,
            "Total Responses": len(responses),
            "Valid Ratings": len(ratings),
            "N/A or Unsure": unsure_count,
            "Mean": ratings.mean(),
            "Median": ratings.median(),
            "Standard Deviation": ratings.std(),
            "High Importance (%)": (
                ratings.ge(4).mean() * 100
            )
        })

    summary = pd.DataFrame(results)

    summary = summary.sort_values(
        by="Mean",
        ascending=False
    )

    return summary.set_index("Item").round(2)

def create_categorical_chart(df: pd.DataFrame, column: str, title: str) -> plt.Figure:
    """Visualize catergorical response frequencies."""

    summary = analyze_categorical(df, column)
    summary = summary.sort_values("Count")

    fig, ax = plt.subplots(figsize=(10, 5))

    bars = ax.barh(
        summary.index.astype(str),
        summary["Count"],
        color="steelblue"
    )

    labels = [
        f"{count} ({percentage:.1f}%)"
        for count, percentage in zip(
            summary["Count"],
            summary["Percentage"]
        )
    ]

    ax.bar_label(bars, labels=labels, padding=4)

    ax.set_title(title)
    ax.set_xlabel("Number of Respondents")
    ax.set_ylabel("Response")

    ax.margins(x=0.25)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)

    fig.tight_layout()
    return fig

def create_multi_selection(df: pd.DataFrame, column: str, title: str) -> plt.Figure:
    """Visualize frequencies for multiple-selection questions."""

    summary = analyze_multiple_selection(df, column)
    summary = summary.sort_values("Count")

    fig, ax = plt.subplots(
        figsize=(10, max(4, len(summary) * 0.55))
    )

    bars = ax.barh(
        summary.index.astype(str),
        summary["Count"],
        color="teal"
    )

    labels = [
        f"{count} ({percentage:.1f}%)"
        for count, percentage in zip(
            summary["Count"],
            summary["Percentage"]
        )
    ]

    ax.bar_label(bars, labels=labels, padding=4)

    ax.set_title(title)
    ax.set_xlabel("Number of Respondents")
    ax.set_ylabel("Selection")

    ax.margins(x=0.25)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)

    fig.tight_layout()
    return fig

def create_rating_distribution(df: pd.DataFrame, column: str, title: str) -> plt.Figure:
    """Visualize the distribution of ordinal ratings."""

    ratings = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    ratings = ratings[ratings.isin(range(1, 6))]

    counts = (
        ratings.value_counts().reindex(range(1,6), fill_value=0).sort_index()
    )

    fig, ax = plt.subplots(figsize=(9,5))

    bars = ax.bar(
        counts.index,
        counts.values,
        color="steelblue"
    )

    ax.bar_label(bars, padding=4)

    ax.set_title(title)
    ax.set_xlabel("Rating")
    ax.set_ylabel("Number of Respondent")
    ax.set_xticks(range(1,6))

    ax.margins(y=0.15)
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    fig.tight_layout()
    return fig

def create_importance_chart(df: pd.DataFrame, question_prefix: str, title: str) -> plt.Figure:
    """Visualize importance ratings as stacked percentages."""

    columns = [
        column for column in df.columns
        if column.startswith(question_prefix)
    ]

    if not columns:
        raise ValueError("No matching importance columns found.")

    response_options = list(IMPORTANCE_SCALE.keys())
    results = {}

    for column in columns:
        item = (
            column.split("[", 1)[-1]
            .rstrip("]")
            .strip()
        )

        responses = df[column].dropna().astype(str).str.strip()

        applicable = responses[
            responses.isin(response_options)
        ]

        counts = (
            applicable.value_counts()
            .reindex(response_options, fill_value=0)
        )

        if len(applicable) > 0:
            percentages = counts / len(applicable) * 100
        else:
            percentages = counts.astype(float)

        results[item] = percentages

    distribution = pd.DataFrame(results).T

    distribution = distribution.sort_values(
        by=["Extremely important", "Very important"]
    )

    colors = [
        "#b85c45",
        "#e4ae87",
        "#b7b7b7",
        "#88b6a0",
        "#34795b"
    ]

    fig, ax = plt.subplots(
        figsize=(12, max(5, len(distribution) * 0.55))
    )

    distribution.plot(
        kind="barh",
        stacked=True,
        color=colors,
        ax=ax,
        width=0.75
    )

    ax.set_title(title)
    ax.set_xlabel("Percentage of Applicable Responses")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)

    ax.legend(
        title="Importance Rating",
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=2
    )

    fig.tight_layout()

    return fig