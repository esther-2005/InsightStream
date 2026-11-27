import io
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Autonomous Data Analyst", page_icon="📊", layout="wide")

st.title("📊 Autonomous Data Analyst")
st.caption("Upload a CSV or Excel file. The app automatically profiles, analyzes, visualizes, and summarizes your data.")

@st.cache_data(show_spinner=False)
def load_data(file_bytes: bytes, file_name: str):
    suffix = file_name.lower().rsplit(".", 1)[-1]
    if suffix == "csv":
        return pd.read_csv(io.BytesIO(file_bytes))
    if suffix in {"xlsx", "xls"}:
        return pd.read_excel(io.BytesIO(file_bytes), sheet_name=None)
    raise ValueError("Supported formats are CSV, XLSX, and XLS.")

def clean_column_names(df):
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    return df

def infer_dates(df):
    df = df.copy()
    converted = []
    for col in df.columns:
        if df[col].dtype == "object":
            name_hint = any(k in str(col).lower() for k in ["date", "time", "timestamp"])
            if name_hint:
                parsed = pd.to_datetime(df[col], errors="coerce")
                if parsed.notna().mean() >= 0.7:
                    df[col] = parsed
                    converted.append(col)
    return df, converted

def data_quality(df):
    missing = df.isna().sum()
    missing_pct = (missing / max(len(df), 1) * 100).round(2)
    dup_rows = int(df.duplicated().sum())
    report = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Data type": [str(x) for x in df.dtypes],
        "Missing values": [int(missing[c]) for c in df.columns],
        "Missing %": [float(missing_pct[c]) for c in df.columns],
        "Unique values": [int(df[c].nunique(dropna=True)) for c in df.columns],
    })
    return report, dup_rows

def iqr_outliers(df, numeric_cols):
    rows = []
    for col in numeric_cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(s) < 4:
            continue
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        if iqr == 0:
            count = 0
        else:
            count = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
        rows.append({"Column": col, "IQR outlier count": count, "Outlier %": round(count / len(s) * 100, 2)})
    return pd.DataFrame(rows)

def build_insights(df, numeric_cols, categorical_cols, date_cols):
    insights = []
    if df.empty:
        return ["The dataset contains no rows."]
    insights.append(f"The dataset contains **{len(df):,} rows** and **{df.shape[1]:,} columns**.")
    if numeric_cols:
        for col in numeric_cols[:8]:
            s = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(s):
                insights.append(f"**{col}:** mean {s.mean():,.3g}, median {s.median():,.3g}, range {s.min():,.3g} to {s.max():,.3g}.")
    for col in categorical_cols[:5]:
        counts = df[col].astype("string").value_counts(dropna=True)
        if not counts.empty:
            insights.append(f"**{col}:** most frequent category is **{counts.index[0]}** ({int(counts.iloc[0]):,} records).")
    for col in date_cols:
        s = df[col].dropna()
        if len(s):
            insights.append(f"**{col}:** dates span {s.min().date()} to {s.max().date()}.")
    return insights

def markdown_report(df, quality, duplicate_count, numeric_summary, outliers, insights, date_cols):
    lines = [
        "# Autonomous Data Analyst Report",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "## Executive summary",
        f"- Dataset size: {len(df):,} rows × {df.shape[1]:,} columns.",
        f"- Exact duplicate rows: {duplicate_count:,}.",
        f"- Columns with missing values: {int((quality['Missing values'] > 0).sum())}.",
        "",
        "## Key observations",
    ]
    lines.extend([f"- {x.replace('**', '')}" for x in insights])
    lines += ["", "## Data quality", quality.to_markdown(index=False), "",
              "## Numerical summary", numeric_summary.to_markdown() if not numeric_summary.empty else "No numerical columns detected.", "",
              "## IQR outlier scan", outliers.to_markdown(index=False) if not outliers.empty else "Not enough numerical data for outlier analysis.", "",
              "## Limitations", "- Findings are descriptive and based only on the uploaded dataset.",
              "- Correlation does not establish causation.",
              "- Outliers are flagged for review and are not automatically removed."]
    return "\n".join(lines)

uploaded = st.file_uploader("Upload a CSV or Excel dataset", type=["csv", "xlsx", "xls"])

if uploaded:
    try:
        loaded = load_data(uploaded.getvalue(), uploaded.name)
        if isinstance(loaded, dict):
            sheet = st.selectbox("Choose worksheet", list(loaded.keys()))
            raw_df = loaded[sheet]
        else:
            raw_df = loaded

        df = clean_column_names(raw_df)
        df, converted_dates = infer_dates(df)

        st.success(f"Loaded: {uploaded.name}")
        st.subheader("1. Dataset overview")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Rows", f"{len(df):,}")
        c2.metric("Columns", f"{df.shape[1]:,}")
        c3.metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")
        c4.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")

        with st.expander("Preview data", expanded=True):
            st.dataframe(df.head(100), use_container_width=True)

        quality, duplicate_count = data_quality(df)
        numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
        date_cols = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
        categorical_cols = [c for c in df.columns if c not in numeric_cols and c not in date_cols]

        st.subheader("2. Data quality")
        st.dataframe(quality, use_container_width=True)
        st.write(f"Exact duplicate rows: **{duplicate_count:,}**")
        if converted_dates:
            st.info("Automatically recognized date columns: " + ", ".join(converted_dates))

        st.subheader("3. Numerical summary")
        if numeric_cols:
            numeric_summary = df[numeric_cols].describe().T.round(3)
            st.dataframe(numeric_summary, use_container_width=True)
        else:
            numeric_summary = pd.DataFrame()
            st.info("No numerical columns were detected.")

        st.subheader("4. Category analysis")
        if categorical_cols:
            cat_col = st.selectbox("Select a categorical column", categorical_cols)
            cat_counts = df[cat_col].astype("string").fillna("(Missing)").value_counts().head(20).rename_axis(cat_col).reset_index(name="Count")
            fig = px.bar(cat_counts, x=cat_col, y="Count", title=f"Top categories — {cat_col}", text="Count")
            fig.update_layout(xaxis_title=cat_col, yaxis_title="Count")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(cat_counts, use_container_width=True)
        else:
            st.info("No categorical columns were detected.")

        st.subheader("5. Numerical distributions")
        if numeric_cols:
            num_col = st.selectbox("Select a numerical column", numeric_cols, key="hist")
            fig = px.histogram(df, x=num_col, nbins=30, title=f"Distribution — {num_col}")
            st.plotly_chart(fig, use_container_width=True)

            box_col = st.selectbox("Select a column for outlier visualization", numeric_cols, key="box")
            fig = px.box(df, y=box_col, points="outliers", title=f"Box plot — {box_col}")
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("6. Correlation analysis")
        if len(numeric_cols) >= 2:
            corr = df[numeric_cols].corr(numeric_only=True)
            fig = px.imshow(corr, text_auto=".2f", aspect="auto", title="Numerical correlation heatmap", color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
            st.plotly_chart(fig, use_container_width=True)
            with st.expander("View correlation matrix"):
                st.dataframe(corr.round(3), use_container_width=True)
        else:
            st.info("At least two numerical columns are needed for correlation analysis.")

        st.subheader("7. Trend analysis")
        if date_cols and numeric_cols:
            date_col = st.selectbox("Date/time column", date_cols)
            trend_metric = st.selectbox("Metric to trend", numeric_cols)
            trend_df = df[[date_col, trend_metric]].dropna().copy()
            if not trend_df.empty:
                trend_df["Period"] = trend_df[date_col].dt.to_period("M").dt.to_timestamp()
                grouped = trend_df.groupby("Period", as_index=False)[trend_metric].mean()
                fig = px.line(grouped, x="Period", y=trend_metric, markers=True, title=f"Monthly average trend — {trend_metric}")
                st.plotly_chart(fig, use_container_width=True)
                st.dataframe(grouped, use_container_width=True)
        else:
            st.info("Trend analysis requires a recognized date/time column and at least one numerical column.")

        st.subheader("8. Regional / group comparison")
        possible_groups = categorical_cols
        if possible_groups and numeric_cols:
            group_col = st.selectbox("Group by (region/category)", possible_groups, key="group")
            group_metric = st.selectbox("Metric", numeric_cols, key="metric")
            agg = st.selectbox("Aggregation", ["mean", "sum", "median", "count"])
            grouped = df.groupby(group_col, dropna=False)[group_metric].agg(agg).sort_values(ascending=False).head(20).reset_index()
            fig = px.bar(grouped, x=group_col, y=group_metric, title=f"{agg.title()} of {group_metric} by {group_col}")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(grouped, use_container_width=True)

        st.subheader("9. Outlier scan")
        outliers = iqr_outliers(df, numeric_cols)
        if not outliers.empty:
            st.dataframe(outliers, use_container_width=True)
        else:
            st.info("Insufficient numerical data for IQR outlier scan.")

        st.subheader("10. Automatically generated findings")
        insights = build_insights(df, numeric_cols, categorical_cols, date_cols)
        for insight in insights:
            st.markdown(f"- {insight}")

        st.subheader("11. Download outputs")
        report = markdown_report(df, quality, duplicate_count, numeric_summary, outliers, insights, date_cols)
        st.download_button("Download analytical report (Markdown)", report, file_name="data_analyst_report.md", mime="text/markdown")
        st.download_button("Download analyzed dataset (CSV)", df.to_csv(index=False).encode("utf-8"), file_name="dataset_for_analysis.csv", mime="text/csv")
        st.caption("The original dataset is not overwritten. This starter app does not automatically delete outliers or impute missing values.")
    except Exception as e:
        st.error(f"Could not analyze this file: {e}")
        st.info("Check that the file is a valid CSV or Excel workbook and that it is not password-protected.")
else:
    st.info("Upload a dataset to start the automatic analysis.")
    st.markdown("**Supported input:** CSV, XLSX, XLS")
