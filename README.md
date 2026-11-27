# Autonomous Data Analyst 📊

An automated data analytics dashboard built using Python, Pandas, Plotly, and Streamlit.

This application transforms uploaded CSV and Excel datasets into meaningful analytical insights through automated exploratory data analysis, interactive visualizations, data quality checks, and report generation.

## 🚀 Project Overview

The Autonomous Data Analyst helps users understand their datasets without manually performing every step of exploratory data analysis.

Users can upload a dataset and explore its structure, statistical properties, patterns, and potential data quality issues through an interactive dashboard.

## ✨ Features

- Dataset upload (CSV and Excel)
- Dataset overview and data preview
- Missing value analysis
- Duplicate record detection
- Data type identification
- Descriptive statistical analysis
- Categorical data analysis
- Numerical distribution analysis
- Interactive histograms and box plots
- Correlation heatmap
- Time-based trend analysis
- Regional and category comparisons
- IQR-based outlier detection
- Automatically generated analytical findings
- Downloadable Markdown report
- Downloadable CSV dataset

## 🛠️ Technologies Used

- Python
- Pandas
- NumPy
- Plotly
- Streamlit
- Tabulate

## 📂 Project Structure

```text
autonomous-data-analyst/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/autonomous-data-analyst.git
```

### 2. Navigate to the project directory

```bash
cd autonomous-data-analyst
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📊 How It Works

1. Upload a CSV or Excel dataset.
2. The application automatically examines the dataset.
3. Data quality checks and statistical summaries are generated.
4. Interactive charts help identify distributions, relationships, and trends.
5. Group comparisons reveal differences across categories or regions.
6. Analytical findings and downloadable outputs are provided.

## 🔍 Analytical Approach

The application uses descriptive statistics, correlation analysis, time-based aggregation, categorical comparisons, and IQR-based outlier detection.

Outliers are flagged for investigation rather than automatically removed.

## 🎯 Project Objective

To simplify exploratory data analysis and make data insights more accessible through an interactive and automated analytical workflow.

## 📌 Current Status

Version 1.0 — Automated EDA and reporting dashboard.

Future enhancements may include AI-generated explanations, forecasting, anomaly detection, advanced machine learning, and PDF report generation.

## 👩‍💻 Author

Devadharshini Esther

GitHub: https://github.com/esther-2005

LinkedIn: https://linkedin.com/in/devadharshini-esther-275a11282
