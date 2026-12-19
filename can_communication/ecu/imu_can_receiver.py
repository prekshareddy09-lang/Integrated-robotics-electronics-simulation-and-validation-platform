
import csv
import struct
from pathlib import Path

import can

BASE = Path(__file__).resolve().parents[2]
OUTPUT = BASE / "can_communication/results/imu_can_received.csv"

CAN_CHANNEL = "vcan0"

ACCEL_CAN_ID = 0x201
GYRO_CAN_ID = 0x202


def decode_imu(data):
    if len(data) != 6:
        raise ValueError("Invalid IMU CAN payload length")

    x, y, z = struct.unpack("<hhh", data)

    return x / 1000.0, y / 1000.0, z / 1000.0


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 55)
    print("ROBOT IMU CAN RECEIVER")
    print("=" * 55)
    print("Listening on:", CAN_CHANNEL)
    print("Accelerometer ID: 0x201")
    print("Gyroscope ID: 0x202")
    print("Press Ctrl+C to stop.")

    received = 0

    with can.Bus(
        interface="socketcan",
        channel=CAN_CHANNEL
    ) as bus:

        with open(OUTPUT, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "can_id",
                "axis_x",
                "axis_y",
                "axis_z",
                "payload_hex"
            ])

            try:
                while True:
                    message = bus.recv(timeout=5)

                    if message is None:
                        print("Waiting for IMU CAN data...")
                        continue

                    if message.is_extended_id or len(message.data) != 6:
                        continue

                    if message.arbitration_id not in (
                        ACCEL_CAN_ID,
                        GYRO_CAN_ID
                    ):
                        continue

                    x, y, z = decode_imu(message.data)

                    can_id = message.arbitration_id

                    writer.writerow([
                        hex(can_id), x, y, z,
                        message.data.hex()
                    ])

                    file.flush()
                    received += 1

                    label = (
                        "ACCELEROMETER"
                        if can_id == ACCEL_CAN_ID
                        else "GYROSCOPE"
                    )

                    print(
                        f"{label} | "
                        f"X={x:8.3f} | "
                        f"Y={y:8.3f} | "
                        f"Z={z:8.3f}"
                    )

            except KeyboardInterrupt:
                print("\nReceiver stopped.")

    print("Frames received:", received)
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    main()
