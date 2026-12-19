
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from battery_management.model.protection import (
    check_battery_protection
)

# ==========================================
# 3S LI-ION BATTERY SIMULATION
# WITH INTEGRATED PROTECTION
# ==========================================

CELLS_IN_SERIES = 3

CELL_NOMINAL_VOLTAGE = 3.7
CELL_FULL_VOLTAGE = 4.2
CELL_CUTOFF_VOLTAGE = 3.0

CAPACITY_AH = 2.5
INTERNAL_RESISTANCE = 0.09

NOMINAL_VOLTAGE = 3 * CELL_NOMINAL_VOLTAGE
FULL_VOLTAGE = 3 * CELL_FULL_VOLTAGE
CUTOFF_VOLTAGE = 3 * CELL_CUTOFF_VOLTAGE

DT = 1.0
SIMULATION_HOURS = 3.0
INITIAL_SOC = 100.0

SOC_POINTS = np.array([
    0, 10, 20, 30, 40, 50,
    60, 70, 80, 90, 100
])

OCV_POINTS = np.array([
    9.0, 9.6, 10.2, 10.5, 10.8,
    11.1, 11.4, 11.7, 12.0,
    12.3, 12.6
])


def get_open_circuit_voltage(soc):

    return float(
        np.interp(soc, SOC_POINTS, OCV_POINTS)
    )


def get_load_current(time_seconds):

    current = 0.8

    if 1800 <= time_seconds < 2400:
        current = 1.8

    elif 4200 <= time_seconds < 4800:
        current = 1.5

    elif 6600 <= time_seconds < 7200:
        current = 2.0

    return current


def run_simulation():

    soc = INITIAL_SOC
    elapsed_time = 0.0

    results = []

    total_steps = int(
        SIMULATION_HOURS * 3600 / DT
    )

    for step in range(total_steps):

        current = get_load_current(elapsed_time)

        ocv = get_open_circuit_voltage(soc)

        voltage_drop = (
            current * INTERNAL_RESISTANCE
        )

        terminal_voltage = ocv - voltage_drop

        power = terminal_voltage * current

        # Integrated battery protection
        protection = check_battery_protection(
            terminal_voltage,
            current
        )

        # Record every simulation step
        results.append({

            "time_seconds": elapsed_time,

            "time_hours": elapsed_time / 3600,

            "soc_percent": soc,

            "ocv_volts": ocv,

            "current_amps": current,

            "voltage_drop_volts": voltage_drop,

            "terminal_voltage_volts": terminal_voltage,

            "power_watts": power,

            "protection_status": protection["status"],

            "faults": ",".join(protection["faults"])

        })

        # Stop on battery undervoltage
        if "UNDERVOLTAGE" in protection["faults"]:

            print(
                "WARNING: Battery undervoltage protection activated."
            )

            break

        # Coulomb-counting SOC update
        discharged_ah = current * DT / 3600

        soc = max(
            0.0,
            soc - (discharged_ah / CAPACITY_AH) * 100
        )

        elapsed_time += DT

    # Convert simulation results to DataFrame
    df = pd.DataFrame(results)

    # Create results directory
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    # Save CSV
    csv_path = (
        results_dir / "battery_discharge_results.csv"
    )

    df.to_csv(csv_path, index=False)

    # ======================================
    # ENGINEERING PLOTS
    # ======================================

    fig, axes = plt.subplots(
        3, 1,
        figsize=(11, 10)
    )

    # Voltage plot
    axes[0].plot(
        df["time_hours"],
        df["terminal_voltage_volts"],
        label="Terminal voltage"
    )

    axes[0].plot(
        df["time_hours"],
        df["ocv_volts"],
        linestyle="--",
        label="Open-circuit voltage"
    )

    axes[0].axhline(
        CUTOFF_VOLTAGE,
        linestyle=":",
        label="Cut-off voltage"
    )

    axes[0].set_title("Battery Voltage vs Time")
    axes[0].set_ylabel("Voltage (V)")
    axes[0].grid(True)
    axes[0].legend()

    # SOC plot
    axes[1].plot(
        df["time_hours"],
        df["soc_percent"],
        label="State of charge"
    )

    axes[1].set_title("Battery State of Charge")
    axes[1].set_ylabel("SOC (%)")
    axes[1].set_ylim(0, 105)
    axes[1].grid(True)
    axes[1].legend()

    # Current plot
    axes[2].plot(
        df["time_hours"],
        df["current_amps"],
        label="Load current"
    )

    axes[2].set_title("Battery Load Current")
    axes[2].set_xlabel("Time (hours)")
    axes[2].set_ylabel("Current (A)")
    axes[2].grid(True)
    axes[2].legend()

    plt.tight_layout()

    plot_path = (
        results_dir / "battery_discharge_plot.png"
    )

    plt.savefig(plot_path, dpi=150)

    plt.close()

    # ======================================
    # SIMULATION SUMMARY
    # ======================================

    print("\n========== BATTERY SIMULATION ==========")

    print(f"Nominal voltage      : {NOMINAL_VOLTAGE:.2f} V")

    print(f"Full-charge voltage  : {FULL_VOLTAGE:.2f} V")

    print(f"Cut-off voltage      : {CUTOFF_VOLTAGE:.2f} V")

    print(f"Battery capacity     : {CAPACITY_AH:.2f} Ah")

    print(
        f"Initial energy       : "
        f"{NOMINAL_VOLTAGE * CAPACITY_AH:.2f} Wh"
    )

    print(
        f"Simulation duration  : "
        f"{df['time_hours'].iloc[-1]:.3f} hours"
    )

    print(
        f"Final SOC            : "
        f"{df['soc_percent'].iloc[-1]:.2f} %"
    )

    print(
        f"Minimum terminal V   : "
        f"{df['terminal_voltage_volts'].min():.2f} V"
    )

    print(
        f"Maximum current      : "
        f"{df['current_amps'].max():.2f} A"
    )

    print(
        f"Maximum power        : "
        f"{df['power_watts'].max():.2f} W"
    )

    print(
        f"Final protection     : "
        f"{df['protection_status'].iloc[-1]}"
    )

    print(
        f"Final fault          : "
        f"{df['faults'].iloc[-1] or 'NONE'}"
    )

    print(f"\nCSV saved: {csv_path}")

    print(f"Plot saved: {plot_path}")


if __name__ == "__main__":
    run_simulation()

