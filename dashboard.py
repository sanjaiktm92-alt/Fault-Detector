
from streamlit_autorefresh import st_autorefresh
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Fault Detector",
    page_icon="⚙️",
    layout="wide"
)

# Prototype detection thresholds
WARNING_LIMIT = 0.20
FAULT_LIMIT = 0.70

st.title("⚙️ INDUSTRIAL FAULT DETECTION SYSTEM")

st.markdown("""
### Predictive Maintenance Dashboard
Monitor machine vibration, temperature and operating condition.

**System:** ESP32 Simulation | **Monitoring:** Automated | **Analysis:** Python
""")

st.divider()

# Load sensor data
df = pd.read_csv("machine_data_final.csv")

# Calculate vibration magnitude
df["Vibration"] = np.sqrt(
    df["X"]**2 +
    df["Y"]**2 +
    (df["Z"] - 9.81)**2
)

# Detect condition from calculated vibration
def detect_condition(value):
    if value >= FAULT_LIMIT:
        return "Faulty"
    elif value >= WARNING_LIMIT:
        return "Warning"
    return "Healthy"

df["Condition"] = df["Vibration"].apply(detect_condition)

refresh_count = st_autorefresh(
    interval=1000,
    limit=None,
    key="machine_refresh"
)

# Replay one sensor reading every second
# Replay 10 sensor readings every second
current_index = (refresh_count * 10) % len(df)

visible_data = df.iloc[:current_index + 1]

latest = df.iloc[current_index]
status = latest["Condition"]
# Machine Health Score
if status == "Healthy":
    health_score = 100
elif status == "Warning":
    health_score = 60
else:
    health_score = 20

st.subheader("💚 Machine Health Score")
st.progress(health_score)
st.metric("Health Score", f"{health_score}/100")
# Fault alert history
st.subheader("🚨 Fault Alert History")

alert_data = visible_data[
    visible_data["Condition"].isin(["Warning", "Faulty"])
]

if alert_data.empty:
    st.success("No faults detected yet.")
else:
    st.dataframe(
        alert_data[["Time", "Vibration", "Temperature", "Condition"]].tail(20),
        use_container_width=True
    )
# Fault alert history
if "alert_history" not in st.session_state:
    st.session_state.alert_history = []

if "previous_status" not in st.session_state:
    st.session_state.previous_status = status

if status != st.session_state.previous_status:
    st.session_state.alert_history.append({
        "Time": latest["Time"],
        "Previous Status": st.session_state.previous_status,
        "New Status": status
    })

    st.session_state.previous_status = status

# Main status alert
if status == "Healthy":
    st.success("MACHINE STATUS: HEALTHY")
elif status == "Warning":
    st.warning("MACHINE STATUS: WARNING - INSPECTION REQUIRED")
else:
    st.error("MACHINE STATUS: FAULT DETECTED - MAINTENANCE REQUIRED")

# Key measurements
a, b, c, d = st.columns(4)

a.metric("Machine Condition", status)
b.metric("Current Vibration", round(latest["Vibration"], 3))
c.metric("Temperature", f'{latest["Temperature"]:.2f} °C')
d.metric("Total Samples", len(df))

st.divider()
 # Detection Thresholds
st.subheader("⚙️ Detection Thresholds")

t1, t2 = st.columns(2)

t1.metric("Warning Limit", "0.20")
t2.metric("Fault Limit", "0.70")

st.caption(
    "Below 0.20 = Healthy | 0.20–0.69 = Warning | 0.70 and above = Faulty"
)
# Fault explanation

st.subheader("📌 Condition Reference")

healthy_col, warning_col, faulty_col = st.columns(3)

healthy_col.success("🟢 HEALTHY\n\nVibration below 0.20")
warning_col.warning("🟡 WARNING\n\nVibration from 0.20 to 0.69")
faulty_col.error("🔴 FAULTY\n\nVibration 0.70 or above")

if status == "Healthy":
    st.write("Vibration is within the normal operating range.")
elif status == "Warning":
    st.write("Vibration has increased. Machine inspection is recommended.")
else:
    st.write("High vibration detected. Immediate machine inspection is recommended.")

# Vibration chart
st.subheader("📈 Vibration Monitoring")

visible_data = df.iloc[:current_index + 1]

chart = visible_data.set_index("Time")[["Vibration"]]
st.line_chart(chart)

# Temperature chart
st.subheader("🌡️ Temperature Monitoring")

temperature_chart = visible_data.set_index("Time")[["Temperature"]]
st.line_chart(temperature_chart)

# Condition distribution
st.subheader("📊 Machine Condition Statistics")

counts = df["Condition"].value_counts()

x, y, z = st.columns(3)
x.metric("Healthy Samples", int(counts.get("Healthy", 0)))
y.metric("Warning Samples", int(counts.get("Warning", 0)))
z.metric("Faulty Samples", int(counts.get("Faulty", 0)))

st.bar_chart(counts)

# Latest sensor readings
st.subheader("📋 Latest Sensor Readings")
st.dataframe(
    visible_data[["Time", "X", "Y", "Z", "Temperature",
              "Vibration", "Condition"]].tail(15)
)
# Download sensor data
st.download_button(
    label="📥 Download Sensor Data",
    data=visible_data.to_csv(index=False),
    file_name="machine_sensor_data.csv",
    mime="text/csv"
)

st.caption(
    "Prototype uses simulated sensor data. "
    "Thresholds are demonstration values, not certified machine safety limits."
)
st.divider()

st.subheader("🚨 Fault Alert History")

if st.session_state.alert_history:
    st.dataframe(
        pd.DataFrame(st.session_state.alert_history[::-1]),
        use_container_width=True
    )
else:
    st.info("No machine condition changes detected yet.")