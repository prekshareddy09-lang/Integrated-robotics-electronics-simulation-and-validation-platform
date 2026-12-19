
import struct
import pytest

from can_communication.ecu.power_ecu import (
    encode_battery_message,
    encode_protection_message,
)
from can_communication.ecu.sensor_ecu import (
    decode_battery,
    decode_protection,
)


# -------------------------------------------------
# BATTERY MESSAGE TESTS - CAN ID 0x101
# -------------------------------------------------

def test_battery_encoding_payload_length():
    row = {
        "terminal_voltage_volts": 12.528,
        "current_amps": 0.8,
        "soc_percent": 100.0,
    }

    payload = encode_battery_message(row)

    assert len(payload) == 8


def test_battery_encoding_values():
    row = {
        "terminal_voltage_volts": 12.528,
        "current_amps": 0.8,
        "soc_percent": 100.0,
    }

    payload = encode_battery_message(row)
    decoded = decode_battery(payload)

    assert decoded["voltage_volts"] == 12.528
    assert decoded["current_amps"] == 0.8
    assert decoded["soc_percent"] == 100.0


def test_battery_round_trip():
    row = {
        "terminal_voltage_volts": 11.1,
        "current_amps": 1.25,
        "soc_percent": 75.5,
    }

    decoded = decode_battery(encode_battery_message(row))

    assert decoded["voltage_volts"] == 11.1
    assert decoded["current_amps"] == 1.25
    assert decoded["soc_percent"] == 75.5


def test_battery_invalid_payload_length():
    with pytest.raises(struct.error):
        decode_battery(b"\x01\x02")


# -------------------------------------------------
# PROTECTION MESSAGE TESTS - CAN ID 0x102
# -------------------------------------------------

def test_normal_protection_message():
    row = {
        "protection_status": "NORMAL",
        "faults": "",
    }

    payload = encode_protection_message(row)
    decoded = decode_protection(payload)

    assert len(payload) == 8
    assert decoded["protection_status"] == "NORMAL"
    assert decoded["undervoltage"] is False
    assert decoded["overcurrent"] is False


def test_undervoltage_fault_encoding():
    row = {
        "protection_status": "FAULT",
        "faults": "UNDERVOLTAGE",
    }

    decoded = decode_protection(
        encode_protection_message(row)
    )

    assert decoded["protection_status"] == "FAULT"
    assert decoded["undervoltage"] is True
    assert decoded["overcurrent"] is False


def test_overcurrent_fault_encoding():
    row = {
        "protection_status": "FAULT",
        "faults": "OVERCURRENT",
    }

    decoded = decode_protection(
        encode_protection_message(row)
    )

    assert decoded["protection_status"] == "FAULT"
    assert decoded["undervoltage"] is False
    assert decoded["overcurrent"] is True


def test_multiple_fault_encoding():
    row = {
        "protection_status": "FAULT",
        "faults": "UNDERVOLTAGE,OVERCURRENT",
    }

    decoded = decode_protection(
        encode_protection_message(row)
    )

    assert decoded["protection_status"] == "FAULT"
    assert decoded["undervoltage"] is True
    assert decoded["overcurrent"] is True


def test_protection_invalid_payload_length():
    with pytest.raises(struct.error):
        decode_protection(b"\x00\x00")


# -------------------------------------------------
# PROTOCOL REGRESSION
# -------------------------------------------------

def test_battery_payload_byte_order():
    row = {
        "terminal_voltage_volts": 12.528,
        "current_amps": 0.8,
        "soc_percent": 100.0,
    }

    payload = encode_battery_message(row)

    voltage, current, soc = struct.unpack("<HHH", payload[:6])

    assert voltage == 12528
    assert current == 800
    assert soc == 10000


def test_protection_fault_bit_positions():
    row = {
        "protection_status": "FAULT",
        "faults": "UNDERVOLTAGE,OVERCURRENT",
    }

    payload = encode_protection_message(row)

    assert payload[0] == 1
    assert payload[1] == 3
