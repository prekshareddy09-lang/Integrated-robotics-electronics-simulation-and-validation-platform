
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


BASE = Path(__file__).resolve().parents[1]
RESULTS = BASE / "results"
IMU_RESULTS = BASE / "imu_sensor" / "results"
CAN_RESULTS = BASE / "can_communication" / "results"
REPORTS = BASE / "reports"

REPORT_FILE = REPORTS / "system_validation_report.csv"
DASHBOARD_FILE = REPORTS / "system_validation_dashboard.png"


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)

    battery = pd.read_csv(
        RESULTS / "battery_discharge_results.csv"
    )
    buck = pd.read_csv(
        RESULTS / "closed_loop_regulation_results.csv"
    )
    imu = pd.read_csv(
        IMU_RESULTS / "imu_sensor_data.csv"
    )
    faults = pd.read_csv(
        RESULTS / "battery_fault_injection_results.csv"
    )
    can_report = pd.read_csv(
        CAN_RESULTS / "imu_can_validation_report.csv"
    )
    source_report = pd.read_csv(
        CAN_RESULTS / "imu_source_validation_report.csv"
    )

    checks = []

    def add_check(name, passed, details):
        checks.append({
            "subsystem": name.split(":")[0],
            "test": name,
            "result": "PASS" if passed else "FAIL",
            "details": str(details)
        })

    # --------------------------------------------------
    # 1. BATTERY VALIDATION
    # --------------------------------------------------

    min_voltage = battery["terminal_voltage_volts"].min()
    max_current = battery["current_amps"].max()
    final_soc = battery["soc_percent"].iloc[-1]
    final_status = str(
        battery["protection_status"].iloc[-1]
    ).upper()
    final_faults = str(battery["faults"].iloc[-1]).upper()

    soc_monotonic = (
        battery["soc_percent"].diff().dropna() <= 1e-9
    ).all()

    add_check(
        "Battery: SOC decreases consistently",
        soc_monotonic,
        f"Final SOC = {final_soc:.2f}%"
    )

    add_check(
        "Battery: Undervoltage cutoff reached",
        abs(min_voltage - 9.0) <= 0.02,
        f"Minimum terminal voltage = {min_voltage:.3f} V"
    )

    add_check(
        "Battery: Current within protection limit",
        max_current <= 2.5,
        f"Maximum current = {max_current:.3f} A; limit = 2.5 A"
    )

    add_check(
        "Battery: Final protection status",
        final_status == "FAULT" and "UNDERVOLTAGE" in final_faults,
        f"Status = {final_status}; faults = {final_faults}"
    )

    # --------------------------------------------------
    # 2. BUCK CONVERTER VALIDATION
    # --------------------------------------------------

    buck_pass = (
        buck["status"].astype(str).str.upper().eq("PASS").all()
    )

    max_buck_error = (
        buck["output_voltage"] - 5.0
    ).abs().max()

    add_check(
        "Buck: Regulation at all input voltages",
        len(buck) == 4 and buck_pass,
        f"{len(buck)} operating points; maximum error = "
        f"{max_buck_error:.6f} V"
    )

    add_check(
        "Buck: Output within 10 mV of target",
        max_buck_error <= 0.01,
        f"Target = 5.000 V; maximum error = {max_buck_error:.6f} V"
    )

    # --------------------------------------------------
    # 3. BATTERY FAULT INJECTION
    # --------------------------------------------------

    expected_faults = {
        "NORMAL_OPERATION": "NORMAL",
        "UNDERVOLTAGE_FAULT": "FAULT",
        "OVERCURRENT_FAULT": "FAULT",
        "MULTIPLE_FAULT": "FAULT"
    }

    fault_results = {}

    for _, row in faults.iterrows():
        scenario = str(row["scenario"])
        actual = str(row["protection_status"]).upper()
        expected = expected_faults.get(scenario)

        fault_results[scenario] = (
            expected is not None and actual == expected
        )

    all_faults_detected = (
        len(fault_results) == len(expected_faults)
        and all(fault_results.values())
    )

    add_check(
        "Fault injection: All scenarios classified",
        all_faults_detected,
        f"Scenario results = {fault_results}"
    )

    # --------------------------------------------------
    # 4. IMU ESTIMATION VALIDATION
    # --------------------------------------------------

    roll_rmse = np.sqrt(np.mean(
        (imu["filtered_roll_deg"] - imu["true_roll_deg"]) ** 2
    ))

    pitch_rmse = np.sqrt(np.mean(
        (imu["filtered_pitch_deg"] - imu["true_pitch_deg"]) ** 2
    ))

    add_check(
        "IMU: Roll estimation accuracy",
        roll_rmse < 1.0,
        f"Roll RMSE = {roll_rmse:.4f} degrees; limit = 1 degree"
    )

    add_check(
        "IMU: Pitch estimation accuracy",
        pitch_rmse < 1.0,
        f"Pitch RMSE = {pitch_rmse:.4f} degrees; limit = 1 degree"
    )

    add_check(
        "IMU: Sample count",
        len(imu) == 2000,
        f"Samples = {len(imu)}"
    )

    # --------------------------------------------------
    # 5. CAN COMMUNICATION VALIDATION
    # --------------------------------------------------

    can_integrity_pass = (
        len(can_report) == 8
        and can_report["result"].astype(str).str.upper().eq("PASS").all()
    )

    add_check(
        "CAN: Telemetry integrity",
        can_integrity_pass,
        f"{len(can_report)} validation checks"
    )

    source_pass = (
        source_report["status"].astype(str).str.upper().eq("PASS").all()
        and (
            source_report["max_error"]
            <= source_report["tolerance"]
        ).all()
    )

    add_check(
        "CAN: Source-to-receiver accuracy",
        source_pass,
        f"Maximum source error = "
        f"{source_report['max_error'].max():.7f}"
    )

    # --------------------------------------------------
    # 6. SAVE SYSTEM VALIDATION REPORT
    # --------------------------------------------------

    report = pd.DataFrame(checks)
    report.to_csv(REPORT_FILE, index=False)

    passed = int((report["result"] == "PASS").sum())
    failed = int((report["result"] == "FAIL").sum())

    # --------------------------------------------------
    # 7. ENGINEERING DASHBOARD
    # --------------------------------------------------

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))

    # Battery SOC
    axes[0, 0].plot(
        battery["time_hours"],
        battery["soc_percent"],
        label="Battery SOC"
    )
    axes[0, 0].set_title("Battery State of Charge")
    axes[0, 0].set_xlabel("Time (hours)")
    axes[0, 0].set_ylabel("SOC (%)")
    axes[0, 0].grid(True)

        # Buck regulation error in millivolts
    buck_error_mv = (
        buck["output_voltage"] - 5.0
    ) * 1000

    axes[0, 1].plot(
        buck["input_voltage"],
        buck_error_mv,
        marker="o"
    )

    axes[0, 1].axhline(
        0,
        linestyle="--",
        label="Ideal regulation"
    )

    axes[0, 1].set_title("Buck Converter Regulation Error")
    axes[0, 1].set_xlabel("Input voltage (V)")
    axes[0, 1].set_ylabel("Output error (mV)")
    axes[0, 1].grid(True)
    axes[0, 1].legend()

    # Roll estimation
    axes[1, 0].plot(
        imu["time_seconds"],
        imu["true_roll_deg"],
        label="True roll"
    )
    axes[1, 0].plot(
        imu["time_seconds"],
        imu["filtered_roll_deg"],
        label="Estimated roll",
        alpha=0.8
    )
    axes[1, 0].set_title(f"Roll Estimation (RMSE {roll_rmse:.3f}°)")
    axes[1, 0].set_xlabel("Time (s)")
    axes[1, 0].set_ylabel("Angle (degrees)")
    axes[1, 0].grid(True)
    axes[1, 0].legend()

    # Pitch estimation
    axes[1, 1].plot(
        imu["time_seconds"],
        imu["true_pitch_deg"],
        label="True pitch"
    )
    axes[1, 1].plot(
        imu["time_seconds"],
        imu["filtered_pitch_deg"],
        label="Estimated pitch",
        alpha=0.8
    )
    axes[1, 1].set_title(f"Pitch Estimation (RMSE {pitch_rmse:.3f}°)")
    axes[1, 1].set_xlabel("Time (s)")
    axes[1, 1].set_ylabel("Angle (degrees)")
    axes[1, 1].grid(True)
    axes[1, 1].legend()

    # Roll estimation
    axes[1, 0].plot(
        imu["time_seconds"],
        imu["true_roll_deg"],
        label="True roll"
    )
    axes[1, 0].plot(
        imu["time_seconds"],
        imu["filtered_roll_deg"],
        label="Estimated roll",
        alpha=0.8
    )
    axes[1, 0].set_title(f"Roll Estimation (RMSE {roll_rmse:.3f}°)")
    axes[1, 0].set_xlabel("Time (s)")
    axes[1, 0].set_ylabel("Angle (degrees)")
    axes[1, 0].grid(True)
    axes[1, 0].legend()

    # Pitch estimation
    axes[1, 1].plot(
        imu["time_seconds"],
        imu["true_pitch_deg"],
        label="True pitch"
    )
    axes[1, 1].plot(
        imu["time_seconds"],
        imu["filtered_pitch_deg"],
        label="Estimated pitch",
        alpha=0.8
    )
    axes[1, 1].set_title(f"Pitch Estimation (RMSE {pitch_rmse:.3f}°)")
    axes[1, 1].set_xlabel("Time (s)")
    axes[1, 1].set_ylabel("Angle (degrees)")
    axes[1, 1].grid(True)
    axes[1, 1].legend()

    fig.suptitle(
        f"Autonomous Robotics System Validation | "
        f"{passed} PASS / {failed} FAIL",
        fontsize=14
    )
    fig.tight_layout()
    fig.savefig(DASHBOARD_FILE, dpi=160)
    plt.close(fig)

    # --------------------------------------------------
    # 8. PRINT SUMMARY
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("AUTONOMOUS ROBOTICS SYSTEM VALIDATION")
    print("=" * 65)

    print(report.to_string(index=False))

    print("\n" + "=" * 65)
    print(f"Total checks : {len(report)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")
    print(f"Overall      : {'PASS' if failed == 0 else 'FAIL'}")

    print("\nEngineering metrics:")
    print(f"Battery minimum voltage : {min_voltage:.3f} V")
    print(f"Battery maximum current : {max_current:.3f} A")
    print(f"Final battery SOC       : {final_soc:.2f}%")
    print(f"Buck maximum error      : {max_buck_error:.6f} V")
    print(f"IMU roll RMSE           : {roll_rmse:.4f} degrees")
    print(f"IMU pitch RMSE          : {pitch_rmse:.4f} degrees")

    print("\nGenerated files:")
    print(REPORT_FILE)
    print(DASHBOARD_FILE)

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
