from ipaddress import ip_address


def default_form_data():
    return {
        "device_name": "",
        "serial_port": "",
        "wifi_ssid": "",
        "wifi_password": "",
        "ip_address": "",
        "subnet_mask": "",
        "gateway": "",
        "dns": "",
        "mqtt_broker_host": "",
        "mqtt_broker_port": "1883",
        "mqtt_topic": "",
        "mqtt_client_id": "",
        "mqtt_qos": "0",
        "raspberry_pi_host": "",
        "raspberry_pi_label": "",
    }


def normalize_form_data(form):
    data = default_form_data()
    for key in data:
        data[key] = (form.get(key, "") or "").strip()
    return data


def validate_device_form(data, available_ports, existing_names):
    errors = {}

    required_fields = {
        "device_name": "Device name is required.",
        "serial_port": "A serial port is required.",
        "wifi_ssid": "Wi-Fi SSID is required.",
        "ip_address": "Static IP address is required.",
        "subnet_mask": "Subnet mask is required.",
        "gateway": "Gateway is required.",
        "dns": "DNS server is required.",
        "mqtt_broker_host": "MQTT broker host is required.",
        "mqtt_topic": "MQTT topic is required.",
        "raspberry_pi_host": "Raspberry Pi host is required.",
    }

    for field, message in required_fields.items():
        if not data.get(field):
            errors[field] = message

    if data.get("device_name") and data["device_name"].lower() in existing_names:
        errors["device_name"] = "Device name already exists."

    available_port_names = {port["device"] for port in available_ports}
    if data.get("serial_port") and data["serial_port"] not in available_port_names:
        errors["serial_port"] = "Selected serial port is not currently available."

    for field in ("ip_address", "subnet_mask", "gateway", "dns"):
        value = data.get(field)
        if value:
            try:
                ip_address(value)
            except ValueError:
                errors[field] = "Enter a valid IPv4 or IPv6 address."

    if data.get("mqtt_broker_port"):
        try:
            port = int(data["mqtt_broker_port"])
            if port < 1 or port > 65535:
                raise ValueError
        except ValueError:
            errors["mqtt_broker_port"] = "MQTT broker port must be between 1 and 65535."

    if data.get("mqtt_qos"):
        try:
            qos = int(data["mqtt_qos"])
            if qos not in (0, 1, 2):
                raise ValueError
        except ValueError:
            errors["mqtt_qos"] = "MQTT QoS must be 0, 1, or 2."

    return errors
