from battery_management.model.protection import check_battery_protection


def test_normal_battery_operation():
    result = check_battery_protection(11.1, 1.0)
    assert result["status"] == "NORMAL"
    assert result["faults"] == []


def test_undervoltage_detection():
    result = check_battery_protection(8.5, 1.0)
    assert result["status"] == "FAULT"
    assert "UNDERVOLTAGE" in result["faults"]


def test_overcurrent_detection():
    result = check_battery_protection(11.1, 3.0)
    assert result["status"] == "FAULT"
    assert "OVERCURRENT" in result["faults"]


def test_multiple_fault_detection():
    result = check_battery_protection(8.5, 3.0)
    assert result["status"] == "FAULT"
    assert "UNDERVOLTAGE" in result["faults"]
    assert "OVERCURRENT" in result["faults"]


def test_voltage_at_cutoff_boundary():
    result = check_battery_protection(9.0, 1.0)
    assert result["status"] == "FAULT"
    assert "UNDERVOLTAGE" in result["faults"]


def test_current_at_limit_boundary():
    result = check_battery_protection(11.1, 2.5)
    assert result["status"] == "NORMAL"
    assert result["faults"] == []
