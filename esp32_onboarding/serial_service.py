import json

import serial
from serial.tools import list_ports


class SerialProvisioner:
    def __init__(self, baudrate=115200, timeout=5):
        self.baudrate = baudrate
        self.timeout = timeout

    def list_ports(self):
        ports = []
        for port in list_ports.comports():
            ports.append(
                {
                    "device": port.device,
                    "description": port.description,
                    "hwid": port.hwid,
                }
            )
        ports.sort(key=lambda item: item["device"])
        return ports

    def provision(self, port_name, payload):
        available_ports = {port["device"] for port in self.list_ports()}
        if port_name not in available_ports:
            raise ValueError("Selected serial port is not currently available.")

        message = json.dumps(payload) + "\n"

        try:
            with serial.Serial(port_name, self.baudrate, timeout=self.timeout) as connection:
                connection.write(message.encode("utf-8"))
                connection.flush()
                response = connection.readline().decode("utf-8", errors="replace").strip()
        except serial.SerialException as exc:
            raise RuntimeError(f"Serial communication failed: {exc}") from exc

        if not response:
            raise RuntimeError("Timed out waiting for the ESP32 acknowledgement.")

        try:
            parsed = json.loads(response)
        except json.JSONDecodeError as exc:
            raise RuntimeError("ESP32 response was not valid JSON.") from exc

        status = str(parsed.get("status", "")).lower()
        if status not in ("ok", "success", "ack"):
            detail = parsed.get("message") or "ESP32 rejected the provisioning payload."
            raise RuntimeError(detail)

        return parsed
