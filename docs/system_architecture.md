
# Autonomous Robotics Electrical & Electronics Systems
## System Architecture

### 1. Project Overview

This project is a software-based robotics electronics design,
simulation and validation platform.

It models battery behaviour, power conversion, inertial sensing,
sensor fusion, ECU communication and fault detection.

The subsystems are simulated and validated using Python,
ngspice and Linux SocketCAN virtual CAN.

### 2. System Architecture

```mermaid
flowchart TB
    BAT["3S Li-ion Battery Model"]
    BMS["Battery Monitoring and Protection"]
    CSV["Battery Discharge CSV"]

    BUCK["DC-DC Buck Converter"]
    NG["ngspice Simulation"]
    DUTY["Automated Duty-Cycle Tuning"]
    REG["5 V Regulation Results"]

    IMU["Six-Axis IMU Simulation"]
    FUSION["Complementary Filter"]
    IMUDATA["IMU Sensor Dataset"]

    POWER["Power ECU"]
    SENSOR["Sensor ECU"]
    CAN["SocketCAN Virtual Bus (vcan0)"]
    FAULT["CAN Fault Injection"]
    IMUTX["IMU CAN Transmitter"]
    IMURX["IMU CAN Receiver"]

    VALID["Automated Validation"]
    REPORT["CSV Reports and Engineering Plots"]

    BAT --> BMS
    BMS --> CSV
    CSV --> POWER

    BUCK --> NG
    NG --> DUTY
    DUTY --> REG

    IMU --> FUSION
    FUSION --> IMUDATA
    IMUDATA --> IMUTX
    IMUTX --> CAN
    CAN --> IMURX

    POWER --> CAN
    FAULT --> CAN
    CAN --> SENSOR

    CSV --> VALID
    REG --> VALID
    IMUDATA --> VALID
    IMURX --> VALID
    SENSOR --> VALID

    VALID --> REPORT
```

### 3. Subsystem Description

#### 3.1 Battery Management

- Simulated 3S lithium-ion battery pack.
- State-of-charge estimation using coulomb counting.
- Terminal-voltage calculation using internal resistance.
- Undervoltage and overcurrent protection.
- Battery discharge and fault-injection analysis.

#### 3.2 Power Electronics

- PWM-controlled buck converter model.
- ngspice transient simulation.
- Output voltage and inductor current analysis.
- Automated duty-cycle tuning at multiple input voltages.
- Regulation performance evaluation.

Note: Duty-cycle tuning is performed through repeated simulations.
It is not a continuously operating hardware feedback controller.

#### 3.3 IMU and Sensor Fusion

- Simulated three-axis accelerometer.
- Simulated three-axis gyroscope.
- Sensor bias and noise modelling.
- Complementary filter for roll and pitch estimation.
- RMSE-based estimation accuracy evaluation.

#### 3.4 ECU and CAN Communication

- Power ECU battery telemetry.
- Sensor ECU message reception and decoding.
- CAN identifiers and payload encoding.
- SocketCAN virtual interface.
- Fault injection and message validation.
- IMU telemetry transmission and reception.

#### 3.5 System Validation

- Battery model and protection tests.
- Buck converter regulation checks.
- IMU estimation accuracy checks.
- CAN payload integrity checks.
- Source-to-receiver data accuracy checks.
- Integrated PASS/FAIL report generation.

### 4. Software and Tools

| Tool | Application |
|---|---|
| Python | Modelling and automation |
| NumPy | Numerical computation |
| Pandas | CSV data analysis |
| Matplotlib | Engineering plots |
| ngspice | Power converter simulation |
| SocketCAN | Virtual CAN communication |
| python-can | CAN message handling |
| pytest | Automated testing |
| KiCad | Planned PCB design |

### 5. Project Scope and Limitations

The current implementation is software-based.

- No physical battery pack was tested.
- No physical buck converter was fabricated.
- No physical IMU or CAN transceiver was connected.
- CAN communication uses a Linux virtual CAN interface.
- ECU functionality is implemented as software prototypes.
- PCB schematic and layout are planned as a future design activity.
- No physical PCB fabrication or hardware validation is claimed.

### 6. Validation Summary

- 28 automated pytest tests passed.
- 4,000 IMU CAN frames transmitted and received.
- 8/8 IMU CAN integrity checks passed.
- 2,000 accelerometer and 2,000 gyroscope samples validated.
- Source-to-CAN maximum error remained within 0.00051 units.
- 12/12 integrated system checks passed.

These results apply to the current software simulation and
virtual communication environment.
