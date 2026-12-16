import streamlit as st
from experimental_dashboard import render_experimental_dashboard
from survey_dashboard import render_survey_dashboard

st.set_page_config(
    page_title="HCI Research Data Visualizer",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("HCI Research Visualizer")

st.sidebar.markdown(
    "Explore, analyze, and visualize data "
    "from different HCI research methodologies."
)

st.sidebar.divider()

research_method = st.sidebar.radio(
    "Select Research Method",
    [
        "Experimental Research", 
        "Survey Research"
    ]
)

st.sidebar.divider()

with st.sidebar.expander("How to use this application"):
    st.markdown(
        """
        1. Select a research method.
        2. Navigate through the dashboard tabs.
        3. Select a metric or survey question.
        4. Explore visualizations and statistical summaries.
        """
    )

with st.sidebar.expander("About the datasets"):
    st.markdown(
        """
        **Experimental Research**

        Uses simulated participant data to demonstrate
        experimental analysis and statistical methods.

        **Survey Research**

        Uses actual survey responses collected to inform
        the design of Mindful AI Journal.
        """
    )

if research_method == "Experimental Research":
    render_experimental_dashboard()
elif research_method == "Survey Research":
    render_survey_dashboard()