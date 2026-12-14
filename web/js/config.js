// =====================================================================
// App-wide settings
// =====================================================================

// Which ThingSpeak field holds which sensor reading (field1 ... field8).
// This must match what your ESP32 / Raspberry Pi uploads.
// gas and distance (fields 7/8) are OPTIONAL - set to null if you don't send them.
export const THINGSPEAK_FIELDS = {
  temperature: "field1",
  humidity: "field2",
  soil: "field3",
  tank: "field4",
  pump: "field5",
  battery: "field6",
  gas: "field7",
  distance: "field8",
};

export const REFRESH_MS = 15000;   // ThingSpeak's free plan updates about every 15 s

// Alert thresholds used on notifications.html
export const THRESHOLDS = {
  soilLow: 30,        // % below this -> "Low Soil Moisture"
  tempHigh: 40,       // deg C above this -> "High Temperature"
  batteryLow: 20,     // % below this -> "Low Battery"
  tankLow: 20,        // % below this -> "Low Water in Tank"
  gasHigh: 400,       // PPM above this -> "Harmful Gas"
  obstacleCm: 30,     // cm below this -> "Obstacle"
};

// Address of the Python AI server (ai-service/server.py).
// Change it when you deploy the server (e.g. "https://my-ai.example.com").
export const AI_API_URL = "http://127.0.0.1:8000";
