# HCI Research Data Visualizer

## Project Overview

The HCI Research Data Visualizer is an interactive Python application designed to demonstrate the integration of statistical analysis, survey research, and data visualization in Human-Computer Interaction (HCI) research.

The application supports two research methodologies:

- **Experimental Research:** Uses synthetic data from a simulated within-subjects experiment comparing two interface designs.
- **Survey Research:** Uses actual participant survey responses collected to inform the development of Mindful AI Journal.

The application was developed incrementally throughout the HCI Application Development course, incorporating experimental analysis, survey analysis, interactive visualizations, software testing, and usability-oriented interface refinements.

## Features

### Experimental Research

- Descriptive statistical analysis.
- Interactive experimental metric selection.
- Mean comparison charts with standard deviation error bars.
- Box plots and histograms.
- Scatter plots with linear regression.
- Paired-samples t-test.
- Cohen's dz effect size calculation.
- 95% confidence interval visualization.
- Expandable statistical explanations and mathematical equations.
- Experimental dataset inspection and CSV export.
- Dataset loading and required column validation.

### Survey Research

- Participant background and experience analysis.
- Journaling and AI experience analysis.
- Application design and feature preference analysis.
- Usability requirement analysis.
- Privacy, trust, and data control analysis.
- Categorical response visualizations.
- Multiple-selection response visualizations.
- Rating distribution visualizations.
- Importance matrix visualizations.
- Consent-based response filtering.
- Conditional participant eligibility filtering.
- Expandable survey interpretation guidance.
- Aggregated statistical summary CSV exports.

### General Application Features

- Interactive Streamlit dashboards.
- Sidebar navigation between research methodologies.
- Expandable application instructions.
- Dataset transparency and research limitations.
- User-friendly error and warning messages.
- Modular application architecture.
- Cached dataset loading.

## Technologies

| Technology | Purpose |
|---|---|
| Python 3.11 | Primary programming language |
| Streamlit | Interactive user interface |
| Pandas | Dataset manipulation and aggregation |
| NumPy | Numerical calculations |
| Matplotlib | Statistical data visualization |
| SciPy | Regression and hypothesis testing |
| Pytest | Automated software testing |

## Research Datasets

### Experimental Dataset

The synthetic experimental dataset contains 60 observations from 30 simulated participants. Each participant contributes one observation for each experimental interface:

- Interface A: Conventional navigation.
- Interface B: Simplified navigation.

The experimental measurements include:

- Task completion time in seconds.
- Number of interaction errors.
- User satisfaction on a scale from 1 to 5.

The dataset demonstrates a paired experimental design suitable for within-subjects statistical analysis.

The experimental results demonstrate analytical functionality and do not establish the effectiveness of actual interface designs.

### Survey Dataset

The survey dataset contains participant responses collected to inform the design and development of Mindful AI Journal.

The survey evaluates:

- Participant demographics and technology experience.
- Previous journaling and AI experiences.
- Application design and feature preferences.
- Usability characteristics.
- Privacy, trust, and data control requirements.

The application filters responses according to participant consent and conditional question eligibility before performing statistical analysis.

Survey exports contain aggregated statistical summaries rather than individual participant records.

## Project Structure

```text
HCI_Experimental_DataVis/
├── app.py
├── experimental_dashboard.py
├── survey_dashboard.py
├── analytics.py
├── visualizations.py
├── survey_visual.py
├── generate_data.py
├── data/
│   └── experimental_data.csv
├── tests/
│   ├── test_analytics.py
│   └── test_survey_visual.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Create and activate a Conda environment:

```bash
conda create -n hci-visualizer python=3.11 -y
conda activate hci-visualizer
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Generate the synthetic experimental dataset if it is not already available:

```bash
python generate_data.py
```

Ensure the survey dataset is available at the location configured by `SURVEY_DATA_PATH` in `survey_visual.py`.

Launch the Streamlit application:

```bash
streamlit run app.py
```

The application can typically be accessed at:

http://localhost:8501

## Application Navigation

Use the sidebar to select a research methodology. Additional application instructions and dataset information are available through expandable sidebar sections.

### Experimental Research

| Tab | Description |
|---|---|
| Overview | Experimental dataset information, descriptive statistics, metric selection, and dataset export. |
| Visualizations | Interactive statistical charts for comparing measurements, examining distributions, exploring relationships, and interpreting confidence intervals. |
| Statistical Tests | Linear regression results, paired-samples hypothesis testing, effect size, confidence intervals, and mathematical explanations. |

### Survey Research

| Tab | Description |
|---|---|
| Overview | Participant background and demographic characteristics. |
| Participant Experience | Previous journaling and AI experiences with conditional participant filtering. |
| Application Preferences | Preferred application features, journaling formats, and feature importance. |
| Usability | Participant ratings of usability characteristics. |
| Privacy & Trust | AI processing comfort, privacy concerns, and preferred data controls. |

## Application Development

| Development Stage | Implementation |
|---|---|
| Initial Development | Synthetic experimental dataset generation and statistical analysis. |
| Experimental Visualization | Interactive charts, regression analysis, hypothesis testing, and statistical explanations. |
| Survey Integration | Survey data processing, additional visualization techniques, and modular research dashboards. |
| Finalization | Navigation guidance, error handling, survey interpretation, compatibility updates, and aggregated CSV exports. |

## Automated Testing

Execute the automated test suite from the project root using:

```bash
python -m pytest tests/ -v
```

### Final Testing Results

| Test Module | Passed | Total |
|---|---:|---:|
| Experimental Analytics | 14 | 14 |
| Survey Analysis | 20 | 20 |
| **Total** | **34** | **34** |

All 34 automated tests passed following the final application refinements.

Manual verification was also performed to evaluate dashboard navigation, interactive controls, interpretation expanders, and CSV export functionality.

## Application Performance

Preliminary server-side execution measurements were collected during dashboard navigation testing.

| Performance Metric | Experimental | Survey |
|---|---:|---:|
| Measurements | 4 | 3 |
| Mean Execution Time | 0.230 s | 1.208 s |
| Minimum Execution Time | 0.208 s | 1.198 s |
| Maximum Execution Time | 0.268 s | 1.222 s |

The survey dashboard required additional execution time while processing multiple survey questions, statistical summaries, and visualizations.

These measurements represent preliminary server-side execution times rather than comprehensive end-to-end performance benchmarks.

## HCI Design Considerations

The application incorporates several human-centered interface design principles:

- **Progressive disclosure:** Expandable statistical explanations, interpretation guides, and application instructions.
- **User control:** Interactive metric selection, survey question selection, and downloadable statistical summaries.
- **Recognition rather than recall:** Descriptive interface labels and organized navigation.
- **Error prevention:** Restricted regression variable selection and experimental dataset validation.
- **Error recovery:** User-friendly messages for missing, unreadable, or incomplete datasets.
- **Information transparency:** Clear differentiation between synthetic experimental data and actual survey responses.
- **Consistency:** Similar presentation and interpretation patterns across research dashboards.
- **Visual differentiation:** Consistent colors, labels, and distinct visualization techniques.
- **Privacy-conscious reporting:** Aggregated survey exports rather than individual participant records.

## Limitations

- Experimental findings are based on synthetic data and do not establish actual interface effectiveness.
- Survey findings are limited to the collected participant sample and may not generalize to a broader population.
- The application is designed around predefined dataset structures and does not support arbitrary external dataset imports.
- Brief rendering artifacts may occur when switching from the experimental dashboard to the survey dashboard during Streamlit reruns.
- The final usability refinements have been functionally verified but have not been evaluated through a formal participant-based usability study.

## Future Improvements

Potential future development opportunities include:

- Support for importing external research datasets.
- Additional qualitative data analysis capabilities.
- On-demand visualization rendering and performance optimization.
- Formal participant-based usability evaluation.
- Additional statistical analysis and reporting tools.

## Academic Context

Developed as part of the Master of Science in Computer Science program at Full Sail University to demonstrate experimental research, survey research, statistical analysis, interactive data visualization, and human-centered software development.