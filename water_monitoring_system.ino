/* 
 * Water Quality Monitoring System - Arduino Sketch 
 * Sensors: DS18B20 (Temperature) + SEN0189 (Turbidity) + pH Sensor
 * Output: JSON format every 2 seconds 
 * 
 * Hardware Connections: 
 * - DS18B20: Pin D2 (with 4.7k pullup resistor) 
 * - SEN0189: Pin A0 (analog) 
 * - pH Sensor: Pin A1 (analog)
 * - Buzzer: Pin D8 
 */ 

#include <OneWire.h> 
#include <DallasTemperature.h> 

// ---------------- PIN DEFINITIONS ---------------- 
#define TEMP_SENSOR_PIN 2 
#define TURBIDITY_SENSOR_PIN A0 
#define PH_SENSOR_PIN A1
#define BUZZER_PIN 8 

// ---------------- THRESHOLDS ---------------- 
#define TEMP_THRESHOLD 40.0   // °C 
#define NTU_THRESHOLD 1000.0  // Max safe turbidity (NTU) 
#define PH_MIN_THRESHOLD 6.5  // Minimum safe pH level
#define PH_MAX_THRESHOLD 8.5  // Maximum safe pH level

// ---------------- TURBIDITY CALIBRATION ---------------- 
// Raw values will depend on your sensor. Adjust after testing! 
// Turbidity sensors work by light scattering: 
// Clean water (low NTU) = HIGH raw values (more light detected) 
// Dirty water (high NTU) = LOW raw values (less light detected) 
// Obstruction (pencil) = VERY LOW raw values (minimal light detected) 
const int RAW_CLEAR_WATER = 750;   // Raw ADC in clean water (high light, low NTU) 
const int RAW_DIRTY_WATER = 300;   // Raw ADC at 1000 NTU (low light, high NTU) 
const float NTU_CLEAR = 0.0; 
const float NTU_DIRTY = 1000.0; 

// ---------------- PH SENSOR CALIBRATION ---------------- 
// pH sensor calibration values - adjust after calibration with known solutions
const float PH_CALIBRATION_OFFSET = 0.0;   // Offset for calibration
const float PH_CALIBRATION_SLOPE = 3.5;    // pH change per volt
const float PH_4_VOLTAGE = 3.0;            // Voltage at pH 4 (example value)
const float PH_7_VOLTAGE = 2.5;            // Voltage at pH 7 (example value)

// ---------------- TEMPERATURE SENSOR SETUP ---------------- 
OneWire oneWire(TEMP_SENSOR_PIN); 
DallasTemperature tempSensor(&oneWire); 

void setup() { 
  Serial.begin(9600); 
  
  // Init sensors 
  tempSensor.begin(); 
  
  // Init buzzer 
  pinMode(BUZZER_PIN, OUTPUT); 
  digitalWrite(BUZZER_PIN, LOW); 
  
  // Print intro 
  Serial.println("Water Quality Monitoring System Started"); 
  Serial.println("JSON format: {\"temperature\": 27.5, \"turbidity_raw\": 580, \"ntu\": 350.2, \"ph\": 7.2, \"alarm\": false}"); 
  Serial.println("Turbidity calibration: Clean water=750 raw, Dirty water=300 raw"); 
  Serial.println("pH sensor connected to pin A1");
} 

// Function to convert raw ADC to NTU with linear calibration 
float rawToNTU(int raw) { 
  // If sensor not submerged, raw tends to be very high (near 1023) → return -1 
  if (raw > 900) return -1; 
  
  // If raw value is too low, sensor might be disconnected or heavily obstructed 
  if (raw < 50) return -1; 
  
  // Linear mapping from raw ADC to NTU 
  // Note: map() expects ascending order, so we use RAW_CLEAR_WATER (750) to RAW_DIRTY_WATER (300) 
  float ntu = map(raw, RAW_CLEAR_WATER, RAW_DIRTY_WATER, NTU_CLEAR, NTU_DIRTY); 
  
  // Clamp values to reasonable range 
  if (ntu < 0) ntu = 0; 
  if (ntu > 3000) ntu = 3000; // Prevent crazy values 
  
  return ntu; 
} 

// Function to convert raw ADC to pH value
float rawToPH(int raw) {
  // Convert ADC reading to voltage (assuming 5V reference and 10-bit ADC)
  float voltage = raw * (5.0 / 1023.0);
  
  // Two-point calibration method
  // pH = 7 + (voltage_at_pH7 - measured_voltage) / slope
  float ph = 7.0 + ((PH_7_VOLTAGE - voltage) / PH_CALIBRATION_SLOPE) + PH_CALIBRATION_OFFSET;
  
  // Clamp values to reasonable range
  if (ph < 0) ph = 0;
  if (ph > 14) ph = 14; // pH scale is 0-14
  
  return ph;
}

void loop() { 
  // ---------------- READ TEMPERATURE ---------------- 
  tempSensor.requestTemperatures(); 
  float temperature = tempSensor.getTempCByIndex(0); 
  if (temperature == DEVICE_DISCONNECTED_C) { 
    temperature = -127.0; // Error value 
  } 

  // ---------------- READ TURBIDITY ---------------- 
  int turbidityRaw = analogRead(TURBIDITY_SENSOR_PIN); 
  float ntu = rawToNTU(turbidityRaw); 

  // ---------------- READ PH ---------------- 
  int phRaw = analogRead(PH_SENSOR_PIN);
  float ph = rawToPH(phRaw);

  // ---------------- DETECT SUBMERSION ---------------- 
  bool submerged = (ntu >= 0);  // if ntu = -1, sensor is dry or disconnected 
  if (!submerged) { 
    ntu = 0; // Set to 0 for display when not submerged 
    ph = 7.0; // Set to neutral when not submerged
  } 

  // ---------------- CHECK ALARM ---------------- 
  bool alarm = false; 
  if (submerged) { 
    alarm = (temperature > TEMP_THRESHOLD) || 
            (ntu > NTU_THRESHOLD) || 
            (ph < PH_MIN_THRESHOLD) || 
            (ph > PH_MAX_THRESHOLD);
  } 

  // Control buzzer 
  digitalWrite(BUZZER_PIN, alarm ? HIGH : LOW); 

  // ---------------- JSON OUTPUT ---------------- 
  Serial.print("{"); 
  Serial.print("\"temperature\":"); 
  Serial.print(temperature, 1); 
  Serial.print(",\"turbidity_raw\":"); 
  Serial.print(turbidityRaw); 
  Serial.print(",\"ntu\":"); 
  Serial.print(ntu, 1); 
  Serial.print(",\"ph\":"); 
  Serial.print(ph, 2); 
  Serial.print(",\"alarm\":"); 
  Serial.print(alarm ? "true" : "false"); 
  Serial.print(",\"submerged\":"); 
  Serial.print(submerged ? "true" : "false"); 
  Serial.println("}"); 

  // Wait 2 seconds 
  delay(2000); 
}