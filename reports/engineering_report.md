# Autonomous Robotics Electrical & Electronics Systems Design, Simulation and Validation Platform

## 1. Abstract

This project presents an integrated software-based engineering platform for modelling, simulating, and validating electrical and electronic subsystems used in autonomous robotics.

The platform combines a lithium-ion battery model, DC-DC buck converter simulation, six-axis inertial measurement unit (IMU) modelling, complementary-filter-based sensor fusion, virtual electronic control unit (ECU) communication over CAN, fault injection, and automated system-level validation.

The objective is to demonstrate an engineering workflow that connects power-system modelling, circuit simulation, sensor processing, communication protocols, and verification.

All reported results were obtained using software simulation and virtual communication. Physical hardware testing has not been performed.

## 2. Project Objectives

- Model battery discharge behaviour and protection conditions.
- Simulate DC-DC power conversion and analyse output regulation.
- Generate and process six-axis IMU sensor data.
- Implement orientation estimation using a complementary filter.
- Develop virtual ECU communication using SocketCAN.
- Validate CAN message encoding, decoding, and telemetry integrity.
- Perform fault injection and automated system-level testing.
- Generate engineering plots and validation reports.

## 3. System Architecture

The platform consists of five integrated subsystems:

1. Battery management and protection.
2. DC-DC buck converter simulation.
3. IMU modelling and sensor fusion.
4. CAN communication and virtual ECUs.
5. Automated system validation and reporting.

The architecture is documented in `docs/system_architecture.md`.

## 4. Battery Management and Protection

### 4.1 Model Configuration

| Parameter | Value |
|---|---:|
| Battery configuration | 3S Li-ion |
| Nominal voltage | 11.1 V |
| Maximum voltage | 12.6 V |
| Cutoff voltage | 9.0 V |
| Capacity | 2.5 Ah |
| Modelled pack internal resistance | 0.09 Ω |
| Initial state of charge | 100% |

### 4.2 Implementation

The battery model calculates state of charge using Coulomb counting. Terminal voltage is estimated from the open-circuit voltage and load-dependent internal voltage drop.

Protection logic monitors undervoltage and overcurrent conditions.

### 4.3 Results

| Metric | Simulated result |
|---|---:|
| Initial energy | 27.75 Wh |
| Discharge duration | 2.483 hours |
| Final SOC | 1.20% |
| Minimum terminal voltage | 9.000 V |
| Maximum load current | 2.000 A |
| Maximum load power | 21.52 W |
| Final protection state | Undervoltage fault |

The model reached its configured undervoltage threshold, demonstrating the intended protection response under the simulated load profile.

## 5. DC-DC Buck Converter Simulation

### 5.1 Circuit Design

An ngspice switching-converter model was developed with:

- PWM-controlled switching element.
- Freewheeling diode.
- Inductor and output capacitor.
- Resistive output load.
- Transient simulation and output measurement.

The nominal design objective was conversion to a regulated 5 V output.

### 5.2 Fixed-Duty Baseline

The initial fixed-duty simulation demonstrated that a constant PWM duty cycle does not maintain a constant 5 V output across the battery voltage range.

| Input voltage | Simulated output voltage |
|---|---:|
| 9.0 V | 3.6895 V |
| 10.5 V | 4.3505 V |
| 12.0 V | 5.0118 V |
| 12.6 V | 5.2765 V |

### 5.3 Automated Duty-Cycle Tuning

An offline automated tuning routine was implemented using repeated ngspice simulations and a bisection search to identify a duty cycle for each input-voltage operating point.

| Input voltage | Tuned duty cycle | Output voltage |
|---|---:|---:|
| 9.0 V | 58.4089% | 4.999996 V |
| 10.5 V | 50.4342% | 5.000012 V |
| 12.0 V | 44.3753% | 4.999997 V |
| 12.6 V | 42.3407% | 5.000010 V |

Maximum absolute output error was approximately 0.000012 V across the four simulated operating points.

This is offline simulation-based duty-cycle tuning, not a continuously operating physical feedback controller.

### 5.4 Nominal Converter Analysis

At a 12 V input, the nominal simulation produced:

| Metric | Result |
|---|---:|
| Average output voltage | 5.0118 V |
| Output voltage ripple | 9.3449 mV |
| Average input power | 5.3821 W |
| Average output power | 5.0236 W |
| Estimated simulation efficiency | 93.34% |

These values describe the configured ngspice model and its assumptions.

## 6. IMU Modelling and Sensor Fusion

### 6.1 Sensor Model

A six-axis IMU model was implemented using synthetic accelerometer and gyroscope data.

| Parameter | Value |
|---|---:|
| Accelerometer axes | X, Y, Z |
| Gyroscope axes | X, Y, Z |
| Sampling frequency | 100 Hz |
| Simulation duration | 20 seconds |
| Number of samples | 2,000 |
| Complementary filter coefficient | 0.98 |

Sensor bias and measurement noise were included in the simulated signals.

### 6.2 Orientation Estimation

A complementary filter combines accelerometer-derived orientation estimates with gyroscope-based angular integration to estimate roll and pitch.

### 6.3 Results

| Metric | Result |
|---|---:|
| Roll RMSE | 0.2611° |
| Pitch RMSE | 0.5631° |

Both errors were below the configured 1-degree validation threshold.

These results are based on synthetic sensor data and the known simulated reference orientation.

## 7. CAN Communication and Virtual ECUs

### 7.1 Communication Architecture

Linux SocketCAN and a virtual CAN interface (`vcan0`) were used to implement communication between software-based ECU prototypes.

The architecture includes:

- Power ECU telemetry transmitter.
- Sensor ECU receiver.
- IMU telemetry transmitter.
- IMU CAN receiver.
- CAN fault-injection module.

### 7.2 Message Design

| CAN ID | Message |
|---|---|
| 0x101 | Battery voltage, current and SOC |
| 0x102 | Protection status and fault flags |
| 0x201 | Accelerometer X, Y and Z |
| 0x202 | Gyroscope X, Y and Z |

IMU axis values were encoded as signed 16-bit integers with a scale factor of 1,000 and decoded at the receiver.

### 7.3 Communication Validation

- 2,000 accelerometer frames transmitted.
- 2,000 gyroscope frames transmitted.
- 4,000 total IMU CAN frames received.
- 8/8 IMU CAN integrity checks passed.
- Maximum source-to-receiver error was approximately 0.0004999 in the transmitted measurement units.

The virtual CAN setup validates software message handling and communication logic. It does not establish physical CAN transceiver performance or hardware bus timing.

## 8. Fault Injection and Protection Validation

Fault scenarios were simulated to evaluate protection and communication behaviour.

| Scenario | Simulated condition | Expected classification |
|---|---|---|
| Normal operation | 11.1 V, 1.0 A | Normal |
| Undervoltage | 8.5 V, 1.0 A | Undervoltage fault |
| Overcurrent | 11.1 V, 3.0 A | Overcurrent fault |
| Multiple faults | 8.5 V, 3.0 A | Multiple fault |

All four scenarios were classified as expected by the software validation logic.

## 9. Automated Testing and System Validation

Pytest was used for automated unit and integration testing.

### 9.1 Test Results

- 28 automated pytest tests passed.
- 8/8 IMU CAN integrity checks passed.
- Source-to-receiver data accuracy passed.
- 12/12 integrated system validation checks passed.

### 9.2 Integrated Validation Metrics

| Validation item | Result |
|---|---|
| Battery SOC behaviour | PASS |
| Battery undervoltage cutoff | PASS |
| Battery current protection limit | PASS |
| Battery final protection state | PASS |
| Buck regulation across four inputs | PASS |
| Buck output accuracy | PASS |
| Fault scenario classification | PASS |
| IMU roll estimation | PASS |
| IMU pitch estimation | PASS |
| IMU sample count | PASS |
| CAN telemetry integrity | PASS |
| CAN source-to-receiver accuracy | PASS |

**Overall integrated validation: 12 passed, 0 failed.**

## 10. Software and Tools

| Area | Tools |
|---|---|
| Programming | Python |
| Circuit simulation | ngspice |
| CAN communication | SocketCAN, python-can, can-utils |
| Numerical analysis | NumPy, SciPy |
| Data handling | Pandas |
| Plotting | Matplotlib |
| Automated testing | pytest |
| Operating system | Ubuntu 22.04 |

## 11. Engineering Limitations

The current implementation is a software simulation and validation platform.

- Battery characteristics are represented by a mathematical model.
- Converter behaviour is evaluated through an ngspice simulation.
- Duty-cycle tuning is performed offline using repeated simulations.
- IMU data is synthetically generated.
- CAN communication uses a virtual interface.
- ECU implementations are software prototypes.
- No physical PCB has been fabricated or tested.
- No physical battery, converter, IMU, or CAN hardware validation has been performed.
- Thermal, EMI/EMC, component-tolerance, and real-world environmental validation remain future work.

## 12. Future Development

1. Design a two-layer robotics power distribution and monitoring PCB in KiCad.
2. Develop hardware-oriented ECU firmware prototypes.
3. Integrate physical battery monitoring and sensor interfaces.
4. Evaluate real CAN transceivers and communication timing.
5. Perform hardware-in-the-loop testing.
6. Extend protection logic, fault diagnosis, and regression coverage.

## 13. Conclusion

This project demonstrates an integrated engineering workflow covering battery modelling, power-converter simulation, inertial sensor processing, virtual ECU communication, fault injection, and automated validation.

The implementation connects individual electrical and electronic subsystems through software interfaces and verifies their behaviour using repeatable simulations and automated tests.

The resulting platform provides a foundation for subsequent PCB development and physical hardware integration.
