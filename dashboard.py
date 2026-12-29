
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Fault Detector",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ INDUSTRIAL FAULT DETECTOR")
st.caption("Predictive Maintenance | Simulated ESP32 Sensor Data")

df = pd.read_csv("machine_data_final.csv")

df["Vibration"] = np.sqrt(
    df["X"]**2 +
    df["Y"]**2 +
    (df["Z"] - 9.81)**2
)

mode_names = {
    1: "Healthy",
    2: "Warning",
    3: "Faulty"
}

df["Condition"] = df["Mode"].map(mode_names)

summary = df.groupby("Condition").agg(
    Average_Vibration=("Vibration", "mean"),
    Temperature=("Temperature", "mean")
)

latest_mode = int(df.iloc[-1]["Mode"])
latest_condition = mode_names[latest_mode]

if latest_mode == 1:
    st.success("MACHINE STATUS: HEALTHY")
elif latest_mode == 2:
    st.warning("MACHINE STATUS: WARNING")
else:
    st.error("MACHINE STATUS: FAULTY")

c1, c2, c3 = st.columns(3)

c1.metric("Current Condition", latest_condition)
c2.metric("Average Vibration", round(df["Vibration"].mean(), 3))
c3.metric("Temperature", f'{df.iloc[-1]["Temperature"]:.2f} °C')

st.subheader("Vibration Analysis")

chart_data = df[["Time", "Vibration", "Condition"]].copy()
chart_data["Time"] = chart_data["Time"] / 1000

st.line_chart(
    chart_data,
    x="Time",
    y="Vibration",
    color="Condition"
)

st.subheader("Temperature Analysis")

st.line_chart(df, x="Time", y="Temperature")

st.subheader("Machine Condition Summary")
st.dataframe(summary, use_container_width=True)

st.caption("Note: This demonstration uses simulated sensor readings, not physical machine measurements.")
