# pH Sensor Calibration Guide

## Introduction

Proper calibration of the pH sensor is crucial for accurate water quality monitoring. This guide will walk you through the process of calibrating your pH sensor for use with the Water Quality Monitoring System.

## Required Materials

- pH sensor (connected to Arduino as per circuit diagram)
- pH 4.0 buffer solution
- pH 7.0 buffer solution
- pH 10.0 buffer solution (optional, for verification)
- Distilled water
- Clean containers
- Paper towels

## Calibration Procedure

### Step 1: Prepare the Arduino

1. Upload the calibration sketch to your Arduino (see below)
2. Open the Serial Monitor at 9600 baud

### Step 2: Calibrate at pH 7.0 (Neutral Point)

1. Rinse the pH sensor with distilled water and gently pat dry with a paper towel
2. Immerse the pH sensor in pH 7.0 buffer solution
3. Wait for the reading to stabilize (approximately 1-2 minutes)
4. Record the voltage reading displayed in the Serial Monitor
5. This is your `PH_7_VOLTAGE` value

### Step 3: Calibrate at pH 4.0 (Acidic Point)

1. Rinse the pH sensor with distilled water and gently pat dry
2. Immerse the pH sensor in pH 4.0 buffer solution
3. Wait for the reading to stabilize
4. Record the voltage reading displayed in the Serial Monitor
5. This is your `PH_4_VOLTAGE` value

### Step 4: Calculate Calibration Slope

The slope represents how much the voltage changes per pH unit:

```
PH_CALIBRATION_SLOPE = (PH_4_VOLTAGE - PH_7_VOLTAGE) / 3.0
```

### Step 5: Verify Calibration (Optional)

1. Rinse the pH sensor with distilled water and gently pat dry
2. Immerse the pH sensor in pH 10.0 buffer solution
3. Wait for the reading to stabilize
4. The pH reading should be close to 10.0
5. If not, adjust the `PH_CALIBRATION_OFFSET` value

### Step 6: Update the Main Code

Update the following constants in your `water_monitoring_system.ino` file:

```cpp
// ---------------- PH SENSOR CALIBRATION ---------------- 
const float PH_CALIBRATION_OFFSET = 0.0;   // Adjust if needed after verification
const float PH_CALIBRATION_SLOPE = 3.5;    // Replace with your calculated slope
const float PH_4_VOLTAGE = 3.0;            // Replace with your measured voltage at pH 4
const float PH_7_VOLTAGE = 2.5;            // Replace with your measured voltage at pH 7
```

## Calibration Sketch

Use this sketch to help with the calibration process:

```cpp
/*
 * pH Sensor Calibration Sketch
 * This sketch reads raw values from the pH sensor and converts them to voltage
 * Use this to determine calibration values for your main water monitoring system
 */

#define PH_SENSOR_PIN A1

void setup() {
  Serial.begin(9600);
  Serial.println("pH Sensor Calibration");
  Serial.println("Place sensor in buffer solutions and record voltage values");
  Serial.println("Format: Raw ADC, Voltage");
  delay(2000);
}

void loop() {
  // Read the analog value from the pH sensor
  int phRaw = analogRead(PH_SENSOR_PIN);
  
  // Convert to voltage (assuming 5V reference and 10-bit ADC)
  float voltage = phRaw * (5.0 / 1023.0);
  
  // Print the raw value and voltage
  Serial.print("Raw: ");
  Serial.print(phRaw);
  Serial.print(", Voltage: ");
  Serial.println(voltage, 3);
  
  delay(1000);
}
```

## Maintenance and Recalibration

- Recalibrate your pH sensor every 1-2 months for optimal accuracy
- Always store the pH sensor properly when not in use (follow manufacturer's instructions)
- If readings seem inaccurate, perform a recalibration
- Clean the sensor gently with distilled water after each use

## Troubleshooting

- **Unstable readings**: Ensure the sensor is fully submerged and not touching the sides of the container
- **Readings don't change between solutions**: Check connections and ensure the sensor is not damaged
- **Readings drift over time**: This is normal for pH sensors; recalibrate if drift is significant
- **Readings outside expected range**: Verify your buffer solutions are fresh and properly prepared

## Notes

- Temperature affects pH readings. For high-precision applications, consider implementing temperature compensation
- Different pH sensors may have different characteristics; always follow the manufacturer's specific instructions
- Buffer solutions have a limited shelf life; check expiration dates