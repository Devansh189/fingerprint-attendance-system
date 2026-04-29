#include <SoftwareSerial.h>
#include <Adafruit_Fingerprint.h>

SoftwareSerial fpSerial(2, 3);
Adafruit_Fingerprint finger = Adafruit_Fingerprint(&fpSerial);
SoftwareSerial nodeSerial(10, 11); 

#define LED 13
bool attendanceActive = false;

void setup() {
  Serial.begin(9600);     // USB to Laptop
  nodeSerial.begin(9600); // Wires from NodeMCU
  pinMode(LED, OUTPUT);
  fpSerial.listen();      
  finger.begin(57600);
  if (finger.verifyPassword()) Serial.println("SYSTEM_READY");
}

void loop() {
  // 1. Listen for START/STOP from NodeMCU
  nodeSerial.listen();
  unsigned long startWait = millis();
  while (millis() - startWait < 150) {
    if (nodeSerial.available()) {
      String msg = nodeSerial.readStringUntil('\n');
      msg.trim();
      if (msg == "START") attendanceActive = true;
      if (msg == "STOP") attendanceActive = false;
      break; 
    }
  }

  // 2. Scan Fingerprint
  fpSerial.listen();
  if (finger.getImage() == FINGERPRINT_OK) {
    if (finger.image2Tz() == FINGERPRINT_OK && finger.fingerFastSearch() == FINGERPRINT_OK) {
      if (attendanceActive) {
        int id = finger.fingerID; // Get the ID from the sensor
        digitalWrite(LED, HIGH);
        
        // ⚡ SEND ONLY THE ID NUMBER TO THE PC
        Serial.println("USB_MARK:" + String(id));
        
        delay(2000);
        digitalWrite(LED, LOW);
      }
    }
  }
}