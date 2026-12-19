import re
import subprocess
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[2]
SIM_DIR = ROOT / "power_electronics" / "simulation"
RESULTS = ROOT / "results"

TEMPLATE = SIM_DIR / "buck_converter.cir"
WORK_FILE = SIM_DIR / "controller_work.cir"
CSV_FILE = RESULTS / "closed_loop_regulation_results.csv"

TARGET = 5.0
INPUT_VOLTAGES = [9.0, 10.5, 12.0, 12.6]


def simulate(vin, duty):
    circuit = TEMPLATE.read_text()

    on_time = duty * 50.0

    circuit = re.sub(
        r"V1 vin 0 DC [0-9.]+",
        f"V1 vin 0 DC {vin}",
        circuit
    )

    circuit = re.sub(
        r"VGATE gate 0 PULSE\([^\n]+\)",
        f"VGATE gate 0 PULSE(0 5 0 10n 10n {on_time:.6f}u 50u)",
        circuit
    )

    circuit = re.sub(
        r"(?m)^tran .*",
        "tran 0.1u 10m",
        circuit
    )

    circuit = re.sub(
        r"(?m)^meas tran VOUT_AVG.*",
        "meas tran VOUT_AVG AVG v(vout) FROM=8m TO=10m",
        circuit
    )

    circuit = re.sub(
        r"(?m)^meas tran VOUT_MIN.*",
        "meas tran VOUT_MIN MIN v(vout) FROM=8m TO=10m",
        circuit
    )

    circuit = re.sub(
        r"(?m)^meas tran VOUT_MAX.*",
        "meas tran VOUT_MAX MAX v(vout) FROM=8m TO=10m",
        circuit
    )

    circuit = re.sub(r"(?m)^wrdata .*$", "", circuit)

    WORK_FILE.write_text(circuit)

    result = subprocess.run(
        ["ngspice", "-b", str(WORK_FILE)],
        capture_output=True,
        text=True,
        timeout=90
    )

    output = result.stdout + result.stderr

    match = re.search(
        r"vout_avg\s*=\s*([0-9.eE+-]+)",
        output,
        re.IGNORECASE
    )

    if not match:
        raise RuntimeError(
            f"No VOUT_AVG measurement found. "
            f"ngspice return code: {result.returncode}\n{output}"
        )

    return float(match.group(1))


def tune(vin):
    low = 0.30
    high = 0.75

    print(f"\nTesting input voltage: {vin:.1f} V")

    for iteration in range(1, 17):
        duty = (low + high) / 2
        voltage = simulate(vin, duty)

        print(
            f"Iteration {iteration:02d} | "
            f"Duty: {duty * 100:.3f}% | "
            f"Output: {voltage:.5f} V"
        )

        if voltage < TARGET:
            low = duty
        else:
            high = duty

    duty = (low + high) / 2
    voltage = simulate(vin, duty)

    error = voltage - TARGET

    return {
        "input_voltage": vin,
        "duty_percent": round(duty * 100, 4),
        "output_voltage": round(voltage, 6),
        "error_volts": round(error, 6),
        "status": "PASS" if abs(error) <= 0.05 else "CHECK"
    }


def main():
    RESULTS.mkdir(exist_ok=True)

    print("=" * 60)
    print("AUTOMATED BUCK CONVERTER DUTY-CYCLE TUNING")
    print("Target output: 5.00 V")
    print("=" * 60)

    results = [tune(vin) for vin in INPUT_VOLTAGES]

    with CSV_FILE.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    print("\nFINAL REGULATION RESULTS")
    print("-" * 70)

    for row in results:
        print(row)

    print("\nResults saved to:", CSV_FILE)


if __name__ == "__main__":
    main()
