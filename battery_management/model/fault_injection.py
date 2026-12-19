
import pandas as pd
from pathlib import Path

from battery_management.model.protection import (
    check_battery_protection
)


SCENARIOS = [
    {
        "scenario": "NORMAL_OPERATION",
        "voltage": 11.1,
        "current": 1.0
    },
    {
        "scenario": "UNDERVOLTAGE_FAULT",
        "voltage": 8.5,
        "current": 1.0
    },
    {
        "scenario": "OVERCURRENT_FAULT",
        "voltage": 11.1,
        "current": 3.0
    },
    {
        "scenario": "MULTIPLE_FAULT",
        "voltage": 8.5,
        "current": 3.0
    }
]


def run_fault_injection():

    results = []

    for scenario in SCENARIOS:

        protection = check_battery_protection(
            scenario["voltage"],
            scenario["current"]
        )

        results.append({
            "scenario": scenario["scenario"],
            "voltage_volts": scenario["voltage"],
            "current_amps": scenario["current"],
            "protection_status": protection["status"],
            "detected_faults": ",".join(protection["faults"])
        })

    output = pd.DataFrame(results)

    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    output_file = results_dir / "battery_fault_injection_results.csv"

    output.to_csv(output_file, index=False)

    print("\n========== BATTERY FAULT INJECTION ==========\n")

    print(output.to_string(index=False))

    print("\nFault scenarios tested:", len(results))
    print("Results saved:", output_file)


if __name__ == "__main__":
    run_fault_injection()
