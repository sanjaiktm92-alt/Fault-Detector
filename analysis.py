
import pandas as pd
import numpy as np

# Load simulated machine sensor data
df = pd.read_csv("machine_data_final.csv")

# Calculate vibration magnitude
df["Vibration"] = np.sqrt(
    df["X"]**2 +
    df["Y"]**2 +
    (df["Z"] - 9.81)**2
)

# Analyze each machine condition
summary = df.groupby("Mode").agg(
    Samples=("Vibration", "count"),
    Average_Vibration=("Vibration", "mean"),
    Maximum_Vibration=("Vibration", "max"),
    Average_Temperature=("Temperature", "mean")
)

summary.index = summary.index.map({
    1: "Healthy",
    2: "Warning",
    3: "Faulty"
})

print("\nMACHINE CONDITION ANALYSIS")
print(summary)
import matplotlib.pyplot as plt

# Vibration graph
plt.figure(figsize=(10, 5))

for mode, name in [(1, "Healthy"), (2, "Warning"), (3, "Faulty")]:
    data = df[df["Mode"] == mode]
    plt.plot(data["Time"] / 1000, data["Vibration"], label=name)

plt.title("Machine Vibration Analysis")
plt.xlabel("Time (seconds)")
plt.ylabel("Vibration")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.savefig("vibration_graph.png")
plt.show()
