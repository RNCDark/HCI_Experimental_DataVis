import streamlit as st
from experimental_dashboard import render_experimental_dashboard
# TODO:: Add the import to display the survey from side bar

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
    #TODO::This will be replaced by the actual rendering in survey_dashboard.py
    st.title("Mindful AI Journal Survey")
    st.info("Survey dashboard under development")