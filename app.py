import streamlit as st
from experimental_dashboard import render_experimental_dashboard
from survey_dashboard import render_survey_dashboard

st.set_page_config(
    page_title="HCI Experimental Data Visualizer",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("Research Methods")

research_method = st.sidebar.radio(
    "Select Research Method",
    [
        "Experimental Research", 
        "Survey Research"
    ]
)

if research_method == "Experimental Research":
    render_experimental_dashboard()
elif research_method == "Survey Research":
    render_survey_dashboard()