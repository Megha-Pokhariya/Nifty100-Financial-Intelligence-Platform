import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# ── Page Config ──────────────────────────────────────────
st.set_page_config(
    page_title="Nifty 100 Financial Intelligence Platform",
    page_icon="📈",
    layout="wide"
)

# ── Connect to Database ───────────────────────────────────
OUTPUT = Path(__file__).parent / "output"
engine = create_engine(f"sqlite:///{OUTPUT}/nifty100.db")

@st.cache_data
def load_data():
    df_ratios    = pd.read_sql("SELECT * FROM computed_ratios", engine)
    df_cagr      = pd.read_sql("SELECT * FROM cagr_metrics", engine)
    df_sectors   = pd.read_sql("SELECT * FROM sectors", engine)
    df_companies = pd.read_sql("SELECT * FROM companies", engine)
    df_market    = pd.read_sql("SELECT * FROM market_cap", engine)
    df_pl        = pd.read_sql("SELECT * FROM profitandloss", engine)

    # Get latest year per company
    df_latest = df_ratios.sort_values('year').groupby('company_id').last().reset_index()

    # Convert to numeric
    ratio_cols = ['roe','roce','roa','net_profit_margin','operating_profit_margin',
                  'debt_to_equity','interest_coverage','asset_turnover',
                  'free_cash_flow','cfo_to_pat','capex_intensity']
    for col in ratio_cols:
        df_latest[col] = pd.to_numeric(df_latest[col], errors='coerce')

    # Merge sector and company info
    df_latest = pd.merge(df_latest,
                         df_sectors[['company_id','broad_sector','sub_sector']],
                         on='company_id', how='left')
    df_latest = pd.merge(df_latest,
                         df_companies[['id','company_name']].rename(columns={'id':'company_id'}),
                         on='company_id', how='left')
    df_latest = pd.merge(df_latest, df_cagr, on='company_id', how='left')

    return df_latest, df_pl, df_companies, df_sectors, df_market

df_latest, df_pl, df_companies, df_sectors, df_market = load_data()

# ── Sidebar Navigation ────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/stocks.png", width=80)
st.sidebar.title("Nifty 100 Platform")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate to:",
    ["🏠 Home Overview",
     "🏢 Company Profile",
     "🔍 Stock Screener",
     "👥 Peer Comparison",
     "📈 Trend Analysis",
     "🎯 Buy/Hold/Sell Signals"]
)

# ════════════════════════════════════════════════════════
# PAGE 1 — HOME OVERVIEW
# ════════════════════════════════════════════════════════
if page == "🏠 Home Overview":
    st.title("📊 Nifty 100 Financial Intelligence Platform")
    st.markdown("Complete financial analysis of 92 Nifty 100 companies")
    st.markdown("---")

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Companies",    "92")
    col2.metric("Avg ROE",            f"{df_latest['roe'].clip(0,100).mean():.1f}%")
    col3.metric("Debt Free Companies",f"{(df_latest['debt_to_equity']==0).sum()}")
    col4.metric("Sectors Covered",    f"{df_latest['broad_sector'].nunique()}")

    st.markdown("---")

    # Companies by Sector
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Companies by Sector")
        sector_count = df_latest['broad_sector'].value_counts().reset_index()
        sector_count.columns = ['Sector','Count']
        fig = px.bar(sector_count, x='Count', y='Sector',
                     orientation='h', color='Count',
                     color_continuous_scale='Blues')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Average ROE by Sector")
        sector_roe = df_latest.groupby('broad_sector')['roe']\
                               .apply(lambda x: x.clip(0,100).mean())\
                               .reset_index()
        sector_roe.columns = ['Sector','Avg ROE']
        sector_roe = sector_roe.sort_values('Avg ROE', ascending=False)
        fig2 = px.bar(sector_roe, x='Avg ROE', y='Sector',
                      orientation='h', color='Avg ROE',
                      color_continuous_scale='Greens')
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)

    # ROE Distribution
    st.subheader("ROE Distribution Across Nifty 100")
    roe_clean = df_latest[df_latest['roe'].between(0,100)]['roe']
    fig3 = px.histogram(roe_clean, nbins=20,
                        labels={'value':'ROE (%)'},
                        color_discrete_sequence=['steelblue'])
    fig3.add_vline(x=15, line_dash="dash", line_color="red",
                   annotation_text="Good: 15%")
    fig3.add_vline(x=roe_clean.mean(), line_dash="dash", line_color="green",
                   annotation_text=f"Avg: {roe_clean.mean():.1f}%")
    st.plotly_chart(fig3, use_container_width=True)

# ════════════════════════════════════════════════════════
# PAGE 2 — COMPANY PROFILE
# ════════════════════════════════════════════════════════
elif page == "🏢 Company Profile":
    st.title("🏢 Company Profile")
    st.markdown("---")

    # Search box
    company_list = sorted(df_latest['company_id'].unique().tolist())
    selected = st.selectbox("Search Company by Ticker:", company_list)

    company_data = df_latest[df_latest['company_id'] == selected].iloc[0]

    # Company Info
    st.subheader(f"{company_data.get('company_name', selected)}")
    st.caption(f"Sector: {company_data['broad_sector']} | Sub-sector: {company_data['sub_sector']}")
    st.markdown("---")

    # KPI tiles
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("ROE",          f"{company_data['roe']:.1f}%"  if pd.notna(company_data['roe'])  else "N/A")
    col2.metric("ROCE",         f"{company_data['roce']:.1f}%" if pd.notna(company_data['roce']) else "N/A")
    col3.metric("Net Margin",   f"{company_data['net_profit_margin']:.1f}%" if pd.notna(company_data['net_profit_margin']) else "N/A")
    col4.metric("D/E Ratio",    f"{company_data['debt_to_equity']:.2f}" if pd.notna(company_data['debt_to_equity']) else "N/A")
    col5.metric("Rev CAGR 5yr", f"{company_data['revenue_cagr_5yr']:.1f}%" if pd.notna(company_data['revenue_cagr_5yr']) else "N/A")

    st.markdown("---")

    # Revenue and Profit trend
    col1, col2 = st.columns(2)

    company_pl = df_pl[df_pl['company_id'] == selected].sort_values('year')
    company_pl['sales']      = pd.to_numeric(company_pl['sales'],      errors='coerce')
    company_pl['net_profit'] = pd.to_numeric(company_pl['net_profit'], errors='coerce')

    with col1:
        st.subheader("Revenue Trend (10 Years)")
        fig = px.bar(company_pl, x='year', y='sales',
                     labels={'sales':'Revenue (Cr)', 'year':'Year'},
                     color_discrete_sequence=['steelblue'])
        fig.update_layout(xaxis_tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Net Profit Trend (10 Years)")
        fig2 = px.bar(company_pl, x='year', y='net_profit',
                      labels={'net_profit':'Net Profit (Cr)', 'year':'Year'},
                      color_discrete_sequence=['green'])
        fig2.update_layout(xaxis_tickangle=45)
        st.plotly_chart(fig2, use_container_width=True)

    # CAGR Summary
    st.subheader("Growth Summary")
    cagr_cols = ['revenue_cagr_3yr','revenue_cagr_5yr','revenue_cagr_10yr',
                 'profit_cagr_3yr','profit_cagr_5yr','profit_cagr_10yr']
    cagr_data = {col: company_data.get(col, None) for col in cagr_cols}
    df_cagr_display = pd.DataFrame([cagr_data]).T.reset_index()
    df_cagr_display.columns = ['Metric', 'Value']
    df_cagr_display['Value'] = df_cagr_display['Value'].apply(
        lambda x: f"{x:.1f}%" if pd.notna(x) else "N/A"
    )
    st.dataframe(df_cagr_display, use_container_width=True)

# ════════════════════════════════════════════════════════
# PAGE 3 — STOCK SCREENER
# ════════════════════════════════════════════════════════
elif page == "🔍 Stock Screener":
    st.title("🔍 Stock Screener")
    st.markdown("Filter companies based on financial criteria")
    st.markdown("---")

    # Preset screens
    st.subheader("Quick Presets")
    preset = st.selectbox("Choose a preset screen:", [
        "Custom",
        "Quality Compounders — ROE>15, D/E<1, Positive FCF",
        "Debt Free Companies — Zero Debt",
        "High Growth — Revenue CAGR > 15%",
        "High Margin — Net Profit Margin > 15%",
        "Conservative — Low Debt, Decent Returns",
    ])

    st.markdown("---")
    st.subheader("Custom Filters")

    col1, col2, col3 = st.columns(3)
    with col1:
        min_roe  = st.slider("Minimum ROE (%)",   0, 50, 0)
        max_de   = st.slider("Maximum D/E Ratio", 0.0, 10.0, 10.0)
    with col2:
        min_roce = st.slider("Minimum ROCE (%)",  0, 50, 0)
        min_npm  = st.slider("Minimum Net Margin (%)", 0, 40, 0)
    with col3:
        min_rev_cagr = st.slider("Min Revenue CAGR 5yr (%)", 0, 40, 0)
        sector_filter = st.selectbox("Sector", ["All"] + sorted(df_latest['broad_sector'].dropna().unique().tolist()))

    # Apply filters
    result = df_latest.copy()

    # Apply preset
    if preset == "Quality Compounders — ROE>15, D/E<1, Positive FCF":
        result = result[(result['roe'] >= 15) &
                        (result['debt_to_equity'] <= 1) &
                        (result['free_cash_flow'] > 0)]
    elif preset == "Debt Free Companies — Zero Debt":
        result = result[result['debt_to_equity'] == 0]
    elif preset == "High Growth — Revenue CAGR > 15%":
        result = result[result['revenue_cagr_5yr'] >= 15]
    elif preset == "High Margin — Net Profit Margin > 15%":
        result = result[result['net_profit_margin'] >= 15]
    elif preset == "Conservative — Low Debt, Decent Returns":
        result = result[(result['debt_to_equity'] <= 0.5) &
                        (result['roe'] >= 10)]
    else:
        # Custom filters
        result = result[result['roe']  >= min_roe]
        result = result[result['roce'] >= min_roce]
        result = result[result['debt_to_equity'] <= max_de]
        result = result[result['net_profit_margin'] >= min_npm]
        result = result[result['revenue_cagr_5yr'] >= min_rev_cagr]
        if sector_filter != "All":
            result = result[result['broad_sector'] == sector_filter]

    st.markdown(f"**{len(result)} companies found**")

    display_cols = ['company_id','company_name','broad_sector',
                    'roe','roce','net_profit_margin',
                    'debt_to_equity','free_cash_flow','revenue_cagr_5yr']
    st.dataframe(result[display_cols].round(2).reset_index(drop=True),
                 use_container_width=True)

    # Download button
    csv = result[display_cols].to_csv(index=False)
    st.download_button("Download Results as CSV", csv,
                       "screener_results.csv", "text/csv")

# ════════════════════════════════════════════════════════
# PAGE 4 — PEER COMPARISON
# ════════════════════════════════════════════════════════
elif page == "👥 Peer Comparison":
    st.title("👥 Peer Comparison")
    st.markdown("Compare companies within the same peer group")
    st.markdown("---")

    df_peers = pd.read_sql("SELECT * FROM peer_groups", engine)

    peer_group = st.selectbox("Select Peer Group:",
                              sorted(df_peers['peer_group_name'].unique()))

    peer_companies = df_peers[df_peers['peer_group_name'] == peer_group]['company_id'].tolist()
    peer_data = df_latest[df_latest['company_id'].isin(peer_companies)].copy()

    metrics = ['roe','roce','net_profit_margin','debt_to_equity',
               'revenue_cagr_5yr','profit_cagr_5yr']
    for col in metrics:
        peer_data[col] = pd.to_numeric(peer_data[col], errors='coerce')

    st.subheader(f"Companies in {peer_group}")
    st.dataframe(peer_data[['company_id','roe','roce','net_profit_margin',
                              'debt_to_equity','revenue_cagr_5yr','profit_cagr_5yr']]\
                 .round(2).reset_index(drop=True),
                 use_container_width=True)

    # Bar chart comparison
    st.subheader("ROE Comparison")
    fig = px.bar(peer_data.sort_values('roe', ascending=False),
                 x='company_id', y='roe',
                 color='company_id',
                 labels={'roe':'ROE (%)','company_id':'Company'})
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("ROCE Comparison")
    fig2 = px.bar(peer_data.sort_values('roce', ascending=False),
                  x='company_id', y='roce',
                  color='company_id',
                  labels={'roce':'ROCE (%)','company_id':'Company'})
    st.plotly_chart(fig2, use_container_width=True)

# ════════════════════════════════════════════════════════
# PAGE 5 — TREND ANALYSIS
# ════════════════════════════════════════════════════════
elif page == "📈 Trend Analysis":
    st.title("📈 Trend Analysis")
    st.markdown("10 year financial trend for any company")
    st.markdown("---")

    company_list = sorted(df_latest['company_id'].unique().tolist())
    selected     = st.selectbox("Select Company:", company_list)
    metric       = st.selectbox("Select Metric:", [
        "sales", "net_profit", "operating_profit", "eps"
    ])

    company_trend = df_pl[df_pl['company_id'] == selected].sort_values('year')
    company_trend[metric] = pd.to_numeric(company_trend[metric], errors='coerce')

    fig = px.line(company_trend, x='year', y=metric,
                  markers=True,
                  title=f"{selected} — {metric.replace('_',' ').title()} Trend",
                  labels={metric: f"{metric} (Cr)", 'year':'Year'})
    fig.update_traces(line_color='steelblue', line_width=2)
    fig.update_layout(xaxis_tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

    # YoY Growth
    company_trend['yoy_growth'] = company_trend[metric].pct_change() * 100
    st.subheader("Year on Year Growth (%)")
    fig2 = px.bar(company_trend, x='year', y='yoy_growth',
                  color='yoy_growth',
                  color_continuous_scale='RdYlGn',
                  labels={'yoy_growth':'YoY Growth (%)','year':'Year'})
    fig2.update_layout(xaxis_tickangle=45)
    st.plotly_chart(fig2, use_container_width=True)

# ════════════════════════════════════════════════════════
# PAGE 6 — BUY/HOLD/SELL SIGNALS
# ════════════════════════════════════════════════════════
elif page == "🎯 Buy/Hold/Sell Signals":
    st.title("🎯 Buy / Hold / Sell Signals")
    st.markdown("Rule based investment signals for all 92 companies")
    st.markdown("---")

    def generate_signal(row):
        score = 0
        reasons = []
        if pd.notna(row['roe']) and row['roe'] > 15:
            score += 2
            reasons.append("ROE > 15%")
        elif pd.notna(row['roe']) and row['roe'] > 10:
            score += 1
        if pd.notna(row['revenue_cagr_5yr']) and row['revenue_cagr_5yr'] > 15:
            score += 2
            reasons.append("Strong Revenue Growth")
        elif pd.notna(row['revenue_cagr_5yr']) and row['revenue_cagr_5yr'] > 8:
            score += 1
        if pd.notna(row['debt_to_equity']) and row['debt_to_equity'] < 0.5:
            score += 2
            reasons.append("Low Debt")
        elif pd.notna(row['debt_to_equity']) and row['debt_to_equity'] < 1:
            score += 1
        if pd.notna(row['free_cash_flow']) and row['free_cash_flow'] > 0:
            score += 1
            reasons.append("Positive FCF")
        if pd.notna(row['roce']) and row['roce'] > 20:
            score += 2
            reasons.append("ROCE > 20%")
        elif pd.notna(row['roce']) and row['roce'] > 12:
            score += 1
        signal = 'BUY' if score >= 7 else 'HOLD' if score >= 4 else 'SELL'
        return pd.Series({'signal': signal, 'score': score,
                          'reasons': ', '.join(reasons) if reasons else 'Weak fundamentals'})

    signals = df_latest.apply(generate_signal, axis=1)
    df_signals = pd.concat([
        df_latest[['company_id','broad_sector','roe','roce',
                   'debt_to_equity','revenue_cagr_5yr']],
        signals
    ], axis=1)

    # Summary
    col1, col2, col3 = st.columns(3)
    buy_count  = (df_signals['signal'] == 'BUY').sum()
    hold_count = (df_signals['signal'] == 'HOLD').sum()
    sell_count = (df_signals['signal'] == 'SELL').sum()
    col1.metric("🟢 BUY",  buy_count)
    col2.metric("🟡 HOLD", hold_count)
    col3.metric("🔴 SELL", sell_count)

    st.markdown("---")

    # Filter by signal
    signal_filter = st.radio("Filter by Signal:", ["ALL","BUY","HOLD","SELL"],
                             horizontal=True)
    if signal_filter != "ALL":
        df_signals = df_signals[df_signals['signal'] == signal_filter]

    # Color code
    def color_signal(val):
        if val == 'BUY':
            return 'background-color: #90EE90'
        elif val == 'SELL':
            return 'background-color: #FFB6C1'
        else:
            return 'background-color: #FFE4B5'

    st.dataframe(
        df_signals[['company_id','broad_sector','signal','score',
                    'roe','roce','debt_to_equity','revenue_cagr_5yr','reasons']]\
        .sort_values('score', ascending=False)\
        .reset_index(drop=True),
        use_container_width=True
    )

    # Pie chart
    signal_counts = df_signals['signal'].value_counts().reset_index()
    signal_counts.columns = ['Signal','Count']
    fig = px.pie(signal_counts, values='Count', names='Signal',
                 color='Signal',
                 color_discrete_map={'BUY':'green','HOLD':'orange','SELL':'red'})
    st.plotly_chart(fig, use_container_width=True)

# ── Footer ────────────────────────────────────────────────
st.markdown("---")
st.markdown("**Nifty 100 Financial Intelligence Platform** | Built with Python & Streamlit | Data: NSE India")