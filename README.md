# Autonomous Data Analyst (Starter)

A local Streamlit app that accepts CSV/Excel files and automatically performs:
- Dataset overview and preview
- Data quality checks (missing values, duplicates, data types)
- Descriptive statistics
- Category frequency analysis
- Histograms and box plots
- Correlation heatmap
- Monthly trend analysis when date + numeric columns exist
- Group/region comparisons
- IQR outlier scan
- Downloadable Markdown report and CSV

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create a virtual environment (recommended):

   Windows:
   `py -m venv .venv`
   `.venv\Scripts\activate`

   macOS/Linux:
   `python3 -m venv .venv`
   `source .venv/bin/activate`

4. Install dependencies:
   `pip install -r requirements.txt`

5. Run:
   `streamlit run app.py`

6. The app opens in your browser. Upload a CSV or Excel file.

## Notes
- This is a portfolio-ready starter, not a fully autonomous enterprise analyst.
- It does not infer every business definition or guarantee a report for every dataset.
- Review findings before making business decisions.
- Original data is not overwritten; outliers are flagged, not automatically removed.
