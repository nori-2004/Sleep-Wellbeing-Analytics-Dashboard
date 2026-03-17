# 🌙 git remote add origin https://github.com/nori-2004/Sleep-Wellbeing-Analytics-Dashboard.git

An interactive dashboard analyzing the relationship between mobile screen time, sleep quality, and stress levels across 15,000 participants.

Built with **Streamlit**, **Plotly**, and **pandas** — demonstrating ETL pipeline design, interactive data visualization, and exploratory data analysis.

## Features

- **ETL pipeline** — schema validation, deduplication, outlier clipping, feature engineering (sleep categories, age groups)
- **Interactive sidebar filters** — filter by gender, occupation, age range, and stress level in real time
- **KPI metrics** — live-updating summary statistics
- **5 visualizations:**
  - Avg stress level by occupation (horizontal bar)
  - Sleep duration distribution (donut chart)
  - Screen time vs sleep quality scatter (with activity & stress encoding)
  - Phone use before sleep vs stress (with OLS trendline)
  - Stress heatmap by occupation × age group

## Setup

```bash
# Clone and navigate to project
git clone <your-repo-url>
cd dashboard

# Install dependencies
pip install -r requirements.txt

# Add dataset
# Place sleep_mobile_stress_dataset_15000.csv in the same directory as app.py

# Run
streamlit run app.py
```

## Dataset

[Sleep, Mobile Usage & Stress Dataset](https://www.kaggle.com/) — 15,000 participants, 13 variables including sleep duration, sleep quality, screen time, stress level, caffeine intake, and physical activity.

## Stack

| Tool | Purpose |
|---|---|
| `pandas` | ETL — loading, cleaning, feature engineering |
| `plotly` | Interactive charts |
| `streamlit` | Dashboard framework & UI |
| `statsmodels` | OLS trendline in scatter plot |
