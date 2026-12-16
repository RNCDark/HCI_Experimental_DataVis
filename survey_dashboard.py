import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from survey_visual import (
    SURVEY_DATA_PATH,
    MIN_PARTICIPANTS,
    FEATURE_PREFIX,
    USABILITY_PREFIX,
    JOURNAL_EXPERIENCE_COLUMN,
    AI_EXPERIENCE_COLUMN,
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


@st.cache_data
def load_data():
    """Load and filter survey responses."""

    raw_df = load_survey_data(SURVEY_DATA_PATH)
    valid_df = filter_valid_responses(raw_df)

    return raw_df, valid_df

# Helper functions
def display_figure(fig):
    """Display and release a Matplotlib figure."""

    st.pyplot(fig)
    plt.close(fig)

def download_summary(summary, title):
    """Allow users to download aggregated survey results."""

    file_name = title.lower().replace(" ", "_")

    st.download_button(
        label="Download Summary (CSV)",
        data=summary.to_csv(index=True),
        file_name=f"{file_name}_summary.csv",
        mime="text/csv",
        key=f"download_{title}"
    )


def render_categorical_question(df, column, title):
    """Display a categorical chart and summary table."""

    display_figure(
        create_categorical_chart(df, column, title)
    )

    summary = analyze_categorical(df, column)

    st.dataframe(
        summary,
        width="stretch"
    )

    download_summary(summary, title)

    with st.expander("Understanding categorical distributions"):
        st.markdown(
            """
            - **Frequency:** Number of participants who
              selected a particular response.
            - **Percentage:** Proportion of valid responses
              represented by each category.
            - **Distribution:** Shows how responses are
              divided among the available categories.

            These results help identify common participant
            characteristics and preferences.
            """
        )


def render_multiple_selection_question(df, column, title):
    """Display a multiple-selection chart and summary."""

    display_figure(
        create_multi_selection(df, column, title)
    )

    st.caption(
        "Participants could select multiple responses. "
        "Percentages may exceed 100% when combined."
    )

    summary = analyze_multiple_selection(df, column)

    st.dataframe(
        summary,
        width="stretch"
    )

    download_summary(summary, title)

    with st.expander("Understanding multiple-selection responses"):
        st.markdown(
            """
            - **Frequency:** Number of participants who
              selected a particular option.
            - **Percentage:** Proportion of applicable
              respondents who selected that option.
            - **Response overlap:** Participants may select
              more than one option.

            Combined percentages may exceed 100% because
            responses are not mutually exclusive.

            These results help identify common preferences,
            challenges, and feature priorities.
            """
        )


def render_rating_question(df, column, title):
    """Display a rating distribution and descriptive statistics."""

    display_figure(
        create_rating_distribution(df, column, title)
    )

    summary = analyze_rating(df, column)

    col1, col2, col3 = st.columns(3)

    col1.metric("Mean Rating", f"{summary['Mean']:.2f}")
    col2.metric("Median Rating", f"{summary['Median']:.2f}")
    col3.metric(
        "Standard Deviation",
        f"{summary['Standard Deviation']:.2f}"
    )

    summary_df = summary.to_frame(name="Value")

    st.dataframe(
        summary_df,
        width="stretch"
    )

    download_summary(summary_df, title)

    with st.expander("Understanding rating distributions"):
        st.markdown(
            """
            - **Mean:** Average numerical rating.
            - **Median:** Middle rating when responses
              are arranged in numerical order.
            - **Standard deviation:** Indicates how
              dispersed the ratings are.
            - **Distribution:** Shows the frequency of
              responses across the rating scale.

            A higher standard deviation indicates greater
            variation in participant ratings, while a lower
            standard deviation indicates more consistent ratings.

            Ratings should be interpreted alongside their
            distributions rather than relying solely on averages.
            """
        )


def render_importance_question(df, prefix, title):
    """Display an importance matrix and descriptive statistics."""

    display_figure(
        create_importance_chart(df, prefix, title)
    )

    st.caption(
        "Importance percentages exclude missing and "
        "'Not applicable / Unsure' responses."
    )

    summary = analyze_importance_matrix(df, prefix)

    st.dataframe(
        summary,
        width="stretch"
    )

    download_summary(summary, title)

    with st.expander("Understanding importance ratings"):
        st.markdown(
            """
            - **Importance distribution:** Shows how
              participants rated each characteristic.
            - **Higher importance ratings:** May indicate
              stronger participant preferences.
            - **Lower importance ratings:** May indicate
              characteristics that participants consider
              less essential.

            Missing and 'Not applicable / Unsure' responses
            are excluded from importance percentages.

            These findings can help prioritize application
            features and usability requirements during
            user-centered development.
            """
        )

def render_question_selector(df, questions, key):
    """Render a selected survey question based on its data type."""

    selected = st.selectbox(
        "Select a survey question",
        options=list(questions.keys()),
        key=key
    )

    column, question_type = questions[selected]

    if column not in df.columns:
        st.error(f"Survey column not found: {column}")
        return

    if df[column].dropna().empty:
        st.info("No responses are available for this question.")
        return

    if question_type == "categorical":
        render_categorical_question(df, column, selected)

    elif question_type == "multiple":
        render_multiple_selection_question(df, column, selected)

    elif question_type == "rating":
        render_rating_question(df, column, selected)

# Dashboard
def render_survey_dashboard():
    st.title("Mindful AI Journal — Survey Research")

    st.markdown(
        "Interactive visualization of participant experiences, "
        "application preferences, usability requirements, "
        "and privacy concerns."
    )

    st.info(
        "This dashboard uses real survey responses collected "
        "to inform the design of Mindful AI Journal. "
        "Unlike the experimental dashboard, these data "
        "were not synthetically generated."
    )

    try:
        raw_df, df = load_data()

    except (FileNotFoundError, ValueError) as error:
        st.error(str(error))
        return

    total_responses = len(raw_df)
    valid_responses = len(df)
    excluded_responses = total_responses - valid_responses

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Responses", total_responses)
    col2.metric("Valid Responses", valid_responses)
    col3.metric("Excluded Responses", excluded_responses)

    if valid_responses < MIN_PARTICIPANTS:
        st.warning(
            f"At least {MIN_PARTICIPANTS} consenting "
            "participants are required for this analysis."
        )
        return

    st.divider()

    (
        overview_tab,
        experience_tab,
        preferences_tab,
        usability_tab,
        privacy_tab
    ) = st.tabs([
        "Overview",
        "Participant Experience",
        "Application Preferences",
        "Usability",
        "Privacy & Trust"
    ])

    # Overview tab
    with overview_tab:
        st.header("Participant Background")

        overview_questions = {
            "Age Distribution": (
                "What is your age range?",
                "categorical"
            ),

            "Primary Device": (
                "Which device do you primarily use for personal applications?",
                "categorical"
            ),

            "Previous Journaling Experience": (
                JOURNAL_EXPERIENCE_COLUMN,
                "categorical"
            ),

            "Previous AI Experience": (
                AI_EXPERIENCE_COLUMN,
                "categorical"
            ),

            "Technology Comfort": (
                "How comfortable are you with learning to use new digital applications?",
                "rating"
            ),

            "Previously Used Application Types": (
                "Which of the following types of applications have you used before?",
                "multiple"
            )
        }

        render_question_selector(
            df,
            overview_questions,
            key="overview_question"
        )

    # Experience tab
    with experience_tab:
        st.header("Participant Experience")

        experience_type = st.radio(
            "Select experience category",
            ["Journaling Experience", "AI Experience"],
            horizontal=True
        )

        if experience_type == "Journaling Experience":

            eligible_df = df.loc[
                df[JOURNAL_EXPERIENCE_COLUMN].eq("Yes")
            ].copy()

            questions = {
                "Journaling Frequency": (
                    "How often do you currently engage in personal journaling?",
                    "categorical"
                ),

                "Previously Used Journaling Methods": (
                    "Which Journaling Methods have you used?",
                    "multiple"
                ),

                "Primary Reasons for Journaling": (
                    "What are your primary reasons for journaling?",
                    "multiple"
                ),

                "Journaling Challenges": (
                    "What challenges have you experienced when maintaining a personal journal?",
                    "multiple"
                ),

                "Previous Journaling Satisfaction": (
                    "Overall, how satisfied have you been with your previous journaling methods?",
                    "rating"
                )
            }

        else:

            eligible_df = df.loc[
                df[AI_EXPERIENCE_COLUMN].eq("Yes")
            ].copy()

            questions = {
                "AI Usage Frequency": (
                    "How frequently do you use AI-powered assistants or chatbots?",
                    "categorical"
                ),

                "Purposes of AI Usage": (
                    "For which purposes have you used AI-powered assistants or chatbots?",
                    "multiple"
                ),

                "Previous AI Satisfaction": (
                    "Overall, how satisfied have you been with your previous interactions with AI assitants or chatbots?",
                    "rating"
                ),

                "Previous AI Challenges": (
                    "Which challenges, if any, have you encountered when interacting with AI-powered applications?",
                    "multiple"
                )
            }

        col1, col2 = st.columns(2)

        col1.metric("Eligible Participants", len(eligible_df))
        col2.metric(
            "Not Applicable",
            len(df) - len(eligible_df)
        )

        if eligible_df.empty:
            st.info("No eligible participants for this section.")

        else:
            render_question_selector(
                eligible_df,
                questions,
                key=f"experience_{experience_type}"
            )

    # Preference tab
    with preferences_tab:
        st.header("Application Design and Feature Preferences")

        preferences_questions = {
            "Application Interest": (
                "How interested would you be in using an application like Mindful AI Journal?",
                "rating"
            ),

            "Preferred Journaling Experience": (
                "Which journaling experience would you prefer?",
                "categorical"
            ),

            "Development Feature Priorities": (
                "If you could select up to three features to prioritize in the development of Mindful AI Journal, which would you choose?",
                "multiple"
            ),

            "Preferred Journal Input Method": (
                "How would you prefer to create journal entries?",
                "categorical"
            ),

            "Preferred Journaling Formats": (
                "Which journaling formats would you be interested in using?",
                "multiple"
            ),

            "Preferred AI Feedback": (
                "If you chose to use AI-generated journaling feedback, what type of feedback would you prefer?",
                "multiple"
            )
        }

        render_question_selector(
            df,
            preferences_questions,
            key="preferences_question"
        )

        st.divider()

        st.subheader("Feature Importance")

        render_importance_question(
            df,
            FEATURE_PREFIX,
            "Journaling Feature Importance"
        )

    # Usability tab
    with usability_tab:
        st.header("Usability Requirements")

        st.markdown(
            "Evaluate the importance of usability characteristics "
            "when designing a digital journaling application."
        )

        render_importance_question(
            df,
            USABILITY_PREFIX,
            "Usability Characteristic Importance"
        )

    # Privacy tab
    with privacy_tab:
        st.header("Privacy, Trust and Data Control")

        privacy_questions = {
            "AI Processing Comfort": (
                "How comfortable would you be with an AI system processing your journal entries to generate personalized feedback?",
                "rating"
            ),

            "Privacy and AI Concerns": (
                "What concerns, if any, would you have about using an AI-powered journaling application?",
                "multiple"
            ),

            "Preferred Privacy and Data Controls": (
                "Which privacy and data control features would you consider important in a journaling application?",
                "multiple"
            )
        }

        render_question_selector(
            df,
            privacy_questions,
            key="privacy_question"
        )