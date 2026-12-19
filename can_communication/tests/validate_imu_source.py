import struct
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[2]

SOURCE = BASE / "imu_sensor/results/imu_sensor_data.csv"
RECEIVED = BASE / "can_communication/results/imu_can_received.csv"
REPORT = BASE / "can_communication/results/imu_source_validation_report.csv"

TOLERANCE = 0.00051

CHANNELS = {
    "0x201": [
        "accel_x_mps2",
        "accel_y_mps2",
        "accel_z_mps2",
    ],
    "0x202": [
        "gyro_x_dps",
        "gyro_y_dps",
        "gyro_z_dps",
    ],
}


def main():
    source = pd.read_csv(SOURCE)
    received = pd.read_csv(RECEIVED)

    results = []

    print("\nIMU SOURCE-TO-CAN ACCURACY VALIDATION")
    print("=" * 55)

    for can_id, columns in CHANNELS.items():
        rx = received[
            received["can_id"] == can_id
        ].reset_index(drop=True)

        errors = []

        if len(rx) != len(source):
            results.append({
                "can_id": can_id,
                "frames": len(rx),
                "max_error": None,
                "tolerance": TOLERANCE,
                "status": "FAIL",
            })
            continue

        for index, row in rx.iterrows():
            expected = source.loc[index, columns].to_numpy(
                dtype=float
            )

            actual = row[
                ["axis_x", "axis_y", "axis_z"]
            ].to_numpy(dtype=float)

            errors.extend(
                abs(actual - expected).tolist()
            )

        max_error = max(errors)
        passed = max_error <= TOLERANCE

        results.append({
            "can_id": can_id,
            "frames": len(rx),
            "max_error": max_error,
            "tolerance": TOLERANCE,
            "status": "PASS" if passed else "FAIL",
        })

        print(f"\nCAN ID: {can_id}")
        print("Frames:", len(rx))
        print(f"Maximum absolute error: {max_error:.6f}")
        print(f"Allowed error: {TOLERANCE:.6f}")
        print("Status:", "PASS" if passed else "FAIL")

    report = pd.DataFrame(results)
    report.to_csv(REPORT, index=False)

    print("\n" + "=" * 55)
    print(report.to_string(index=False))

    overall = (
        len(results) == 2
        and all(item["status"] == "PASS" for item in results)
    )

    print("\nOVERALL:", "PASS" if overall else "FAIL")
    print("Report saved:", REPORT)


if __name__ == "__main__":
    main()
