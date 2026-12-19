
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_FILE = Path("results/buck_converter_transient.dat")
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

VIN = 12.0
TARGET_VOLTAGE = 5.0
LOAD_RESISTANCE = 5.0

# ngspice wrdata columns:
# 0: time for output voltage
# 1: output voltage
# 2: time for inductor current
# 3: inductor current
# 4: time for input source current
# 5: input source current

data = np.loadtxt(DATA_FILE)

time = data[:, 0]
voltage = data[:, 1]
inductor_current = data[:, 3]
input_source_current = data[:, 5]

# Analyse final 10 ms
mask = time >= 0.040

time_ss = time[mask]
voltage_ss = voltage[mask]
inductor_ss = inductor_current[mask]
source_current_ss = input_source_current[mask]

# Voltage measurements
v_avg = np.mean(voltage_ss)
v_min = np.min(voltage_ss)
v_max = np.max(voltage_ss)
v_ripple = v_max - v_min

# Current measurements
i_avg = np.mean(inductor_ss)
i_min = np.min(inductor_ss)
i_max = np.max(inductor_ss)
i_ripple = i_max - i_min

# Power calculations
p_out = np.mean(voltage_ss ** 2 / LOAD_RESISTANCE)

# ngspice voltage-source current is negative
# when the source supplies power to the circuit.
i_input = -np.mean(source_current_ss)
p_in = VIN * i_input

efficiency = (p_out / p_in) * 100 if p_in > 0 else float("nan")

voltage_error = abs(v_avg - TARGET_VOLTAGE) / TARGET_VOLTAGE * 100

print("\n========== BUCK CONVERTER VALIDATION ==========\n")
print(f"Input voltage          : {VIN:.4f} V")
print(f"Average output voltage : {v_avg:.6f} V")
print(f"Minimum output voltage : {v_min:.6f} V")
print(f"Maximum output voltage : {v_max:.6f} V")
print(f"Voltage ripple         : {v_ripple * 1000:.4f} mV")
print(f"Voltage error          : {voltage_error:.4f} %")

print("\n========== INDUCTOR CURRENT ==========\n")
print(f"Average current        : {i_avg:.6f} A")
print(f"Minimum current        : {i_min:.6f} A")
print(f"Maximum current        : {i_max:.6f} A")
print(f"Current ripple         : {i_ripple:.6f} A")

print("\n========== POWER AND EFFICIENCY ==========\n")
print(f"Average input current  : {i_input:.6f} A")
print(f"Input power            : {p_in:.6f} W")
print(f"Output power           : {p_out:.6f} W")
print(f"Efficiency             : {efficiency:.4f} %")

# Save measurements
report = pd.DataFrame({
    "time_seconds": time_ss,
    "output_voltage_volts": voltage_ss,
    "inductor_current_amps": inductor_ss,
    "input_source_current_amps": source_current_ss
})

report.to_csv(
    RESULTS_DIR / "buck_converter_steady_state.csv",
    index=False
)

# Generate plots
fig, axes = plt.subplots(3, 1, figsize=(11, 10))

axes[0].plot(time_ss * 1000, voltage_ss)
axes[0].axhline(TARGET_VOLTAGE, linestyle="--", label="5 V target")
axes[0].set_title("Buck Converter Output Voltage")
axes[0].set_ylabel("Voltage (V)")
axes[0].grid(True)
axes[0].legend()

axes[1].plot(time_ss * 1000, inductor_ss)
axes[1].set_title("Inductor Current")
axes[1].set_ylabel("Current (A)")
axes[1].grid(True)

axes[2].plot(time_ss * 1000, -source_current_ss)
axes[2].set_title("Input Source Current")
axes[2].set_xlabel("Time (ms)")
axes[2].set_ylabel("Current (A)")
axes[2].grid(True)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "buck_converter_analysis.png",
    dpi=200
)

plt.close()

print("\nCSV: results/buck_converter_steady_state.csv")
print("Plot: results/buck_converter_analysis.png")

