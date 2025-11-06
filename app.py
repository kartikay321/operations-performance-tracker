
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(layout="wide", page_title="Operations Performance Tracker", page_icon="📊")

# Load data
@st.cache_data
def load_data():
    sales = pd.read_csv("sales_data.csv", parse_dates=["date"])
    finance = pd.read_csv("finance_data.csv")
    support = pd.read_csv("support_tickets.csv", parse_dates=["date"])
    return sales, finance, support

sales, finance, support = load_data()

# Top bar style
st.markdown("<h1 style='text-align:center;'>Operations Performance Tracker</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:gray;'>Power BI–style dashboard built with Streamlit — Sales, Finance & Support</p>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar filters
st.sidebar.header("Filters")
teams = sorted(sales['team'].unique().tolist())
selected_teams = st.sidebar.multiselect("Teams", teams, default=teams)
regions = sorted(sales['region'].unique().tolist())
selected_regions = st.sidebar.multiselect("Regions", regions, default=regions)
date_min = sales['date'].min().date()
date_max = sales['date'].max().date()
start_date, end_date = st.sidebar.date_input("Date range", value=[date_min, date_max], min_value=date_min, max_value=date_max)

# Filter datasets
sales_f = sales[(sales['team'].isin(selected_teams)) & (sales['region'].isin(selected_regions)) & (sales['date']>=pd.to_datetime(start_date)) & (sales['date']<=pd.to_datetime(end_date))]
support_f = support[(support['team'].isin(selected_teams)) & (support['date']>=pd.to_datetime(start_date)) & (support['date']<=pd.to_datetime(end_date))]
finance_f = finance[finance['team'].isin(selected_teams)]

# KPI cards
col1, col2, col3, col4 = st.columns(4)
total_revenue = sales_f['revenue'].sum()
month_revenue = sales_f.resample("M", on="date")['revenue'].sum().reset_index().iloc[-1]['revenue'] if not sales_f.empty else 0
avg_deals = round(sales_f['deals_closed'].mean(),2) if not sales_f.empty else 0
avg_satisfaction = round(support_f['satisfaction_score'].mean(),2) if not support_f.empty else 0

col1.metric("Total Revenue", f"₹{int(total_revenue):,}")
col2.metric("Latest Month Revenue", f"₹{int(month_revenue):,}")
col3.metric("Avg Deals/Day", f"{avg_deals}")
col4.metric("Avg Satisfaction", f"{avg_satisfaction} / 5")

st.markdown("### Sales Overview")

# Sales visuals
left, right = st.columns([2,1])
with left:
    st.subheader("Revenue vs Target (by Team)")
    pivot = sales_f.groupby(['team']).agg(total_revenue=('revenue','sum'), total_target=('target','sum')).reset_index()
    pivot['achievement_pct'] = round(pivot['total_revenue']/pivot['total_target']*100,2)
    fig, ax = plt.subplots(figsize=(9,4))
    ax.bar(pivot['team'], pivot['total_revenue'], label='Revenue')
    ax.plot(pivot['team'], pivot['total_target'], marker='o', linestyle='--', label='Target')
    ax.set_ylabel("Amount (₹)")
    ax.set_title("Revenue vs Target by Team")
    ax.legend()
    st.pyplot(fig)
    st.dataframe(pivot.style.format({"total_revenue": "{:,.0f}", "total_target": "{:,.0f}", "achievement_pct":"{:.2f}%"}))

with right:
    st.subheader("Revenue Trend (Monthly)")
    monthly = sales_f.resample("M", on="date").agg({"revenue":"sum"}).reset_index()
    fig2, ax2 = plt.subplots(figsize=(4,3))
    ax2.plot(monthly['date'], monthly['revenue'], marker='o')
    ax2.set_title("Monthly Revenue")
    st.pyplot(fig2)
    st.markdown("**Top Teams by Revenue**")
    top = pivot.sort_values('total_revenue', ascending=False).head(3)
    st.table(top[['team','total_revenue','achievement_pct']].rename(columns={'total_revenue':'Revenue','achievement_pct':'Achievement %'}))

st.markdown("---")
st.subheader("Support Performance")

# Support visuals
s_agg = support_f.groupby('team').agg(tickets_received=('tickets_received','sum'), tickets_resolved=('tickets_resolved','sum'), avg_response=('avg_response_time','mean'), sat=('satisfaction_score','mean')).reset_index()
fig3, ax3 = plt.subplots(figsize=(8,3))
ax3.bar(s_agg['team'], s_agg['tickets_received'], label='Received')
ax3.bar(s_agg['team'], s_agg['tickets_resolved'], label='Resolved', alpha=0.7)
ax3.set_title("Tickets Received vs Resolved (by Team)")
ax3.legend()
st.pyplot(fig3)
st.dataframe(s_agg.style.format({"avg_response":"{:.2f}", "sat":"{:.2f}"}))

st.markdown("---")
st.subheader("Finance Overview")

# Finance visuals
fin_agg = finance_f.groupby('team').agg(expenses=('expenses','sum'), other_costs=('other_costs','sum')).reset_index()
fig4, ax4 = plt.subplots(figsize=(9,3))
ax4.bar(fin_agg['team'], fin_agg['expenses'], label='Expenses')
ax4.bar(fin_agg['team'], fin_agg['other_costs'], bottom=fin_agg['expenses'], label='Other Costs')
ax4.set_title("Expense Breakdown (by Team)")
ax4.legend()
st.pyplot(fig4)
st.dataframe(fin_agg.style.format({"expenses":"{:,.0f}", "other_costs":"{:,.0f}"}))

st.markdown("---")
st.subheader("Actionable Insights & Recommendations")
st.markdown("""
- Teams with low achievement % should be prioritized for coaching and pipeline support.
- Monitor support response time for Team Gamma — consider adding headcount or automation.
- Investigate unusually high expenses in a team month-by-month and align budgets.
- Next steps: automate data ingestion (SQL / ETL), add alerts and predictive forecasting.
""")

st.markdown("---")
st.header("Export & Raw Data")
colx, coly, colz = st.columns(3)
with colx:
    st.download_button("Download sales_data.csv", sales_f.to_csv(index=False).encode('utf-8'), file_name="sales_data_filtered.csv", mime="text/csv")
with coly:
    st.download_button("Download support_tickets.csv", support_f.to_csv(index=False).encode('utf-8'), file_name="support_tickets_filtered.csv", mime="text/csv")
with colz:
    st.download_button("Download finance_data.csv", finance_f.to_csv(index=False).encode('utf-8'), file_name="finance_data_filtered.csv", mime="text/csv")

st.markdown("<p style='color:gray;font-size:12px;'>Built with Streamlit • Designed to resemble a Power BI-style executive dashboard.</p>", unsafe_allow_html=True)
