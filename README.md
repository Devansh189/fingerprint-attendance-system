# 🔐 Fingerprint Attendance System

## 📌 Description

A smart fingerprint-based attendance system integrating Arduino, NodeMCU (ESP8266), and a Python Flask server. The system performs biometric authentication and sends attendance data to a web interface, enabling real-time tracking and management.

---

## ⚙️ Technologies Used

* Arduino (C/C++)
* NodeMCU (ESP8266)
* Python (Flask)
* HTML / CSS

---

## 📟 Hardware Components Used

* Fingerprint Sensor Module
* Arduino Uno
* NodeMCU (ESP8266)
* RTC Module (Real-Time Clock)
* Breadboard
* Jumper Wires

---

## 🔌 System Architecture

1. Fingerprint sensor captures user fingerprint
2. Arduino processes and verifies fingerprint data
3. NodeMCU (ESP8266) sends attendance data to the server via WiFi
4. Python Flask server processes and stores data
5. Web interface displays attendance records in real-time

---

## 📡 Communication Flow

* Arduino ↔ Fingerprint Sensor
* Arduino ↔ NodeMCU (Serial Communication)
* NodeMCU ↔ Python Server (WiFi / HTTP)
* Server ↔ Web Interface

---

## 📂 Project Structure

```
fingerprint-attendance-system/
│
├── server.py
├── nodemcu.ino
├── enroll.ino
├── arduino_uno_12.ino
│
├── dashboard.html
├── records.html
├── report.html
├── students.html
├── subjects.html
│
└── README.md
```

---

## 🚀 How to Run

1. Upload Arduino code to Arduino Uno
2. Upload NodeMCU code to ESP8266
3. Connect all hardware components properly
4. Run Python server:

   ```bash
   python server.py
   ```
5. Open browser and access the web dashboard

---

## 📸 Features

* Fingerprint-based authentication
* Real-time attendance marking
* Web dashboard interface
* Wireless data transmission using ESP8266
* Time-based logging using RTC module

---

## 👨‍💻 Author

Devansh

