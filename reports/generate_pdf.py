
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image,
    Table, TableStyle, PageBreak, KeepTogether
)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "reports" / "Autonomous_Robotics_Engineering_Report.pdf"

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=19 * mm,
    bottomMargin=19 * mm,
    title="Autonomous Robotics Electrical and Electronics Engineering Report",
    author="Engineering Project Report",
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=23,
    leading=29, alignment=TA_CENTER, spaceAfter=18
))
styles.add(ParagraphStyle(
    name="CoverSub", parent=styles["Normal"],
    fontSize=12, leading=18, alignment=TA_CENTER,
    textColor=colors.HexColor("#455468")
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading1"],
    fontSize=16, leading=20, spaceBefore=12,
    spaceAfter=9, textColor=colors.HexColor("#17365D")
))
styles.add(ParagraphStyle(
    name="Subsection", parent=styles["Heading2"],
    fontSize=11.5, leading=15, spaceBefore=9,
    spaceAfter=5, textColor=colors.HexColor("#24527A")
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontSize=9, leading=13, spaceAfter=7
))
styles.add(ParagraphStyle(
    name="SmallNote", parent=styles["BodyText"],
    fontSize=8, leading=11, textColor=colors.HexColor("#555555")
))

story = []

def para(text, style="BodyCustom"):
    story.append(Paragraph(text, styles[style]))

def heading(text):
    para(text, "Section")

def subheading(text):
    para(text, "Subsection")

def bullet(text):
    para("&bull;&nbsp; " + text)

def table(headers, rows, widths=None):
    data = [[Paragraph(str(x), styles["BodyCustom"]) for x in headers]]
    for row in rows:
        data.append([
            Paragraph(str(x), styles["BodyCustom"]) for x in row
        ])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#AAB7C4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

def plot(relative_path, caption, width=165 * mm, height=90 * mm):
    path = ROOT / relative_path
    if not path.exists():
        para("Plot unavailable: " + escape(str(relative_path)), "SmallNote")
        return
    img = Image(str(path))
    img._restrictSize(width, height)
    img.hAlign = "CENTER"
    story.append(Spacer(1, 5))
    story.append(img)
    para(caption, "SmallNote")
    story.append(Spacer(1, 8))

def footer(canvas, document):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor("#C7D1DC"))
    canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#526171"))
    canvas.drawString(18 * mm, 9 * mm, "Autonomous Robotics Engineering Report")
    canvas.drawRightString(w - 18 * mm, 9 * mm, f"Page {document.page}")
    canvas.restoreState()

# COVER
story.append(Spacer(1, 37 * mm))
para("AUTONOMOUS ROBOTICS", "CoverTitle")
para("Electrical &amp; Electronics Systems Design,<br/>Simulation and Validation Platform", "CoverTitle")
story.append(Spacer(1, 12 * mm))
para("TECHNICAL ENGINEERING REPORT", "CoverSub")
story.append(Spacer(1, 18 * mm))
para(
    "Battery Management | Power Electronics | IMU Sensor Fusion<br/>"
    "Virtual ECU Communication | CAN Validation | System Testing",
    "CoverSub"
)
story.append(Spacer(1, 35 * mm))
para("<b>Project scope:</b> Software modelling, circuit simulation, "
     "virtual communication and automated validation.", "CoverSub")
story.append(Spacer(1, 8 * mm))
para("All reported results are from software simulation. "
     "No physical hardware testing is claimed.", "SmallNote")
story.append(PageBreak())

# ABSTRACT
heading("1. Abstract")
para(
    "This project presents an integrated software-based engineering platform "
    "for modelling, simulating and validating electrical and electronic "
    "subsystems used in autonomous robotics. It combines a lithium-ion "
    "battery model, ngspice buck-converter simulation, six-axis IMU modelling, "
    "complementary-filter orientation estimation, virtual ECU communication "
    "over SocketCAN, fault injection and automated system-level verification."
)
para(
    "The platform connects subsystem-level models through software interfaces "
    "and evaluates their behaviour using repeatable simulations, data analysis "
    "and automated tests. Physical hardware validation has not been performed."
)

heading("2. Project Objectives")
for item in [
    "Model battery discharge behaviour and undervoltage/overcurrent protection.",
    "Simulate DC-DC conversion and evaluate output regulation.",
    "Generate six-axis IMU data and estimate roll and pitch.",
    "Implement virtual ECU communication using CAN messages.",
    "Validate telemetry integrity and source-to-receiver accuracy.",
    "Perform fault injection and automated system-level testing.",
]:
    bullet(item)

heading("3. System Architecture")
para(
    "The integrated platform contains five main engineering areas: battery "
    "management, power conversion, inertial sensing, CAN-based virtual ECU "
    "communication, and automated validation/reporting."
)
para("The detailed architecture is maintained in docs/system_architecture.md.")
plot(
    "reports/system_validation_dashboard.png",
    "Figure 1. Integrated system validation dashboard."
)

heading("4. Battery Management and Protection")
subheading("4.1 Model configuration")
table(
    ["Parameter", "Value"],
    [
        ["Battery configuration", "3S Li-ion"],
        ["Nominal voltage", "11.1 V"],
        ["Maximum voltage", "12.6 V"],
        ["Cutoff voltage", "9.0 V"],
        ["Capacity", "2.5 Ah"],
        ["Pack internal resistance", "0.09 ohm"],
        ["Initial SOC", "100%"],
    ],
    [75 * mm, 85 * mm]
)
para(
    "The battery model estimates state of charge using Coulomb counting. "
    "Terminal voltage is calculated using an illustrative open-circuit "
    "voltage-versus-SOC curve and a load-dependent internal voltage drop. "
    "Protection logic evaluates undervoltage and overcurrent conditions."
)
table(
    ["Metric", "Simulation result"],
    [
        ["Initial energy", "27.75 Wh"],
        ["Discharge duration", "2.483 hours"],
        ["Final SOC", "1.20%"],
        ["Minimum terminal voltage", "9.000 V"],
        ["Maximum load current", "2.000 A"],
        ["Maximum load power", "21.52 W"],
        ["Final protection state", "Undervoltage fault"],
    ],
    [75 * mm, 85 * mm]
)
plot("results/battery_discharge_plot.png",
     "Figure 2. Simulated battery discharge and SOC behaviour.")

heading("5. DC-DC Buck Converter Simulation")
para(
    "A switching buck-converter model was developed in ngspice. The model "
    "includes a PWM-controlled switch, freewheeling diode, inductor, output "
    "capacitor and resistive load. Transient simulation was used to evaluate "
    "output voltage, ripple, inductor current and power."
)
subheading("5.1 Fixed-duty baseline")
table(
    ["Input voltage", "Output voltage"],
    [
        ["9.0 V", "3.6895 V"],
        ["10.5 V", "4.3505 V"],
        ["12.0 V", "5.0118 V"],
        ["12.6 V", "5.2765 V"],
    ],
    [75 * mm, 85 * mm]
)
para(
    "The fixed-duty baseline demonstrates that a constant PWM duty cycle "
    "does not maintain a constant 5 V output over the complete modelled "
    "battery input range."
)
subheading("5.2 Offline duty-cycle tuning")
table(
    ["Input", "Duty cycle", "Output"],
    [
        ["9.0 V", "58.4089%", "4.999996 V"],
        ["10.5 V", "50.4342%", "5.000012 V"],
        ["12.0 V", "44.3753%", "4.999997 V"],
        ["12.6 V", "42.3407%", "5.000010 V"],
    ],
    [53 * mm, 53 * mm, 54 * mm]
)
para(
    "An offline bisection-search routine repeatedly ran ngspice simulations "
    "to select a duty cycle for each input operating point. Maximum absolute "
    "output error was approximately 0.000012 V. This is simulation-based "
    "offline tuning, not a continuously operating physical feedback controller."
)
subheading("5.3 Nominal converter metrics")
table(
    ["Metric", "Result"],
    [
        ["Average output voltage", "5.0118 V"],
        ["Output ripple", "9.3449 mV"],
        ["Average input power", "5.3821 W"],
        ["Average output power", "5.0236 W"],
        ["Estimated simulation efficiency", "93.34%"],
    ],
    [75 * mm, 85 * mm]
)
plot("results/buck_converter_analysis.png",
     "Figure 3. Nominal buck-converter transient and steady-state analysis.")

heading("6. IMU Modelling and Sensor Fusion")
para(
    "A synthetic six-axis IMU model generates three-axis accelerometer and "
    "gyroscope signals. Bias and measurement noise are included. A "
    "complementary filter combines accelerometer-derived orientation with "
    "gyroscope angular-rate integration to estimate roll and pitch."
)
table(
    ["Parameter", "Value"],
    [
        ["Sampling frequency", "100 Hz"],
        ["Duration", "20 seconds"],
        ["Samples", "2,000"],
        ["Filter coefficient", "0.98"],
        ["Roll RMSE", "0.2611 degrees"],
        ["Pitch RMSE", "0.5631 degrees"],
    ],
    [75 * mm, 85 * mm]
)
plot("imu_sensor/results/accelerometer_plot.png",
     "Figure 4. Simulated accelerometer measurements.")
plot("imu_sensor/results/gyroscope_plot.png",
     "Figure 5. Simulated gyroscope measurements.")
plot("imu_sensor/results/roll_estimation.png",
     "Figure 6. Roll reference and complementary-filter estimate.")
plot("imu_sensor/results/pitch_estimation.png",
     "Figure 7. Pitch reference and complementary-filter estimate.")
para(
    "The RMSE values are evaluated against the known simulated reference "
    "orientation. These are synthetic-data results, not physical IMU test results."
)

heading("7. CAN Communication and Virtual ECUs")
para(
    "Linux SocketCAN and the vcan0 virtual interface were used to implement "
    "software-based Power ECU and Sensor ECU communication prototypes."
)
table(
    ["CAN ID", "Message"],
    [
        ["0x101", "Battery voltage, current and SOC"],
        ["0x102", "Protection status and fault flags"],
        ["0x201", "Accelerometer X, Y and Z"],
        ["0x202", "Gyroscope X, Y and Z"],
    ],
    [45 * mm, 115 * mm]
)
para(
    "The IMU telemetry flow transmitted 2,000 accelerometer frames and "
    "2,000 gyroscope frames. The receiver logged 4,000 frames. Eight "
    "integrity checks passed, and maximum source-to-receiver error was "
    "approximately 0.0004999 measurement units."
)
para(
    "The virtual CAN setup validates software message handling. It does not "
    "establish physical transceiver performance, electrical bus integrity "
    "or hardware timing."
)

heading("8. Fault Injection")
table(
    ["Scenario", "Input condition", "Expected classification"],
    [
        ["Normal operation", "11.1 V, 1.0 A", "Normal"],
        ["Undervoltage", "8.5 V, 1.0 A", "Undervoltage fault"],
        ["Overcurrent", "11.1 V, 3.0 A", "Overcurrent fault"],
        ["Multiple faults", "8.5 V, 3.0 A", "Multiple fault"],
    ],
    [48 * mm, 52 * mm, 60 * mm]
)
para(
    "All four software fault-injection scenarios were classified as expected "
    "by the protection and message-encoding logic."
)

heading("9. Automated Testing and Integrated Validation")
table(
    ["Validation item", "Result"],
    [
        ["Automated pytest tests", "28 passed"],
        ["IMU CAN integrity checks", "8/8 passed"],
        ["Battery validation checks", "4 passed"],
        ["Buck validation checks", "2 passed"],
        ["Integrated system checks", "12 passed, 0 failed"],
    ],
    [85 * mm, 75 * mm]
)
para(
    "The integrated validation evaluates battery SOC behaviour, undervoltage "
    "cutoff, current limits, protection status, buck regulation, fault "
    "classification, IMU estimation accuracy, sample count, CAN telemetry "
    "integrity and source-to-receiver accuracy."
)

heading("10. Tools and Technologies")
table(
    ["Engineering area", "Tools"],
    [
        ["Programming", "Python"],
        ["Circuit simulation", "ngspice"],
        ["CAN communication", "SocketCAN, python-can, can-utils"],
        ["Numerical analysis", "NumPy, SciPy"],
        ["Data analysis", "Pandas"],
        ["Visualisation", "Matplotlib"],
        ["Automated testing", "pytest"],
        ["Operating system", "Ubuntu 22.04"],
    ],
    [65 * mm, 95 * mm]
)

heading("11. Engineering Limitations")
for item in [
    "Battery characteristics are represented by a mathematical model.",
    "Converter behaviour is evaluated using an ngspice simulation.",
    "Duty-cycle tuning is performed offline using repeated simulations.",
    "IMU measurements are synthetically generated.",
    "CAN communication uses a virtual Linux interface.",
    "ECU implementations are software prototypes.",
    "PCB design, fabrication and hardware bring-up are not yet completed.",
    "Physical battery, converter, sensor and CAN testing remain future work.",
    "Thermal, EMI/EMC, tolerance and environmental validation are not included.",
]:
    bullet(item)

heading("12. Future Development")
for item in [
    "Design a two-layer robotics power distribution and monitoring PCB in KiCad.",
    "Develop hardware-oriented ECU firmware prototypes.",
    "Integrate physical battery monitoring and inertial sensors.",
    "Evaluate physical CAN transceivers and bus timing.",
    "Perform hardware-in-the-loop testing.",
    "Extend fault diagnosis and regression coverage.",
]:
    bullet(item)

heading("13. Conclusion")
para(
    "The project demonstrates an integrated software engineering workflow "
    "covering battery modelling, power-converter simulation, inertial sensor "
    "processing, virtual ECU communication, fault injection and automated "
    "validation. It provides a foundation for subsequent PCB development "
    "and physical hardware integration."
)

para(
    "<b>Scope statement:</b> All results in this report describe the stated "
    "software models and virtual communication environment. They should not "
    "be interpreted as measurements from physical hardware.",
    "SmallNote"
)

doc.build(story, onFirstPage=footer, onLaterPages=footer)

print("PDF generated successfully:")
print(OUTPUT)
print(f"Size: {OUTPUT.stat().st_size / 1024:.1f} KB")
