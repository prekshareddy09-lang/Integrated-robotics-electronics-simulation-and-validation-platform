import argparse
import csv
import time
import struct
from pathlib import Path

import pandas as pd
import can

BASE = Path(__file__).resolve().parents[2]

INPUT_CSV = BASE / "results/battery_discharge_results.csv"
OUTPUT_CSV = BASE / "can_communication/results/power_ecu_can_log.csv"

CAN_CHANNEL = "vcan0"

BATTERY_CAN_ID = 0x101
PROTECTION_CAN_ID = 0x102


def encode_battery_message(row):
    """
    CAN ID 0x101
    Byte 0-1: Battery voltage in mV
    Byte 2-3: Current in mA
    Byte 4-5: SOC in 0.01 percent
    Byte 6-7: Reserved
    """
    voltage_mv = round(float(row["terminal_voltage_volts"]) * 1000)
    current_ma = round(float(row["current_amps"]) * 1000)
    soc_centi = round(float(row["soc_percent"]) * 100)

    return struct.pack(
        "<HHH2x",
        max(0, min(voltage_mv, 65535)),
        max(0, min(current_ma, 65535)),
        max(0, min(soc_centi, 65535))
    )


def encode_protection_message(row):
    """
    CAN ID 0x102
    Byte 0: Protection status (0=NORMAL, 1=FAULT)
    Byte 1: Fault flags
            bit 0 = Undervoltage
            bit 1 = Overcurrent
    Bytes 2-7: Reserved
    """
    status_text = str(row["protection_status"]).strip().upper()
    fault_text = str(row["faults"]).strip().upper()

    status = 0 if status_text == "NORMAL" else 1
    flags = 0

    if "UNDERVOLTAGE" in fault_text:
        flags |= 1 << 0

    if "OVERCURRENT" in fault_text:
        flags |= 1 << 1

    return struct.pack("<BB6x", status, flags)


def main():
    parser = argparse.ArgumentParser(
        description="Virtual robot Power ECU CAN transmitter"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Number of battery records to transmit (default: 10)"
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=0.05,
        help="Delay between records in seconds (default: 0.05)"
    )
    args = parser.parse_args()

    if args.limit < 1:
        raise ValueError("--limit must be at least 1")

    if args.interval < 0:
        raise ValueError("--interval cannot be negative")

    if not INPUT_CSV.exists():
        raise FileNotFoundError(INPUT_CSV)

    df = pd.read_csv(INPUT_CSV)

    required = {
        "time_seconds",
        "soc_percent",
        "current_amps",
        "terminal_voltage_volts",
        "protection_status",
        "faults"
    }

    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing battery CSV columns: {sorted(missing)}")

    records = df.head(args.limit)

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)

    sent = 0

    print("=" * 55)
    print("ROBOT POWER ECU - CAN TRANSMITTER")
    print("=" * 55)
    print("CAN interface:", CAN_CHANNEL)
    print("Battery CAN ID: 0x101")
    print("Protection CAN ID: 0x102")
    print("Records to transmit:", len(records))
    print()

    with can.Bus(
        interface="socketcan",
        channel=CAN_CHANNEL
    ) as bus:

        with open(OUTPUT_CSV, "w", newline="") as logfile:
            writer = csv.writer(logfile)

            writer.writerow([
                "time_seconds",
                "can_id",
                "voltage_volts",
                "current_amps",
                "soc_percent",
                "protection_status",
                "faults",
                "payload_hex"
            ])

            for _, row in records.iterrows():

                battery_payload = encode_battery_message(row)
                protection_payload = encode_protection_message(row)

                battery_message = can.Message(
                    arbitration_id=BATTERY_CAN_ID,
                    data=battery_payload,
                    is_extended_id=False
                )

                protection_message = can.Message(
                    arbitration_id=PROTECTION_CAN_ID,
                    data=protection_payload,
                    is_extended_id=False
                )

                bus.send(battery_message)
                bus.send(protection_message)

                voltage = float(row["terminal_voltage_volts"])
                current = float(row["current_amps"])
                soc = float(row["soc_percent"])
                status = str(row["protection_status"])
                faults = str(row["faults"])

                writer.writerow([
                    row["time_seconds"],
                    "0x101",
                    voltage,
                    current,
                    soc,
                    status,
                    faults,
                    battery_payload.hex()
                ])

                writer.writerow([
                    row["time_seconds"],
                    "0x102",
                    voltage,
                    current,
                    soc,
                    status,
                    faults,
                    protection_payload.hex()
                ])

                sent += 2

                print(
                    f"Time={row['time_seconds']:7.1f}s | "
                    f"Voltage={voltage:6.3f}V | "
                    f"Current={current:5.3f}A | "
                    f"SOC={soc:6.2f}% | "
                    f"Status={status}"
                )

                time.sleep(args.interval)

    print()
    print("=" * 55)
    print("POWER ECU TRANSMISSION FINISHED")
    print("CAN frames transmitted:", sent)
    print("CAN log:", OUTPUT_CSV)
    print("=" * 55)


if __name__ == "__main__":
    main()
