import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "imu_sensor" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

# Simulation configuration
FS = 100
DT = 1 / FS
DURATION = 20
TIME = np.arange(0, DURATION, DT)

G = 9.81

# Simulated robot movement
roll_true = 15 * np.sin(2 * np.pi * 0.2 * TIME)
pitch_true = 10 * np.sin(2 * np.pi * 0.1 * TIME)

roll_rate = np.gradient(roll_true, DT)
pitch_rate = np.gradient(pitch_true, DT)

# Accelerometer: gravity projection for roll and pitch
ax_true = -G * np.sin(np.radians(pitch_true))
ay_true = G * np.sin(np.radians(roll_true)) * np.cos(np.radians(pitch_true))
az_true = G * np.cos(np.radians(roll_true)) * np.cos(np.radians(pitch_true))

rng = np.random.default_rng(42)

# Add realistic illustrative sensor bias and noise
accel_bias = np.array([0.08, -0.05, 0.12])
gyro_bias = np.array([0.25, -0.18, 0.10])

accel_noise = rng.normal(0, 0.08, (len(TIME), 3))
gyro_noise = rng.normal(0, 0.15, (len(TIME), 3))

ax = ax_true + accel_bias[0] + accel_noise[:, 0]
ay = ay_true + accel_bias[1] + accel_noise[:, 1]
az = az_true + accel_bias[2] + accel_noise[:, 2]

gx = roll_rate + gyro_bias[0] + gyro_noise[:, 0]
gy = pitch_rate + gyro_bias[1] + gyro_noise[:, 1]
gz = gyro_bias[2] + gyro_noise[:, 2]

# Accelerometer-based orientation estimation
roll_acc = np.degrees(np.arctan2(ay, az))
pitch_acc = np.degrees(np.arctan2(-ax, np.sqrt(ay**2 + az**2)))

# Complementary filter
alpha = 0.98
roll_filtered = np.zeros(len(TIME))
pitch_filtered = np.zeros(len(TIME))

roll_filtered[0] = roll_acc[0]
pitch_filtered[0] = pitch_acc[0]

for i in range(1, len(TIME)):
    roll_filtered[i] = (
        alpha * (roll_filtered[i-1] + gx[i] * DT)
        + (1-alpha) * roll_acc[i]
    )

    pitch_filtered[i] = (
        alpha * (pitch_filtered[i-1] + gy[i] * DT)
        + (1-alpha) * pitch_acc[i]
    )

data = pd.DataFrame({
    "time_seconds": TIME,
    "accel_x_mps2": ax,
    "accel_y_mps2": ay,
    "accel_z_mps2": az,
    "gyro_x_dps": gx,
    "gyro_y_dps": gy,
    "gyro_z_dps": gz,
    "true_roll_deg": roll_true,
    "true_pitch_deg": pitch_true,
    "accelerometer_roll_deg": roll_acc,
    "accelerometer_pitch_deg": pitch_acc,
    "filtered_roll_deg": roll_filtered,
    "filtered_pitch_deg": pitch_filtered
})

csv_file = RESULTS / "imu_sensor_data.csv"
data.to_csv(csv_file, index=False)

print("=" * 55)
print("SIX-AXIS IMU SIMULATION")
print("=" * 55)
print("Sampling frequency:", FS, "Hz")
print("Duration:", DURATION, "seconds")
print("Samples:", len(TIME))
print("Accelerometer axes: X, Y, Z")
print("Gyroscope axes: X, Y, Z")
print("Complementary filter alpha:", alpha)
print("Roll RMSE:",
      round(np.sqrt(np.mean((roll_filtered-roll_true)**2)), 3), "degrees")
print("Pitch RMSE:",
      round(np.sqrt(np.mean((pitch_filtered-pitch_true)**2)), 3), "degrees")
print("CSV saved:", csv_file)
