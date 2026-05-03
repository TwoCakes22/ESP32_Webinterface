import json
from pathlib import Path


class RepositoryError(Exception):
    pass


class DeviceRepository:
    def __init__(self, data_file):
        self.data_file = Path(data_file)

    def load(self):
        if not self.data_file.exists():
            return {"devices": []}

        try:
            with self.data_file.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
        except json.JSONDecodeError as exc:
            raise RepositoryError("Stored device data is malformed JSON.") from exc

        if not isinstance(data, dict):
            raise RepositoryError("Stored device data must be a JSON object.")

        devices = data.get("devices", [])
        if not isinstance(devices, list):
            raise RepositoryError("Stored device data must contain a devices list.")

        return {"devices": devices}

    def list_devices(self):
        return self.load()["devices"]

    def save_device(self, record):
        data = self.load()
        data["devices"].append(record)
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        with self.data_file.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)

    def device_names(self):
        return {device["device_name"].lower() for device in self.list_devices()}

    def get_device(self, device_id):
        for device in self.list_devices():
            if device.get("device_id") == device_id:
                return device
        return None
