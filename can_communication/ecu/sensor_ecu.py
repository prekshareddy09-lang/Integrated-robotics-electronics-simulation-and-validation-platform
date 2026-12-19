import csv
import struct
from pathlib import Path

import can

BASE = Path(__file__).resolve().parents[2]
OUTPUT = BASE / "can_communication/results/sensor_ecu_received.csv"

CAN_CHANNEL = "vcan0"

BATTERY_CAN_ID = 0x101
PROTECTION_CAN_ID = 0x102


def decode_battery(data):
    voltage_mv, current_ma, soc_centi = struct.unpack("<HHH2x", data)

    return {
        "voltage_volts": voltage_mv / 1000,
        "current_amps": current_ma / 1000,
        "soc_percent": soc_centi / 100
    }


def decode_protection(data):
    status, flags = struct.unpack("<BB6x", data)

    return {
        "protection_status": "NORMAL" if status == 0 else "FAULT",
        "undervoltage": bool(flags & 1),
        "overcurrent": bool(flags & 2)
    }


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    received = 0

    print("=" * 55)
    print("ROBOT SENSOR ECU - CAN RECEIVER")
    print("=" * 55)
    print("Listening on:", CAN_CHANNEL)
    print("Waiting for CAN messages...")
    print("Press Ctrl+C to stop.")
    print()

    with can.Bus(
        interface="socketcan",
        channel=CAN_CHANNEL
    ) as bus:

        with open(OUTPUT, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "can_id",
                "voltage_volts",
                "current_amps",
                "soc_percent",
                "protection_status",
                "undervoltage",
                "overcurrent",
                "payload_hex"
            ])

            try:
                while True:
                    message = bus.recv(timeout=5)

                    if message is None:
                        print("No CAN message received in the last 5 seconds.")
                        continue

                    if message.is_extended_id or len(message.data) != 8:
                        print("Rejected unsupported CAN frame.")
                        continue

                    if message.arbitration_id == BATTERY_CAN_ID:
                        values = decode_battery(message.data)

                        writer.writerow([
                            "0x101",
                            values["voltage_volts"],
                            values["current_amps"],
                            values["soc_percent"],
                            "",
                            "",
                            "",
                            message.data.hex()
                        ])

                        print(
                            f"BATTERY | "
                            f"{values['voltage_volts']:.3f} V | "
                            f"{values['current_amps']:.3f} A | "
                            f"SOC {values['soc_percent']:.2f}%"
                        )

                    elif message.arbitration_id == PROTECTION_CAN_ID:
                        values = decode_protection(message.data)

                        writer.writerow([
                            "0x102", "", "", "",
                            values["protection_status"],
                            values["undervoltage"],
                            values["overcurrent"],
                            message.data.hex()
                        ])

                        print(
                            f"PROTECTION | "
                            f"{values['protection_status']} | "
                            f"Undervoltage={values['undervoltage']} | "
                            f"Overcurrent={values['overcurrent']}"
                        )

                    else:
                        print(f"Unknown CAN ID: {hex(message.arbitration_id)}")

                    file.flush()
                    received += 1

            except KeyboardInterrupt:
                print("\nReceiver stopped.")

    print("Total frames received:", received)
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    main()
