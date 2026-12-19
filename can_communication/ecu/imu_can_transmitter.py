
import csv
import struct
import time
from pathlib import Path

import can

BASE = Path(__file__).resolve().parents[2]

INPUT = BASE / "imu_sensor/results/imu_sensor_data.csv"
OUTPUT = BASE / "can_communication/results/imu_can_transmission_log.csv"

CAN_CHANNEL = "vcan0"

ACCEL_CAN_ID = 0x201
GYRO_CAN_ID = 0x202

SCALE = 1000


def encode_axes(x, y, z):
    values = [
        round(float(x) * SCALE),
        round(float(y) * SCALE),
        round(float(z) * SCALE)
    ]

    if any(value < -32768 or value > 32767 for value in values):
        raise ValueError("IMU value exceeds signed 16-bit range")

    return struct.pack("<hhh", *values)


def main():
    if not INPUT.exists():
        raise FileNotFoundError(INPUT)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 55)
    print("ROBOT IMU CAN TRANSMITTER")
    print("=" * 55)

    sent = 0

    with open(INPUT, newline="") as source, \
         open(OUTPUT, "w", newline="") as log:

        reader = csv.DictReader(source)
        writer = csv.writer(log)

        required = {
            "time_seconds",
            "accel_x_mps2", "accel_y_mps2", "accel_z_mps2",
            "gyro_x_dps", "gyro_y_dps", "gyro_z_dps"
        }

        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Required IMU CSV columns are missing")

        writer.writerow([
            "time_seconds",
            "can_id",
            "payload_hex",
            "status"
        ])

        with can.Bus(
            interface="socketcan",
            channel=CAN_CHANNEL
        ) as bus:

            for row in reader:

                accel_payload = encode_axes(
                    row["accel_x_mps2"],
                    row["accel_y_mps2"],
                    row["accel_z_mps2"]
                )

                gyro_payload = encode_axes(
                    row["gyro_x_dps"],
                    row["gyro_y_dps"],
                    row["gyro_z_dps"]
                )

                accel_message = can.Message(
                    arbitration_id=ACCEL_CAN_ID,
                    data=accel_payload,
                    is_extended_id=False
                )

                gyro_message = can.Message(
                    arbitration_id=GYRO_CAN_ID,
                    data=gyro_payload,
                    is_extended_id=False
                )

                bus.send(accel_message)
                bus.send(gyro_message)

                writer.writerow([
                    row["time_seconds"],
                    "0x201",
                    accel_payload.hex(),
                    "SENT"
                ])

                writer.writerow([
                    row["time_seconds"],
                    "0x202",
                    gyro_payload.hex(),
                    "SENT"
                ])

                sent += 2

                if sent % 200 == 0:
                    log.flush()
                    print("Frames transmitted:", sent)

                time.sleep(0.01)

    print("\nIMU CAN transmission completed.")
    print("Total frames transmitted:", sent)
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    main()
