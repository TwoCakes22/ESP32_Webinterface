# ESP32 Onboarding Web App

Browser-based Flask app for onboarding ESP32 devices over serial, storing static IP and MQTT publish settings, and saving the resulting device records in JSON.

## Features

- Detect available COM ports from the host machine
- Onboard an ESP32 by sending a JSON payload over serial
- Store Wi-Fi, static IP, MQTT publish, and Raspberry Pi host details
- View saved device records in a dashboard
- Expose `/api/ports` and `/api/devices` for later expansion.

## Run locally

```bash
python app.py
```

The app starts at `http://127.0.0.1:5000`.

## Run tests

```bash
python -m unittest discover -s tests
```
