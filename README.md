# HCI Experimental Data Visualizer

## Project Overview

The HCI Experimental Data Visualizer is an interactive Python application designed to demonstrate the integration of statistical analysis and data visualization in Human-Computer Interaction (HCI) research.

The application builds upon the experimental research methodology discussed in the Week 1 assignment by simulating a within-subjects experiment comparing two interface designs:

- Interface A: Conventional navigation.
- Interface B: Simplified navigation.

The application uses synthetic experimental data and does not represent findings collected from actual human participants.

## Features

- Interactive Streamlit dashboard.
- Descriptive statistical analysis.
- Experimental metric selection.
- Mean comparison charts with standard deviation error bars.
- Box plots and histograms.
- Scatter plots with linear regression.
- Paired-samples t-test.
- Cohen's dz effect size calculation.
- 95% confidence interval visualization.
- Expandable statistical explanations and mathematical equations.
- Experimental dataset inspection and CSV export.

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

## Experimental Dataset

The synthetic dataset contains 60 observations from 30 simulated participants. Each participant contributes one observation for each experimental interface.

The experimental measurements include:

- Task completion time in seconds.
- Number of interaction errors.
- User satisfaction on a scale from 1 to 5.

The dataset demonstrates a paired experimental design suitable for within-subjects statistical analysis.

## Project Structure

```text
HCI_Experimental_DataVis/
├── app.py
├── analytics.py
├── visualizations.py
├── generate_data.py
├── data/
│   └── experimental_data.csv
├── tests/
│   └── test_analytics.py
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

Generate the synthetic experimental dataset:

```bash
python generate_data.py
```

Launch the Streamlit application:

```bash
streamlit run app.py
```

The application can typically be accessed at:

http://localhost:8501

## Application Navigation

### Overview

Displays experimental dataset information, descriptive statistics, selectable metrics, and downloadable experimental data.

### Visualizations

Provides interactive statistical visualizations for comparing experimental measurements, examining distributions, exploring relationships, and interpreting confidence intervals.

### Statistical Tests

Displays linear regression results, paired-samples hypothesis testing, effect size, confidence intervals, and explanations of statistical equations.

## Automated Testing

Execute the automated test suite using:

```bash
python -m pytest tests/ -v
```

### Testing Results

| Test Category | Passed | Total |
|---|---:|---:|
| Dataset Integrity | 5 | 5 |
| Descriptive Statistics | 2 | 2 |
| Linear Regression | 3 | 3 |
| Paired-Samples t-Test | 4 | 4 |
| Total | 14 | 14 |

All 14 automated tests passed in 1.59 seconds during the development evaluation.

## HCI Design Considerations

The application incorporates several human-centered interface design principles:

- Progressive disclosure through expandable statistical explanations.
- User control through interactive visualization and metric selection.
- Recognition rather than recall through descriptive interface labels.
- Error prevention through restricted regression variable selection.
- Information transparency through dataset inspection and statistical explanations.
- Visual differentiation through consistent colors, labels, and distinct scatter plot markers.

## Limitations

The application uses synthetic experimental data and does not establish the effectiveness of actual interface designs. Statistical results are intended to demonstrate analytical functionality rather than empirical research findings.

The current implementation is designed around a predefined experimental dataset and does not support importing arbitrary external datasets.

## Academic Context

Developed as part of the Master of Science in Computer Science program at Full Sail University to demonstrate statistical analysis, interactive data visualization, and human-centered software design.