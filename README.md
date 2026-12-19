# Autonomous Robotics Electrical & Electronics Systems Design, Simulation and Validation Platform

## Project Overview

An integrated software-based engineering platform for modelling, simulating, and validating electrical and electronic subsystems used in autonomous robotics.

The project combines battery management, DC-DC power conversion, inertial sensing, virtual ECU communication, CAN protocol validation, fault injection, and automated system-level verification.

All results are generated using software simulation and virtual communication environments. No physical hardware testing is claimed.

## System Architecture

The platform integrates five major engineering subsystems:

1. Battery Management and Protection
2. DC-DC Buck Converter Design and Simulation
3. Six-Axis IMU Modelling and Sensor Fusion
4. CAN-Based Virtual ECU Communication
5. Automated System Validation and Reporting

Refer to `docs/system_architecture.md` for the system architecture.

## Technical Modules

### 1. Battery Management System

- Modelled a 3S Li-ion battery pack with 11.1 V nominal voltage and 2.5 Ah capacity.
- Implemented state-of-charge estimation using Coulomb counting.
- Modelled load-dependent terminal voltage and power.
- Implemented undervoltage and overcurrent protection.
- Generated battery discharge data and fault-injection results.

### 2. DC-DC Buck Converter

- Developed an ngspice switching-converter simulation.
- Modelled PWM switching, inductor, freewheeling diode, output capacitor, and load.
- Analysed output voltage, ripple, inductor current, and conversion efficiency.
- Implemented automated offline duty-cycle tuning across multiple battery input voltages.
- Generated transient and regulation analysis plots.

### 3. IMU Modelling and Sensor Fusion

- Generated synthetic six-axis accelerometer and gyroscope data.
- Modelled sensor bias and measurement noise.
- Implemented complementary-filter-based roll and pitch estimation.
- Evaluated estimation accuracy using RMSE.
- Generated sensor and orientation-estimation plots.

### 4. CAN Communication and Virtual ECUs

- Configured a Linux SocketCAN virtual interface (`vcan0`).
- Implemented Power ECU and Sensor ECU communication prototypes in Python.
- Encoded and decoded battery, protection, accelerometer, and gyroscope messages.
- Implemented CAN fault-injection scenarios.
- Transmitted and received 4,000 simulated IMU CAN frames.
- Validated source-to-received data accuracy.

### 5. Automated Validation

- Developed automated unit and integration tests using pytest.
- Validated battery protection, CAN message encoding, fault handling, and IMU telemetry.
- Compared transmitted and received sensor data.
- Generated system-level validation reports and dashboard plots.

## Tools and Technologies

- **Programming:** Python
- **Electronics Simulation:** ngspice
- **Communication:** Linux SocketCAN, python-can, can-utils
- **Data Analysis:** NumPy, SciPy, Pandas
- **Visualisation:** Matplotlib
- **Testing:** pytest
- **Operating System:** Ubuntu 22.04

## Validation Results

- 28 automated pytest tests passed.
- 4,000 simulated IMU CAN frames transmitted and received.
- 8/8 IMU CAN integrity checks passed.
- Source-to-CAN maximum quantisation error remained within the specified tolerance.
- 12/12 integrated system checks passed in the reported simulation.
- Buck converter regulation was evaluated at four input-voltage conditions.

## Repository Structure

```text
autonomous_robotics_electronics/
├── battery_management/
├── power_electronics/
├── imu_sensor/
├── can_communication/
├── embedded_firmware/
├── pcb_design/
├── sensor_fusion/
├── automation/
├── reports/
├── results/
└── docs/
```

## Engineering Scope and Limitations

This project is currently a software-based simulation and validation platform.

- Battery behaviour is modelled mathematically.
- Buck converter behaviour is simulated using ngspice.
- IMU measurements are synthetically generated.
- CAN communication uses a Linux virtual CAN interface.
- ECU communication prototypes execute in the software environment.
- Physical PCB design, fabrication, hardware bring-up, and real sensor testing are not yet completed.

## Future Work

- Design a two-layer power distribution and monitoring PCB using KiCad.
- Develop hardware-oriented ECU firmware prototypes.
- Integrate physical sensors and power electronics.
- Perform hardware-in-the-loop testing.
- Extend system-level fault diagnosis and validation coverage.

## Project Objective

To demonstrate practical understanding of robotics electrical and electronic systems through subsystem modelling, circuit simulation, communication protocol implementation, fault analysis, and automated engineering validation.
