# ESP32 Interface Instructions

## Purpose

This project is a Flask web app for onboarding ESP32 devices over a serial connection. It collects Wi-Fi, static IP, MQTT publish, and Raspberry Pi target settings, sends the provisioning payload to an ESP32, and stores the result in `data/devices.json`.

## Prerequisites

- Python 3.9 or newer is recommended.
- A local environment that can access the target serial/COM ports.
- An ESP32 that responds to newline-delimited JSON over serial.

Install dependencies from the project root:

```bash
pip install -r requirements.txt
```

The current dependencies are:

- `Flask==1.1.2`
- `pyserial==3.5`

## Run The App

Start the Flask app from the project root:

```bash
python app.py
```

By default, the app runs at `http://127.0.0.1:5000`.

## Main App Flow

### Dashboard

- Route: `/`
- Purpose: view the saved ESP32 device records and provisioning status.
- Data source: `data/devices.json`

### Provision A New Device

- Route: `/devices/new`
- Purpose: open the onboarding form for a new ESP32.

Complete the form sections as follows:

#### Device Identity

- `Device name`: unique name for the device record
- `COM port`: selected from currently detected serial ports

#### Wi-Fi And Static IP

- `Wi-Fi SSID`
- `Wi-Fi password`
- `Static IP`
- `Subnet mask`
- `Gateway`
- `DNS`

#### MQTT Publish Endpoint

- `Broker host`
- `Broker port`
- `Topic`
- `Client ID`
- `QoS`

The UI currently provisions MQTT in `publish` mode.

#### Raspberry Pi Target

- `Host or IP`
- `Label`

### Re-Provision An Existing Device

- Route: `/devices/<device_id>/reprovision`
- Purpose: reopen the form using a saved device as the starting point.
- Note: the Wi-Fi password is intentionally blank when the form reloads and should be re-entered if needed.

## What Happens On Submit

When the form is submitted to `/devices`:

1. The app validates required fields, serial port selection, IP addresses, MQTT port, and QoS.
2. A JSON payload is built from the submitted device settings.
3. The payload is sent to the selected serial port at baud rate `115200`.
4. The app waits for a JSON acknowledgement from the ESP32.
5. A success or failure record is saved to `data/devices.json`.
6. The dashboard shows the saved result, including any provisioning error.

If the ESP32 responds with a JSON object containing a `mac_address`, that value is stored in the saved device record.

## API Endpoints

### `GET /api/ports`

Returns the currently detected serial ports.

Example response shape:

```json
{
  "ports": [
    {
      "device": "COM7",
      "description": "USB Serial",
      "hwid": "USB VID"
    }
  ]
}
```

### `GET /api/devices`

Returns the saved device records.

If the device data file is malformed, the endpoint returns an error response with HTTP 500.

## Testing

Run the automated tests from the project root:

```bash
python -m unittest discover -s tests
```

The current test suite covers:

- Dashboard loading
- Port API behavior
- Form validation failures
- Successful provisioning persistence
- Failed provisioning persistence

## Troubleshooting

### No COM Ports Are Listed

- Confirm the ESP32 is connected and recognized by the host machine.
- Refresh the port list from the onboarding form.
- Check whether another tool is currently holding the serial port open.

### Provisioning Fails Immediately

- Verify the selected COM port is still available.
- Confirm the ESP32 firmware accepts newline-delimited JSON over serial.
- Check that the device sends a valid JSON acknowledgement after receiving the payload.

### Provisioning Times Out

- The app waits up to 5 seconds for an acknowledgement.
- A blank response is saved as a failed provisioning attempt with a timeout error.
- Confirm the ESP32 restarts or enters provisioning mode before retrying if your firmware requires that.

### Device Data Errors

- Saved records are stored in `data/devices.json`.
- If the file contains malformed JSON, the dashboard and API can report repository errors.
- The app expects the file to contain a JSON object with a top-level `devices` list.

## Function Naming Convention

Use the existing Python naming style already present in this repository.

- Use lowercase `snake_case` for all functions and methods.
- Prefer verb-led names for actions and transformations.
- Use noun or descriptor-led names only for simple defaults or data helpers.
- Name route handlers after the page, action, or API result they serve.
- Start test functions with `test_` and describe the behavior being checked.
- Avoid abbreviations unless they are standard to this project, such as `api`, `mqtt`, or `wifi`.

Good examples from the current codebase:

- `create_app`
- `save_device`
- `build_serial_payload`
- `validate_device_form`
- `default_form_data`
- `reprovision_device`
- `test_successful_provision_is_saved`

## Notes For Contributors

- Keep `README.md` short and high level.
- Put fuller operator and workflow guidance in this `INSTRUCTIONS.md` file.
- If new routes or provisioning fields are added later, update this document so it stays aligned with the app behavior.
