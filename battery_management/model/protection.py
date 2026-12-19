
# ==========================================
# BATTERY PROTECTION AND FAULT DETECTION
# ==========================================

UNDERVOLTAGE_LIMIT = 9.0
OVERCURRENT_LIMIT = 2.5


def check_battery_protection(voltage, current):

    faults = []

    if voltage <= UNDERVOLTAGE_LIMIT:
        faults.append("UNDERVOLTAGE")

    if current > OVERCURRENT_LIMIT:
        faults.append("OVERCURRENT")

    if faults:
        status = "FAULT"
    else:
        status = "NORMAL"

    return {
        "status": status,
        "faults": faults
    }
