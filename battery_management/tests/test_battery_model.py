
import pytest

from battery_management.model.battery_model import (
    get_open_circuit_voltage,
    get_load_current
)


def test_full_charge_voltage():
    voltage = get_open_circuit_voltage(100)
    assert voltage == pytest.approx(12.6)


def test_empty_battery_voltage():
    voltage = get_open_circuit_voltage(0)
    assert voltage == pytest.approx(9.0)


def test_voltage_increases_with_soc():
    low_voltage = get_open_circuit_voltage(20)
    high_voltage = get_open_circuit_voltage(80)

    assert high_voltage > low_voltage


def test_normal_load_current():
    current = get_load_current(100)
    assert current == pytest.approx(0.8)


def test_motor_load_current():
    current = get_load_current(2000)
    assert current == pytest.approx(1.8)


def test_high_motor_load_current():
    current = get_load_current(6800)
    assert current == pytest.approx(2.0)


def test_load_returns_to_normal():
    current = get_load_current(7500)
    assert current == pytest.approx(0.8)
