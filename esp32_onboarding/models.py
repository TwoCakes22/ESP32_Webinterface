from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4


def build_device_record(form_data, status, error=None, ack=None, device_id=None):
    wifi_password = form_data.get("wifi_password") or ""

    record = {
        "device_id": device_id or str(uuid4()),
        "device_name": form_data["device_name"],
        "serial_port": form_data["serial_port"],
        "provisioned_at": datetime.now(timezone.utc).isoformat(),
        "wifi": {
            "ssid": form_data["wifi_ssid"],
            "password": wifi_password,
        },
        "network": {
            "mode": "static",
            "ip_address": form_data["ip_address"],
            "subnet_mask": form_data["subnet_mask"],
            "gateway": form_data["gateway"],
            "dns": form_data["dns"],
        },
        "mqtt": {
            "broker_host": form_data["mqtt_broker_host"],
            "broker_port": int(form_data["mqtt_broker_port"]),
            "topic": form_data["mqtt_topic"],
            "client_id": form_data["mqtt_client_id"] or form_data["device_name"],
            "qos": int(form_data["mqtt_qos"]),
            "direction": "publish",
        },
        "raspberry_pi": {
            "host": form_data["raspberry_pi_host"],
            "label": form_data["raspberry_pi_label"],
        },
        "ota_target": {
            "ip_address": form_data["ip_address"],
        },
        "provisioning_status": status,
        "last_error": error,
    }

    if ack:
        record["device_response"] = deepcopy(ack)
        if isinstance(ack, dict) and ack.get("mac_address"):
            record["mac_address"] = ack["mac_address"]

    return record


def build_serial_payload(record):
    return {
        "device": {
            "device_id": record["device_id"],
            "device_name": record["device_name"],
        },
        "wifi": deepcopy(record["wifi"]),
        "network": deepcopy(record["network"]),
        "mqtt": deepcopy(record["mqtt"]),
        "raspberry_pi": deepcopy(record["raspberry_pi"]),
        "ota_target": deepcopy(record["ota_target"]),
    }
