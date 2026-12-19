import struct
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[2]

TX_FILE = BASE / "can_communication/results/imu_can_transmission_log.csv"
RX_FILE = BASE / "can_communication/results/imu_can_received.csv"
REPORT_FILE = BASE / "can_communication/results/imu_can_validation_report.csv"

EXPECTED_PER_ID = 2000
TOLERANCE = 0.000001


def decode_payload(payload):
    raw = bytes.fromhex(payload)
    x, y, z = struct.unpack("<hhh", raw)
    return x / 1000.0, y / 1000.0, z / 1000.0


def main():
    tx = pd.read_csv(TX_FILE)
    rx = pd.read_csv(RX_FILE)

    checks = []

    def record(name, passed, details):
        checks.append({
            "test": name,
            "result": "PASS" if passed else "FAIL",
            "details": details
        })

    # 1. Total frame count
    record(
        "Total transmitted frames",
        len(tx) == 4000,
        f"Found {len(tx)}"
    )

    record(
        "Total received frames",
        len(rx) == 4000,
        f"Found {len(rx)}"
    )

    # 2. CAN ID validation
    valid_ids = {"0x201", "0x202"}

    record(
        "Valid CAN identifiers",
        set(tx["can_id"]) == valid_ids
        and set(rx["can_id"]) == valid_ids,
        "Expected IDs: 0x201 and 0x202"
    )

    # 3. Frame counts
    counts_ok = True

    for can_id in sorted(valid_ids):
        tx_count = int((tx["can_id"] == can_id).sum())
        rx_count = int((rx["can_id"] == can_id).sum())

        passed = (
            tx_count == EXPECTED_PER_ID
            and rx_count == EXPECTED_PER_ID
        )

        counts_ok &= passed

        record(
            f"Frame count {can_id}",
            passed,
            f"TX={tx_count}, RX={rx_count}"
        )

    # 4. Transmission status
    status_ok = (
        len(tx) == 4000
        and tx["status"].astype(str).str.upper().eq("SENT").all()
    )

    record(
        "Transmission status",
        status_ok,
        "All frames must have SENT status"
    )

    # 5. Payload integrity and decoded values
    payload_ok = True
    decode_ok = True

    for can_id in sorted(valid_ids):
        tx_group = tx[tx["can_id"] == can_id].reset_index(drop=True)
        rx_group = rx[rx["can_id"] == can_id].reset_index(drop=True)

        if len(tx_group) != len(rx_group):
            payload_ok = False
            decode_ok = False
            continue

        for i in range(len(tx_group)):
            tx_payload = str(tx_group.loc[i, "payload_hex"]).lower()
            rx_payload = str(rx_group.loc[i, "payload_hex"]).lower()

            if tx_payload != rx_payload:
                payload_ok = False
                continue

            expected = decode_payload(tx_payload)

            actual = (
                float(rx_group.loc[i, "axis_x"]),
                float(rx_group.loc[i, "axis_y"]),
                float(rx_group.loc[i, "axis_z"])
            )

            if any(
                abs(a - e) > TOLERANCE
                for a, e in zip(actual, expected)
            ):
                decode_ok = False

    record(
        "CAN payload integrity",
        payload_ok,
        "All transmitted payloads compared against received payloads"
    )

    record(
        "Sensor data decoding",
        decode_ok,
        "Received axes compared against decoded payload values"
    )

    # 6. Save validation report
    report = pd.DataFrame(checks)
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(REPORT_FILE, index=False)

    print("\n" + "=" * 55)
    print("IMU CAN DATA INTEGRITY VALIDATION")
    print("=" * 55)

    print(report.to_string(index=False))

    passed = (report["result"] == "PASS").sum()
    failed = (report["result"] == "FAIL").sum()

    print("\nTotal tests:", len(report))
    print("Passed:", passed)
    print("Failed:", failed)

    print("Validation status:", "PASS" if failed == 0 else "FAIL")
    print("Report saved:", REPORT_FILE)


if __name__ == "__main__":
    main()
