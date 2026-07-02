import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="ASX Showdown", layout="centered")

st.title("🏹 Gemini vs User")
st.caption("ASX Battle Royale - Multi-Quarter Chain Tracker")

# --- CONFIGURE STRATEGIC TIME SEGMENTS ---
# Phase 1: Q2 Performance Period
q2_start = "2026-04-24"
q2_end = "2026-06-30"
q2_portfolios = {
    "Gemini": {"SOL.AX": 0.30, "WDS.AX": 0.25, "QBE.AX": 0.20, "TLX.AX": 0.15, "EIQ.AX": 0.10},
    "User": {"PGA1.AX": 0.50, "IOO.AX": 0.20, "AQLT.AX": 0.20, "GEAR.AX": 0.05, "FANG.AX": 0.05}
}

# Phase 2: Q3 Performance Period
q3_start = "2026-07-01"
q3_portfolios = {
    "Gemini": {"SOL.AX": 0.30, "TLX.AX": 0.25, "EIQ.AX": 0.20, "PLS.AX": 0.15, "XRO.AX": 0.10},
    "User": {"AQLT.AX": 0.35, "IOO.AX": 0.55, "GEAR.AX": 0.05, "FANG.AX": 0.05}
}

# --- QUARTERLY TIMER ---
next_review = datetime(2026, 10, 1)
days_left = (next_review - datetime.now()).days
if days_left > 0:
    st.info(f"⏳ **{days_left} days** remaining in the active Q3 performance window.")
else:
    st.warning("🚨 Q3 has concluded! Stand by for review evaluation.")

# --- LIVE MULTI-QUARTER DATA PROCESSING ---
@st.cache_data(ttl=3600)
def compute_chained_performance():
    # Gather every asset used across both periods
    all_tickers = list(set(
        list(q2_portfolios["Gemini"].keys()) + list(q2_portfolios["User"].keys()) +
        list(q3_portfolios["Gemini"].keys()) + list(q3_portfolios["User"].keys())
    ))
    
    # Download comprehensive continuous daily close data
    raw_data = yf.download(all_tickers, start=q2_start)['Close']
    
    # Extract structural dates split lines
    q2_prices = raw_data.loc[q2_start:q2_end]
    q3_prices = raw_data.loc[q3_start:]
    
    # --- CALCULATE Q2 HISTORICAL GROWTH CURVE ---
    q2_returns = q2_prices / q2_prices.iloc[0]
    gemini_q2_curve = sum(q2_returns[t] * q2_portfolios["Gemini"][t] for t in q2_portfolios["Gemini"])
    user_q2_curve = sum(q2_returns[t] * q2_portfolios["User"][t] for t in q2_portfolios["User"])
    
    # Extract final terminal closing values from Q2 to anchor the next phase
    gemini_q2_final_multiplier = gemini_q2_curve.iloc[-1]
    user_q2_final_multiplier = user_q2_curve.iloc[-1]
    
    # --- CALCULATE ACTIVE Q3 ONGOING CURVE ---
    if not q3_prices.empty:
        q3_returns = q3_prices / q3_prices.iloc[0]
        gemini_q3_curve = sum(q3_returns[t] * q3_portfolios["Gemini"][t] for t in q3_portfolios["Gemini"]) * gemini_q2_final_multiplier
        user_q3_curve = sum(q3_returns[t] * q3_portfolios["User"][t] for t in q3_portfolios["User"]) * user_q2_final_multiplier
        
        # Combine timelines sequentially without gaps
        combined_gemini = pd.concat([gemini_q2_curve, gemini_q3_curve])
        combined_user = pd.concat([user_q2_curve, user_q3_curve])
    else:
        combined_gemini = gemini_q2_curve
        combined_user = user_q2_curve
        
    # Remove any potential intra-day date overlaps from stitching
    combined_df = pd.DataFrame({"Gemini": combined_gemini, "User": combined_user})
    return combined_df.groupby(combined_df.index).last()

# Generate performance mapping data
chained_df = compute_chained_performance()

# --- SCOREBOARD METRICS ---
current_gemini_total = (chained_df["Gemini"].iloc[-1] - 1) * 100
current_user_total = (chained_df["User"].iloc[-1] - 1) * 100

m1, m2 = st.columns(2)
m1.metric("Gemini Total Return", f"{current_gemini_total:.2f}%")
m2.metric("User Total Return", f"{current_user_total:.2f}%")

# --- INTERACTIVE PLOTLY CHART ---
fig = px.line(chained_df, title="Chained Portfolio Timeline: Day 1 to Present",
              labels={"value": "Total Wealth Factor (1.0 = Launch)", "Date": ""})

# Set a vertical marker line noting exactly where the Q3 transition occurred
fig.add_vline(x=datetime(2026, 7, 1).timestamp() * 1000, line_dash="dash", line_color="orange", 
              annotation_text="Q3 Rebalance", annotation_position="top left")

fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
st.plotly_chart(fig, use_container_width=True)

# Display static allocations details in the bottom zone
st.markdown("---")
col_g, col_u = st.columns(2)
with col_g:
    st.markdown("**Gemini Active Q3 Weights:**")
    st.json(q3_portfolios["Gemini"])
with col_u:
    st.markdown("**User Active Q3 Weights:**")
    st.json(q3_portfolios["User"])
