#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiManager.h>

// Your PC's IP address
const char* statusURL = "http://172.20.10.2:5000/status";

void setup() {
  Serial.begin(9600); // Talks to Arduino
  WiFiManager wm;
  wm.autoConnect("SmartAttend-Setup");
}

void loop() {
  static unsigned long lastCheck = 0;
  if (millis() - lastCheck > 3000) {
    lastCheck = millis();
    WiFiClient client;
    HTTPClient http;
    http.begin(client, statusURL);
    if (http.GET() == 200) {
      String payload = http.getString();
      // Tell Arduino what to do
      if (payload.indexOf("\"active\":true") >= 0 || payload.indexOf("\"active\": true") >= 0) {
        Serial.println("START");
      } else {
        Serial.println("STOP");
      }
    }
    http.end();
  }
}