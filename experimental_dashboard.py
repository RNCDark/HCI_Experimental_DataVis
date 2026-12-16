import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from generate_data import DATA_PATH

from analytics import (
    calculate_descriptive_statistics,
    calculate_linear_regression,
    calculate_paired_t_test
)

from visualizations import (
    METRIC_LABELS,
    INTERFACE_LABELS,
    create_mean_comparison_chart,
    create_box_plot,
    create_histogram,
    create_regression_plot,
    create_confidence_interval_plot
)

@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)

def render_experimental_dashboard():
    st.title("HCI Experimental Data Visualizer")

    st.markdown(
        """
        An interactive application for exploring experimental
        measurements, comparing interface performance, and
        interpreting statistical results in Human-Computer
        Interaction research.
        """
    )

    st.info(
        "This application uses synthetic experimental data. "
        "The results demonstrate analytical and visualization "
        "functionality rather than findings from actual participants."
    )

    try:
        df = load_data()

    except FileNotFoundError:
        st.error(
            "The experimental dataset could not be found. "
            "Generate the dataset before continuing."
        )
        return

    except (ValueError, pd.errors.ParserError):
        st.error(
            "The experimental dataset could not be read. "
            "Verify that the CSV file contains valid data."
        )
        return

    if df.empty:
        st.warning(
            "The experimental dataset contains no observations."
        )
        return

    required_columns = {
        "participant_id",
        "interface",
        "completion_time",
        "errors",
        "satisfaction"
    }

    missing_columns = required_columns.difference(df.columns)

    if missing_columns:
        st.error(
            "The experimental dataset is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )
        return

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Simulated Participants",
        df["participant_id"].nunique()
    )

    col2.metric(
        "Total Observations",
        len(df)
    )

    col3.metric(
        "Experimental Interfaces",
        df["interface"].nunique()
    )

    st.divider()

    # Tabs for different sections of the application\
    overview_tab, visualization_tab, statistics_tab = st.tabs([
        "Overview",
        "Visualizations",
        "Statistical Tests"
    ])

    # Overview Tab
    with overview_tab:
        st.header("Experimental Dataset Overview")

        st.markdown(
            """
            The dataset represents a simulated within-subjects
            experiment in which 30 participants complete tasks
            using two different interface designs.

            - **Interface A:** Conventional navigation.
            - **Interface B:** Simplified navigation.

            Each participant contributes one observation
            for each interface.
            """
        )

        st.subheader("Descriptive Statistics")

        selected_metric = st.selectbox(
            "Select an experimental metric",
            options=list(METRIC_LABELS.keys()),
            format_func=lambda metric: METRIC_LABELS[metric],
            key="overview_metric"
        )

        summary = calculate_descriptive_statistics(
            df,
            selected_metric
        )

        summary = summary.rename(
            index=INTERFACE_LABELS,
            columns={
                "count": "Count",
                "mean": "Mean",
                "median": "Median",
                "variance": "Variance",
                "std_dev": "Standard Deviation",
                "min_value": "Minimum",
                "max_value": "Maximum"
            }
        ).rename_axis("Interface")

        st.dataframe(summary, width="stretch")

        st.caption(
            "Variance and standard deviation are calculated "
            "using sample statistics (n - 1)."
        )

        with st.expander("Understanding descriptive statistics"):
            st.markdown(
                """
                - **Mean:** Average of the observations.
                - **Median:** Middle value of the observations.
                - **Variance:** Dispersion measured using squared deviations.
                - **Standard deviation:** Dispersion expressed in the original units.
                - **Minimum and maximum:** Lowest and highest observed values.
                """
            )

        st.divider()

        with st.expander("View experimental dataset"):
            st.dataframe(df, width="stretch")

            st.download_button(
                label="Download Dataset (CSV)",
                data=df.to_csv(index=False),
                file_name="experimental_data.csv",
                mime="text/csv"
            )

    # Visualizations Tab
    with visualization_tab:
        st.header("Interactive Data Visualizations")

        st.markdown(
            "Explore experimental measurements through "
            "different statistical visualization techniques."
        )

        chart_type = st.selectbox(
            "Select a visualization",
            options=[
                "Mean Comparison",
                "Box Plot",
                "Histogram",
                "Linear Regression",
                "Confidence Interval"
            ],
            key="chart_type"
        )

        fig = None

        if chart_type in [
            "Mean Comparison",
            "Box Plot",
            "Histogram"
        ]:
            metric = st.selectbox(
                "Select an experimental metric",
                options=list(METRIC_LABELS.keys()),
                format_func=lambda m: METRIC_LABELS[m],
                key="visualization_metric"
            )

            if chart_type == "Mean Comparison":
                fig = create_mean_comparison_chart(df, metric)

                st.caption(
                    "Compare average measurements between interfaces. "
                    "Error bars represent one sample standard deviation."
                )

            elif chart_type == "Box Plot":
                fig = create_box_plot(df, metric)

                st.caption(
                    "Compare medians, quartiles, distributions, "
                    "and potential outliers."
                )

            elif chart_type == "Histogram":
                fig = create_histogram(df, metric)

                st.caption(
                    "Examine measurement frequencies, distribution "
                    "patterns, and overlap between interfaces."
                )

        elif chart_type == "Linear Regression":
            col1, col2 = st.columns(2)

            with col1:
                x_metric = st.selectbox(
                    "Independent variable (X)",
                    options=["errors", "completion_time"],
                    format_func=lambda m: METRIC_LABELS[m],
                    key="regression_x"
                )

            with col2:
                y_metric = st.selectbox(
                    "Dependent variable (Y)",
                    options=[
                        m for m in ["errors", "completion_time"]
                        if m != x_metric
                    ],
                    format_func=lambda m: METRIC_LABELS[m],
                    key="regression_y"
                )

            fig = create_regression_plot(
                df,
                x_metric,
                y_metric
            )

            st.caption(
                "Examine linear relationships between experimental "
                "measurements. Correlation does not establish causation."
            )

        elif chart_type == "Confidence Interval":
            fig = create_confidence_interval_plot(
                df,
                "completion_time"
            )

            st.caption(
                "Visualize the estimated mean paired difference "
                "and its 95% confidence interval. The dashed line "
                "represents no difference between interfaces."
            )

        if fig is not None:
            st.pyplot(fig, width="stretch")
            plt.close(fig)

    # Statistical Tests Tab
    with statistics_tab:
        st.header("Statistical Analysis")

        st.markdown(
            "Examine relationships between experimental variables "
            "and evaluate differences between interface designs."
        )

        st.subheader("Linear Regression Analysis")

        st.markdown(
            "This analysis examines the relationship between "
            "interaction errors and task completion time "
            "within each experimental interface."
        )

        regression_results = []

        for interface in ["A", "B"]:
            interface_data = df[df["interface"] == interface]

            result = calculate_linear_regression(interface_data)

            regression_results.append({
                "Interface": INTERFACE_LABELS[interface],
                "Slope": result["slope"],
                "Intercept": result["intercept"],
                "Correlation (r)": result["r_value"],
                "R²": result["r_squared"],
                "p-value": result["p_value"],
                "Standard Error": result["std_err"]
            })

        regression_summary = pd.DataFrame(regression_results)

        st.dataframe(
            regression_summary.round(4),
            hide_index=True,
            width="stretch"
        )

        with st.expander("Understanding linear regression"):
            st.latex(r"\hat{y} = \beta_0 + \beta_1x")

            st.markdown(
                """
                - **Slope:** Predicted change in the dependent variable
                for each additional unit of the independent variable.
                - **Intercept:** Predicted value when the independent
                variable equals zero.
                - **Correlation (r):** Strength and direction of
                the linear relationship.
                - **R²:** Proportion of observed variation explained
                by the regression model.
                - **p-value:** Evidence against the null hypothesis
                that the regression slope equals zero.
                """
            )

            st.caption(
                "Correlation does not establish causation."
            )

        st.divider()

        st.subheader("Paired-Samples t-Test")

        st.markdown(
            """
            Compare task completion times between Interface A
            and Interface B using paired observations from
            the same simulated participants.
            """
        )

        st.markdown("**Research Hypotheses**")

        st.latex(r"H_0: \mu_d = 0")
        st.latex(r"H_1: \mu_d \neq 0")

        st.caption(
            "Two-tailed hypothesis test with a significance "
            "level of 0.05."
        )

        test_result = calculate_paired_t_test(
            df,
            "completion_time"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Mean Paired Difference",
            f"{test_result['mean_difference']:.2f} s"
        )

        col2.metric(
            "t-Statistic",
            f"{test_result['t_statistic']:.3f}"
        )

        col3.metric(
            "p-value",
            f"{test_result['p_value']:.3e}"
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Participant Pairs",
            test_result["sample_size"]
        )

        col5.metric(
            "Degrees of Freedom",
            test_result["degrees_of_freedom"]
        )

        col6.metric(
            "Cohen's dz",
            f"{test_result['cohens_d']:.3f}"
        )

        st.markdown(
            f"**95% Confidence Interval:** "
            f"[{test_result['ci_lower']:.3f}, "
            f"{test_result['ci_upper']:.3f}] seconds"
        )

        if test_result["significant"]:
            st.success(
                "Reject the null hypothesis. The simulated "
                "completion times demonstrate a statistically "
                "significant mean difference between interfaces."
            )
        else:
            st.info(
                "Fail to reject the null hypothesis. There is "
                "insufficient statistical evidence of a mean difference."
            )

        st.caption(
            "These results are based on synthetic data and "
            "do not establish actual interface effectiveness."
        )

        with st.expander("Understanding hypothesis testing"):
            st.markdown("**Paired-samples t-statistic**")

            st.latex(
                r"t = \frac{\bar{d}}{s_d / \sqrt{n}}"
            )

            st.markdown(
                """
                The paired-samples t-test evaluates whether
                the mean difference between related observations
                is statistically distinguishable from zero.
                """
            )

            st.markdown("**Cohen's dz Effect Size**")

            st.latex(r"d_z = \frac{\bar{d}}{s_d}")

            st.markdown(
                """
                Effect size measures the standardized magnitude
                of the paired difference.

                Conventional interpretation guidelines:

                - 0.2: Small effect
                - 0.5: Medium effect
                - 0.8: Large effect

                These thresholds are general guidelines rather
                than universal rules.
                """
            )

            st.markdown("**95% Confidence Interval**")

            st.latex(
                r"CI = \bar{d} \pm t_{0.975,n-1}"
                r"\frac{s_d}{\sqrt{n}}"
            )

            st.markdown(
                """
                The confidence interval communicates uncertainty
                surrounding the estimated mean paired difference.

                Statistical significance, effect size, and confidence
                intervals should be interpreted together.
                """
            )

            st.caption(
                "The paired t-test assumes independent participant "
                "pairs and approximately normally distributed "
                "paired differences."
            )