import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
CSV = BASE / "imu_sensor/results/imu_sensor_data.csv"
OUT = BASE / "imu_sensor/results"

df = pd.read_csv(CSV)
t = df["time_seconds"]

# 1. Accelerometer
fig, ax = plt.subplots(3, 1, figsize=(12, 9), sharex=True)

accel = [
    ("accel_x_mps2", "X axis"),
    ("accel_y_mps2", "Y axis"),
    ("accel_z_mps2", "Z axis")
]

for a, (col, label) in zip(ax, accel):
    a.plot(t, df[col], label=label)
    a.set_ylabel("m/s²")
    a.grid(True)
    a.legend()

ax[-1].set_xlabel("Time (seconds)")
fig.suptitle("Six-Axis IMU - Accelerometer Measurements")
fig.tight_layout()
fig.savefig(OUT / "accelerometer_plot.png", dpi=150)
plt.close(fig)

# 2. Gyroscope
fig, ax = plt.subplots(3, 1, figsize=(12, 9), sharex=True)

gyro = [
    ("gyro_x_dps", "X axis"),
    ("gyro_y_dps", "Y axis"),
    ("gyro_z_dps", "Z axis")
]

for a, (col, label) in zip(ax, gyro):
    a.plot(t, df[col], label=label)
    a.set_ylabel("Degrees/second")
    a.grid(True)
    a.legend()

ax[-1].set_xlabel("Time (seconds)")
fig.suptitle("Six-Axis IMU - Gyroscope Measurements")
fig.tight_layout()
fig.savefig(OUT / "gyroscope_plot.png", dpi=150)
plt.close(fig)

# 3. Roll estimation
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(t, df["true_roll_deg"], label="True roll")
ax.plot(t, df["accelerometer_roll_deg"],
        alpha=0.5, label="Accelerometer roll")
ax.plot(t, df["filtered_roll_deg"],
        linewidth=2, label="Complementary-filter roll")

ax.set_title("Roll Angle Estimation")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Angle (degrees)")
ax.grid(True)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "roll_estimation.png", dpi=150)
plt.close(fig)

# 4. Pitch estimation
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(t, df["true_pitch_deg"], label="True pitch")
ax.plot(t, df["accelerometer_pitch_deg"],
        alpha=0.5, label="Accelerometer pitch")
ax.plot(t, df["filtered_pitch_deg"],
        linewidth=2, label="Complementary-filter pitch")

ax.set_title("Pitch Angle Estimation")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Angle (degrees)")
ax.grid(True)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "pitch_estimation.png", dpi=150)
plt.close(fig)

print("\nIMU GRAPHS GENERATED SUCCESSFULLY")
for filename in [
    "accelerometer_plot.png",
    "gyroscope_plot.png",
    "roll_estimation.png",
    "pitch_estimation.png"
]:
    print(f"Saved: {OUT / filename}")
