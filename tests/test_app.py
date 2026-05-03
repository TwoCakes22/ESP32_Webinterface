import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from esp32_onboarding import create_app


class Esp32AppTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        data_file = Path(self.temp_dir.name) / "devices.json"
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test",
                "DATA_FILE": data_file,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_dashboard_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"ESP32 Onboarding Console", response.data)

    @patch("esp32_onboarding.serial_service.list_ports.comports")
    def test_api_ports_returns_detected_ports(self, mock_comports):
        mock_comports.return_value = [
            type("Port", (), {"device": "COM3", "description": "USB Serial", "hwid": "USB VID"})()
        ]

        response = self.client.get("/api/ports")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["ports"][0]["device"], "COM3")

    @patch("esp32_onboarding.serial_service.list_ports.comports")
    def test_form_validation_rejects_missing_required_fields(self, mock_comports):
        mock_comports.return_value = []
        response = self.client.post("/devices", data={})
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"Device name is required.", response.data)

    @patch("esp32_onboarding.serial_service.list_ports.comports")
    @patch("esp32_onboarding.serial_service.serial.Serial")
    def test_successful_provision_is_saved(self, mock_serial, mock_comports):
        mock_comports.return_value = [
            type("Port", (), {"device": "COM7", "description": "USB Serial", "hwid": "USB VID"})()
        ]
        serial_instance = mock_serial.return_value.__enter__.return_value
        serial_instance.readline.return_value = b'{"status":"ok","mac_address":"AA:BB:CC:DD:EE:FF"}\n'

        response = self.client.post(
            "/devices",
            data={
                "device_name": "sensor-alpha",
                "serial_port": "COM7",
                "wifi_ssid": "FactoryWiFi",
                "wifi_password": "secret",
                "ip_address": "192.168.1.40",
                "subnet_mask": "255.255.255.0",
                "gateway": "192.168.1.1",
                "dns": "8.8.8.8",
                "mqtt_broker_host": "192.168.1.10",
                "mqtt_broker_port": "1883",
                "mqtt_topic": "esp32/sensor-alpha/out",
                "mqtt_client_id": "sensor-alpha",
                "mqtt_qos": "1",
                "raspberry_pi_host": "192.168.1.20",
                "raspberry_pi_label": "pi-gateway",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Provisioned sensor-alpha successfully.", response.data)

        with self.app.config["DATA_FILE"].open("r", encoding="utf-8") as handle:
            payload = json.load(handle)

        self.assertEqual(len(payload["devices"]), 1)
        saved = payload["devices"][0]
        self.assertEqual(saved["provisioning_status"], "success")
        self.assertEqual(saved["mac_address"], "AA:BB:CC:DD:EE:FF")
        self.assertEqual(saved["mqtt"]["direction"], "publish")

    @patch("esp32_onboarding.serial_service.list_ports.comports")
    @patch("esp32_onboarding.serial_service.serial.Serial")
    def test_failed_provision_is_saved(self, mock_serial, mock_comports):
        mock_comports.return_value = [
            type("Port", (), {"device": "COM7", "description": "USB Serial", "hwid": "USB VID"})()
        ]
        serial_instance = mock_serial.return_value.__enter__.return_value
        serial_instance.readline.return_value = b""

        response = self.client.post(
            "/devices",
            data={
                "device_name": "sensor-beta",
                "serial_port": "COM7",
                "wifi_ssid": "FactoryWiFi",
                "wifi_password": "secret",
                "ip_address": "192.168.1.41",
                "subnet_mask": "255.255.255.0",
                "gateway": "192.168.1.1",
                "dns": "8.8.8.8",
                "mqtt_broker_host": "192.168.1.10",
                "mqtt_broker_port": "1883",
                "mqtt_topic": "esp32/sensor-beta/out",
                "mqtt_client_id": "sensor-beta",
                "mqtt_qos": "0",
                "raspberry_pi_host": "192.168.1.20",
                "raspberry_pi_label": "pi-gateway",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Provisioning failed", response.data)

        with self.app.config["DATA_FILE"].open("r", encoding="utf-8") as handle:
            payload = json.load(handle)

        self.assertEqual(payload["devices"][0]["provisioning_status"], "failed")
        self.assertIn("Timed out", payload["devices"][0]["last_error"])


if __name__ == "__main__":
    unittest.main()
