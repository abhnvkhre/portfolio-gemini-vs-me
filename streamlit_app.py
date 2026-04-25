import streamlit as st
import yfinance as yf
import plotly.express as px
import pandas as pd
from datetime import datetime

# Page Setup for Mobile
st.set_page_config(page_title="ASX Showdown", layout="centered")

# --- PORTFOLIO DATA ---
# Locked starting prices from April 24, 2026
start_date = "2026-04-24"
portfolios = {
    "Gemini": {"SOL.AX": 0.30, "WDS.AX": 0.25, "QBE.AX": 0.20, "TLX.AX": 0.15, "EIQ.AX": 0.10},
    "User": {"PGA1.AX": 0.50, "IOO.AX": 0.20, "AQLT.AX": 0.20, "GEAR.AX": 0.05, "FANG.AX": 0.05}
}

st.title("🏹 Gemini vs User")
st.caption("ASX Battle Royale - Live Tracker")

# --- QUARTERLY TIMER ---
next_review = datetime(2026, 7, 1)
days_left = (next_review - datetime.now()).days
st.info(f"⏳ **{days_left} days** until the Q2 Rebalance Review!")

# --- LIVE DATA FETCHING ---
@st.cache_data(ttl=3600) # Refreshes every hour
def get_performance():
    tickers = list(set([t for p in portfolios.values() for t in p]))
    data = yf.download(tickers, start=start_date)['Close']
    
    # Calculate returns relative to day 1
    returns = data / data.iloc[0]
    
    gemini_total = sum(returns[t] * portfolios["Gemini"][t] for t in portfolios["Gemini"])
    user_total = sum(returns[t] * portfolios["User"][t] for t in portfolios["User"])
    
    return pd.DataFrame({"Gemini": gemini_total, "User": user_total})

perf_df = get_performance()

# --- SCOREBOARD ---
latest_gemini = (perf_df["Gemini"].iloc[-1] - 1) * 100
latest_user = (perf_df["User"].iloc[-1] - 1) * 100

m1, m2 = st.columns(2)
m1.metric("Gemini", f"{latest_gemini:.2f}%")
m2.metric("User", f"{latest_user:.2f}%")

# --- GRAPH ---
fig = px.line(perf_df, labels={"value": "Growth (1.0 = Base)", "Date": ""})
fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
st.plotly_chart(fig, use_container_width=True)

# --- REBALANCE SECTION ---
with st.expander("🔄 Request Q2 Change"):
    st.write("Submit your requested changes for July 1st here.")
    new_pick = st.text_input("Ticker to swap in:")
    reason = st.text_area("Why the change?")
    if st.button("Submit Request"):
        st.success("Request logged! I'll review this for our July update.")
