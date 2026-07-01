# Nifty 100 Financial Intelligence Platform

## What is this project?
A complete financial analytics platform built for 92 companies listed in the Nifty 100 index. The platform takes raw financial data, cleans it, calculates 50+ financial metrics, applies machine learning, and presents everything through an interactive web dashboard.

Think of it as a simplified version of Screener.in built from scratch using Python, SQL, and Streamlit.

---

## Built By
Megha Pokhariya
Data Analytics Intern — Bluestock Fintech Pvt. Ltd.
June 2026

---

## Tech Stack
- Python
- Pandas, NumPy
- SQLite, SQLAlchemy
- Scikit-learn
- Matplotlib, Seaborn, Plotly
- Streamlit
- Jupyter Notebook
- VS Code

---

## Project Structure
nifty100_output/
│
├── app.py                          ← Streamlit dashboard
│
├── supporting datasets/            ← 5 supplementary Excel files
│   ├── sectors.xlsx
│   ├── stock_prices.xlsx
│   ├── market_cap.xlsx
│   ├── financial_ratios.xlsx
│   └── peer_groups.xlsx
│
├── analysis.xlsx                   ← Core data files
├── balancesheet.xlsx
├── cashflow.xlsx
├── companies.xlsx
├── documents.xlsx
├── profitandloss.xlsx
├── prosandcons.xlsx
│
└── output/                         ← Generated outputs
    ├── nifty100.db                 ← Main SQLite database
    ├── screener_output.xlsx        ← 6 preset screener results
    ├── peer_comparison.xlsx        ← Peer group rankings
    ├── final_company_ranking.xlsx  ← Composite scores
    ├── buy_hold_sell_signals.xlsx  ← Investment signals
    ├── zscore_health.xlsx          ← Financial health scores
    └── cluster_labels.xlsx         ← ML clustering results

---

## Notebooks — Run in This Order

01 — 01_foundation.ipynb
Loads all 12 datasets, cleans data, saves to database

02 — 02_ratio_engine.ipynb
Calculates 50+ financial KPIs for all 92 companies

03 — 03_eda_descriptive.ipynb
EDA, visualisations, sector analysis, business insights

04 — 04_screener_peer.ipynb
Stock screener, peer comparison, composite scoring

05 — 05_predictive_analytics.ipynb
Revenue forecasting, Z-Score, clustering, Buy/Hold/Sell

---

## How to Run

Step 1 — Install dependencies
pip install pandas openpyxl sqlalchemy matplotlib seaborn plotly scikit-learn streamlit scipy

Step 2 — Run notebooks in order
Open Jupyter Notebook and run all 5 notebooks from 01 to 05 in order.
Each notebook saves its outputs to the database automatically.

Step 3 — Launch the dashboard
Open VS Code terminal and run:
cd C:\Users\Hp\Desktop\nifty100_output
python -m streamlit run app.py

Step 4 — Open in browser
Dashboard opens automatically at:
http://localhost:8501

---

## Dashboard Pages

Home Overview
Shows 92 company summary, sector charts, ROE distribution across Nifty 100

Company Profile
Search any company by ticker and see 10 year revenue and profit trend

Stock Screener
Filter companies by ROE, ROCE, Debt to Equity, Revenue Growth

Peer Comparison
Compare companies within the same peer group side by side

Trend Analysis
10 year financial trend for any company and any metric

Buy Hold Sell Signals
Investment signals for all 92 companies with score and reasoning

---

## Key Results

Companies Analysed       : 92 Nifty 100 companies
KPIs Computed            : 50+ per company per year
Years of Data            : 10-13 years per company
Total Data Rows          : 87,000+ across 12 datasets
BUY Signals              : 38 companies
HOLD Signals             : 36 companies
SELL Signals             : 18 companies
High Quality Cluster     : 25 companies
High Growth Cluster      : 30 companies
Stable Moderate Cluster  : 36 companies
Avg ROE Nifty 100        : 23%
Debt Free Companies      : 9 out of 92

---

## Top BUY Recommendations from Analysis

1. TRENT   — Score 9/10 — ROE 36.31%, Revenue CAGR 36.31%
2. IRCTC   — Score 9/10 — ROE 34.40%, Revenue CAGR 17.96%
3. LTIM    — Score 9/10 — ROE 22.90%, Revenue CAGR 30.33%
4. INDIGO  — Score 9/10 — Strong growth and cash generation
5. TCS     — Score 8/10 — ROE 50.94%, zero debt

---

## Financial Ratios Computed

Profitability  : ROE, ROCE, ROA, Net Profit Margin, Operating Profit Margin
Leverage       : Debt to Equity, Interest Coverage, Net Debt
Efficiency     : Asset Turnover, Fixed Asset Turnover, Book Value Per Share
Cash Flow      : Free Cash Flow, CFO to PAT, CapEx Intensity, Capital Allocation
Growth         : Revenue CAGR, Profit CAGR, EPS CAGR for 3yr, 5yr, 10yr periods

---

## Machine Learning Applied

1. Revenue Forecasting
   Linear Regression used to forecast next 2 years revenue
   for top 10 companies based on 10 year historical trend

2. Altman Z-Score
   Classic financial distress prediction model applied to all 92 companies
   Classifies companies as Safe Zone, Grey Zone, or Distress Zone

3. KMeans Clustering
   Companies grouped into financial profiles using 7 features
   Profiles: High Quality Compounder, High Growth, Stable Moderate

4. Buy Hold Sell Signal Generator
   Rule based system combining ROE, ROCE, Debt, FCF, and Growth
   Generates BUY, HOLD, or SELL signal for all 92 companies

---

## Data Sources
- NSE India — nseindia.com
- BSE India — bseindia.com
- Company Annual Reports — BSE filings
- Screener.in — reference for data structure

---

## Disclaimer
All data used in this project is sourced from publicly available information from NSE India, BSE India, and company annual reports. This project is for educational and internship purposes only and does not constitute financial advice. Stock market investments are subject to market risks. Please consult a SEBI registered financial advisor before making any investment decisions.