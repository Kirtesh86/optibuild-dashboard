import streamlit as st
import pandas as pd
import random

# 1. PAGE SETUP
st.set_page_config(page_title="OptiBuild Dashboard", page_icon="⚡", layout="wide")
st.title("⚡ OptiBuild: Smart Office Energy Optimizer")
st.markdown("Real-time occupancy tracking and automated HVAC load staggering.")

# 2. SIDEBAR CONTROLS (The Inputs)
st.sidebar.header("⚙️ Building Parameters")
num_rooms = st.sidebar.slider("Number of Office Zones", 10, 100, 50)
utility_rate = st.sidebar.number_input("Electricity Rate ($/kWh)", value=0.15, step=0.01)
ai_enabled = st.sidebar.toggle("Activate OptiBuild AI", value=True)

# 3. DATA & LOGIC LAYER
# We use @st.cache_data so the random numbers don't jump every time we click a button
@st.cache_data
def generate_hourly_data():
    hours = [f"{h:02d}:00" for h in range(6, 20)] # 6 AM to 7 PM
    
    # Baseline: Everyone turns on AC at exactly 8:00 AM (Huge Spike)
    baseline_power = [10, 15, 100, 90, 85, 80, 50, 85, 80, 75, 70, 60, 20, 10]
    
    # AI Optimized (Load Staggering): Pre-cools from 7 AM, lowers peak, drops during lunch (12 PM)
    ai_power = [15, 40, 60, 70, 75, 70, 20, 75, 70, 65, 60, 50, 15, 5]
    
    return pd.DataFrame({
        "Time": hours,
        "Baseline (No AI) kW": baseline_power,
        "OptiBuild (AI Active) kW": ai_power
    })

df = generate_hourly_data()

# 4. DASHBOARD MATH (Calculating the savings)
# Scale the base numbers by the number of rooms chosen in the sidebar
df["Baseline (No AI) kW"] = df["Baseline (No AI) kW"] * (num_rooms / 10)
df["OptiBuild (AI Active) kW"] = df["OptiBuild (AI Active) kW"] * (num_rooms / 10)

peak_baseline = df["Baseline (No AI) kW"].max()
peak_ai = df["OptiBuild (AI Active) kW"].max()
peak_savings_kw = peak_baseline - peak_ai
peak_penalty_savings_dollars = peak_savings_kw * 15 # Assuming $15 per kW peak penalty

# 5. PRESENTATION LAYER: TOP METRICS
st.subheader("📊 Live Financial Impact")
col1, col2, col3 = st.columns(3)

if ai_enabled:
    col1.metric(label="Current Status", value="AI Active & Optimized", delta="Normal")
    col2.metric(label="Peak Demand Spike", value=f"{peak_ai:,.0f} kW", delta=f"-{peak_savings_kw:,.0f} kW", delta_color="inverse")
    col3.metric(label="Est. Monthly Peak Savings", value=f"${peak_penalty_savings_dollars:,.2f}", delta="Saved this cycle")
else:
    col1.metric(label="Current Status", value="Manual Mode", delta="-Warning: Inefficient", delta_color="inverse")
    col2.metric(label="Peak Demand Spike", value=f"{peak_baseline:,.0f} kW")
    col3.metric(label="Est. Monthly Peak Savings", value="$0.00")

# 6. PRESENTATION LAYER: CHARTS
st.subheader("📈 Morning Energy Load Curve")
st.markdown("Notice how OptiBuild completely eliminates the 8:00 AM energy spike by pre-cooling rooms and staggering HVAC startups.")

# Set 'Time' as index so Streamlit charts it nicely on the X-axis
chart_data = df.set_index("Time")

if ai_enabled:
    # Show both lines to prove the AI is better
    st.line_chart(chart_data)
else:
    # Only show the bad baseline
    st.line_chart(chart_data[["Baseline (No AI) kW"]])