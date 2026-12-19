
import csv
import time
from pathlib import Path

import can

from battery_management.model.protection import (
    check_battery_protection
)
from can_communication.ecu.power_ecu import (
    encode_protection_message
)

BASE = Path(__file__).resolve().parents[2]

OUTPUT = BASE / "can_communication/results/can_fault_injection_log.csv"

CAN_CHANNEL = "vcan0"
PROTECTION_CAN_ID = 0x102

SCENARIOS = [
    {"name": "NORMAL_OPERATION", "voltage": 11.1, "current": 1.0},
    {"name": "UNDERVOLTAGE_FAULT", "voltage": 8.5, "current": 1.0},
    {"name": "OVERCURRENT_FAULT", "voltage": 11.1, "current": 3.0},
    {"name": "MULTIPLE_FAULT", "voltage": 8.5, "current": 3.0},
]


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("CAN FAULT INJECTION - POWER ECU")
    print("=" * 60)
    print("CAN interface:", CAN_CHANNEL)
    print("Protection CAN ID: 0x102")
    print("Scenarios:", len(SCENARIOS))
    print()

    with can.Bus(
        interface="socketcan",
        channel=CAN_CHANNEL
    ) as bus:

        with open(OUTPUT, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "scenario",
                "voltage_volts",
                "current_amps",
                "protection_status",
                "detected_faults",
                "can_id",
                "payload_hex",
                "transmission_status"
            ])

            for scenario in SCENARIOS:

                protection = check_battery_protection(
                    scenario["voltage"],
                    scenario["current"]
                )

                faults = ",".join(protection["faults"])

                row = {
                    "protection_status": protection["status"],
                    "faults": faults
                }

                payload = encode_protection_message(row)

                message = can.Message(
                    arbitration_id=PROTECTION_CAN_ID,
                    data=payload,
                    is_extended_id=False
                )

                bus.send(message)

                writer.writerow([
                    scenario["name"],
                    scenario["voltage"],
                    scenario["current"],
                    protection["status"],
                    faults,
                    "0x102",
                    payload.hex(),
                    "SENT"
                ])

                file.flush()

                print(
                    f"{scenario['name']:22} | "
                    f"Voltage={scenario['voltage']:.1f}V | "
                    f"Current={scenario['current']:.1f}A | "
                    f"Status={protection['status']} | "
                    f"Faults={faults or 'NONE'} | "
                    f"Payload={payload.hex()}"
                )

                time.sleep(0.5)

    print()
    print("Fault injection transmission completed.")
    print("CAN frames transmitted:", len(SCENARIOS))
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    main()
