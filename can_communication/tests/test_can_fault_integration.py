
import can
import pytest

from battery_management.model.protection import (
    check_battery_protection
)

from can_communication.ecu.power_ecu import (
    encode_protection_message
)

from can_communication.ecu.sensor_ecu import (
    decode_protection
)


@pytest.mark.parametrize(
    "scenario,voltage,current,expected_uv,expected_oc",
    [
        ("NORMAL", 11.1, 1.0, False, False),
        ("UNDERVOLTAGE", 8.5, 1.0, True, False),
        ("OVERCURRENT", 11.1, 3.0, False, True),
        ("MULTIPLE", 8.5, 3.0, True, True),
    ]
)
def test_can_fault_transmission_and_reception(
    scenario,
    voltage,
    current,
    expected_uv,
    expected_oc
):
    try:
        rx_bus = can.Bus(
            interface="socketcan",
            channel="vcan0"
        )

        tx_bus = can.Bus(
            interface="socketcan",
            channel="vcan0"
        )

    except Exception as exc:
        pytest.skip(f"vcan0 unavailable: {exc}")

    try:
        protection = check_battery_protection(
            voltage,
            current
        )

        payload = encode_protection_message({
            "protection_status": protection["status"],
            "faults": ",".join(protection["faults"])
        })

        tx_message = can.Message(
            arbitration_id=0x102,
            data=payload,
            is_extended_id=False
        )

        tx_bus.send(tx_message)

        rx_message = rx_bus.recv(timeout=2.0)

        assert rx_message is not None, (
            f"{scenario}: no CAN frame received"
        )

        assert rx_message.arbitration_id == 0x102
        assert not rx_message.is_extended_id
        assert len(rx_message.data) == 8

        decoded = decode_protection(rx_message.data)

        assert decoded["protection_status"] == protection["status"]
        assert decoded["undervoltage"] == expected_uv
        assert decoded["overcurrent"] == expected_oc

    finally:
        rx_bus.shutdown()
        tx_bus.shutdown()

