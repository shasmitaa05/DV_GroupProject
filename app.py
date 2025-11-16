# ==============================================================
# EV Charging Optimization App – Enhanced Version
# ==============================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# -------------------- Streamlit Config --------------------
st.set_page_config(
    page_title="EV Charging Optimization Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- Load Dataset --------------------
@st.cache_data
def load_data():
    df = pd.read_csv("malaysia_ev_charging_data_clean.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"], dayfirst=True, errors="coerce")
    df["hour"] = df["timestamp"].dt.hour
    df["day"] = df["timestamp"].dt.day_name()
    return df

df = load_data()

# -------------------- Peak/Off-Peak Logic --------------------
PEAK_START, PEAK_END = 19, 22
PEAK_RATE, OFFPEAK_RATE = 0.60, 0.40

def tariff(hour):
    if PEAK_START <= hour <= PEAK_END:
        return PEAK_RATE, "PEAK"
    return OFFPEAK_RATE, "OFF-PEAK"

# -------------------- Sidebar --------------------
st.sidebar.title("⚙️ Navigation")
page = st.sidebar.radio("Select Page", ["Dashboard", "Prediction", "Alerts & What-If Scenario",
                                        "Report Summary", "Charging Planner"])
st.sidebar.markdown("---")
st.sidebar.caption("EV Optimization App © Group Delta")

# -------------------- Custom CSS --------------------
st.markdown("""
<style>
    .stMetric>div>div>div>div {
        background-color: #E2E8F0 !important;
        color: #0F172A !important;
        border-radius: 10px !important;
        padding: 10px !important;
    }
    .block-container {
        padding-top: 1rem;
    }
    h1,h2,h3 {
        color: #0F172A;
        font-family: 'Segoe UI', sans-serif;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# 1️⃣ DASHBOARD
# ==========================================================
if page == "Dashboard":
    st.title("📊 EV Charging Dashboard")
    st.markdown("This dashboard visualizes Malaysia’s EV charging behavior, showing key energy usage patterns, peak hours, and charger preferences.")

    # KPIs
    col1, col2, col3 = st.columns(3)
    peak_hour = df.groupby("hour")["kWh_used"].sum().idxmax()
    avg_cost = df["estimated_cost_RM"].mean()
    top_location = df["location"].value_counts().idxmax()
    col1.metric("⏰ Peak Hour", f"{peak_hour}:00")
    col2.metric("💰 Avg Cost/Session", f"RM {avg_cost:.2f}")
    col3.metric("📍 Top Location", top_location)

    st.markdown("---")

    colA, colB = st.columns(2)

    with colA:
        st.subheader("🔹 Charging Sessions by Hour")
        hourly = df["hour"].value_counts().sort_index()
        fig1, ax1 = plt.subplots(figsize=(5,3))
        ax1.plot(hourly.index, hourly.values, marker="o", color="#E63946")
        ax1.set_xlabel("Hour of Day")
        ax1.set_ylabel("Number of Sessions")
        ax1.set_title("EV Charging Frequency by Hour")
        st.pyplot(fig1)

    with colB:
        st.subheader("🔹 Fast vs Normal Charger Usage")
        charger = df["charger_type"].value_counts()
        fig2, ax2 = plt.subplots(figsize=(5,3))
        sns.barplot(x=charger.index, y=charger.values, palette="Greens", ax=ax2)
        ax2.set_xlabel("Charger Type")
        ax2.set_ylabel("Count")
        ax2.set_title("Charger Type Distribution")
        st.pyplot(fig2)

    st.markdown("---")
    st.subheader("🔹 Average Energy Usage by Day and Hour")
    pivot = df.pivot_table(values="kWh_used", index="day", columns="hour", aggfunc="mean")
    ordered_days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    pivot = pivot.reindex(ordered_days)
    fig3, ax3 = plt.subplots(figsize=(8,3))
    sns.heatmap(pivot, cmap="OrRd", ax=ax3)
    ax3.set_title("Energy Usage Heatmap (kWh)")
    st.pyplot(fig3)

# ==========================================================
# 2️⃣ PREDICTION PAGE
# ==========================================================
elif page == "Prediction":
    st.title("🧠 Smart Charging Recommendation")
    selected_hour = st.slider("Select your intended charging hour (0-23):", 0, 23, 18)
    cost, status = tariff(selected_hour)
    if status == "PEAK":
        st.error(f"⚠️ {selected_hour}:00 is a PEAK hour! Grid load & cost are higher.")
        suggestion = "💡 Try charging between 12AM–5AM for lower tariffs."
    else:
        st.success(f"✅ {selected_hour}:00 is OFF-PEAK. Cost & grid efficiency are better.")
        suggestion = "⚡ Excellent time slot! Continue charging during off-peak hours."
    st.metric(label="Estimated Tariff (RM/kWh)", value=f"{cost:.2f}")
    st.markdown(suggestion)

# ==========================================================
# 3️⃣ ALERTS & WHAT-IF
# ==========================================================
elif page == "Alerts & What-If Scenario":
    st.title("⚠️ Alerts & What-If Scenario")
    st.subheader("🔔 Peak Hour Detection")
    selected_time = st.slider("Select charging start time:", 0, 23, 17)
    cost, status = tariff(selected_time)
    if status == "PEAK":
        st.error(f"⚠️ {selected_time}:00 is PEAK. Avoid to reduce cost.")
    else:
        st.success(f"✅ {selected_time}:00 is OFF-PEAK — cheaper & better for the grid.")
    st.metric("Estimated Cost (RM/kWh)", f"{cost:.2f}")

    st.markdown("---")
    st.subheader("⚙️ What-If Cost Simulator")
    hour = st.slider("Select charging hour:", 0, 23, 10, key="hour_slider")
    kwh = st.number_input("Enter energy to charge (kWh):", 1, 100, 30, key="kwh_input")
    cost, status = tariff(hour)
    total_cost = kwh * cost
    st.metric(label=f"Estimated Cost for {kwh} kWh", value=f"RM {total_cost:.2f}")

    # Cost by hour chart
    hours = np.arange(0, 24)
    costs = [tariff(h)[0] for h in hours]
    fig4, ax4 = plt.subplots(figsize=(7,3))
    ax4.plot(hours, costs, marker="o", color="#FF8C00")
    ax4.axvspan(PEAK_START, PEAK_END, color="red", alpha=0.2, label="Peak Hours")
    ax4.set_xlabel("Hour")
    ax4.set_ylabel("Cost (RM/kWh)")
    ax4.set_title("Cost Across 24 Hours")
    ax4.legend()
    st.pyplot(fig4)

# ==========================================================
# 4️⃣ REPORT SUMMARY
# ==========================================================
elif page == "Report Summary":
    st.title("📘 Report Summary – Insights & Recommendations")
    avg_consumption = df['kWh_used'].mean()
    peak_hour = df.groupby('hour')['kWh_used'].sum().idxmax()
    fast_usage = df[df['charger_type'] == 'Fast Charger']['kWh_used'].sum()
    normal_usage = df[df['charger_type'] == 'Normal Charger']['kWh_used'].sum()
    top_location = df.groupby('location')['kWh_used'].sum().idxmax()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Avg Consumption", f"{avg_consumption:.2f} kWh")
    c2.metric("Peak Hour", f"{peak_hour}:00")
    c3.metric("Fast Charger Usage", f"{fast_usage:.2f} kWh")
    c4.metric("Normal Charger Usage", f"{normal_usage:.2f} kWh")
    c5.metric("Top Location", top_location)

    st.markdown("---")
    st.markdown("### Recommendations")
    st.markdown("""
- Encourage off-peak charging (10 PM – 5 AM)
- Introduce alert & planner systems
- Install fast chargers in non-urban locations
- Incentivize off-peak charging
""")

# ==========================================================
# 5️⃣ CHARGING PLANNER
# ==========================================================
elif page == "Charging Planner":
    st.title("🗓️ Charging Planner & Cost Estimation")
    st.info("💡 Best time to charge: After 10 PM – 5 AM")
    normal_cost = df[df['charger_type']=='Normal Charger']['estimated_cost_RM'].mean()
    fast_cost = df[df['charger_type']=='Fast Charger']['estimated_cost_RM'].mean()
    st.metric("Normal Charger Avg Cost (RM/hr)", f"{normal_cost:.2f}")
    st.metric("Fast Charger Avg Cost (RM/hr)", f"{fast_cost:.2f}")

    # Cost by hour chart for planner
    hours = np.arange(0,24)
    normal_costs = [normal_cost]*24
    fast_costs = [fast_cost]*24
    fig5, ax5 = plt.subplots(figsize=(8,3))
    ax5.plot(hours, normal_costs, label="Normal Charger", color="#2A9D8F", marker='o')
    ax5.plot(hours, fast_costs, label="Fast Charger", color="#E76F51", marker='o')
    ax5.axvspan(PEAK_START, PEAK_END, color='red', alpha=0.2, label='Peak Hours')
    ax5.set_xlabel("Hour of Day")
    ax5.set_ylabel("Cost (RM/hr)")
    ax5.set_title("Average Charging Cost by Hour & Charger Type")
    ax5.legend()
    st.pyplot(fig5)

# -------------------- Footer --------------------
st.markdown("---")
st.caption("Developed by **Group Delta** | EV Charging Optimization Project (2025)")

