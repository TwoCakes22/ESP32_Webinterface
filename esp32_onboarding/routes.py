from flask import (
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from .forms import default_form_data, normalize_form_data, validate_device_form
from .models import build_device_record, build_serial_payload
from .repository import RepositoryError


def register_routes(app):
    @app.route("/", methods=["GET"])
    def dashboard():
        repository = current_app.extensions["device_repository"]
        try:
            devices = repository.list_devices()
            repository_error = None
        except RepositoryError as exc:
            devices = []
            repository_error = str(exc)
        return render_template("dashboard.html", devices=devices, repository_error=repository_error)

    @app.route("/devices/new", methods=["GET"])
    def new_device():
        provisioner = current_app.extensions["serial_provisioner"]
        ports = provisioner.list_ports()
        return render_template(
            "device_form.html",
            form_data=default_form_data(),
            errors={},
            ports=ports,
            page_title="Onboard ESP32",
            submit_label="Provision device",
        )

    @app.route("/devices/<device_id>/reprovision", methods=["GET"])
    def reprovision_device(device_id):
        repository = current_app.extensions["device_repository"]
        provisioner = current_app.extensions["serial_provisioner"]
        device = repository.get_device(device_id)
        if not device:
            abort(404)

        form_data = default_form_data()
        form_data.update(
            {
                "device_name": device["device_name"],
                "serial_port": device["serial_port"],
                "wifi_ssid": device["wifi"]["ssid"],
                "wifi_password": "",
                "ip_address": device["network"]["ip_address"],
                "subnet_mask": device["network"]["subnet_mask"],
                "gateway": device["network"]["gateway"],
                "dns": device["network"]["dns"],
                "mqtt_broker_host": device["mqtt"]["broker_host"],
                "mqtt_broker_port": str(device["mqtt"]["broker_port"]),
                "mqtt_topic": device["mqtt"]["topic"],
                "mqtt_client_id": device["mqtt"]["client_id"],
                "mqtt_qos": str(device["mqtt"]["qos"]),
                "raspberry_pi_host": device["raspberry_pi"]["host"],
                "raspberry_pi_label": device["raspberry_pi"].get("label", ""),
            }
        )

        return render_template(
            "device_form.html",
            form_data=form_data,
            errors={},
            ports=provisioner.list_ports(),
            page_title=f"Re-provision {device['device_name']}",
            submit_label="Re-provision device",
            editing_device_id=device_id,
        )

    @app.route("/devices", methods=["POST"])
    def create_device():
        repository = current_app.extensions["device_repository"]
        provisioner = current_app.extensions["serial_provisioner"]

        form_data = normalize_form_data(request.form)
        ports = provisioner.list_ports()
        editing_device_id = request.form.get("editing_device_id")

        try:
            existing_names = repository.device_names()
        except RepositoryError as exc:
            existing_names = set()
            flash(str(exc), "error")

        if editing_device_id:
            existing_device = repository.get_device(editing_device_id)
            if existing_device:
                existing_names.discard(existing_device["device_name"].lower())

        errors = validate_device_form(form_data, ports, existing_names)
        page_title = "Onboard ESP32"
        submit_label = "Provision device"
        if editing_device_id:
            page_title = f"Re-provision {form_data['device_name'] or 'device'}"
            submit_label = "Re-provision device"

        if errors:
            return (
                render_template(
                    "device_form.html",
                    form_data=form_data,
                    errors=errors,
                    ports=ports,
                    page_title=page_title,
                    submit_label=submit_label,
                    editing_device_id=editing_device_id,
                ),
                400,
            )

        base_device_id = editing_device_id or None
        pending_record = build_device_record(form_data, status="pending", device_id=base_device_id)
        payload = build_serial_payload(pending_record)

        try:
            ack = provisioner.provision(form_data["serial_port"], payload)
            record = build_device_record(
                form_data,
                status="success",
                ack=ack,
                device_id=pending_record["device_id"],
            )
            flash(f"Provisioned {record['device_name']} successfully.", "success")
        except Exception as exc:
            record = build_device_record(
                form_data,
                status="failed",
                error=str(exc),
                device_id=pending_record["device_id"],
            )
            flash(f"Provisioning failed: {exc}", "error")

        try:
            repository.save_device(record)
        except RepositoryError as exc:
            flash(str(exc), "error")
            return redirect(url_for("dashboard"))

        return redirect(url_for("dashboard"))

    @app.route("/api/ports", methods=["GET"])
    def api_ports():
        provisioner = current_app.extensions["serial_provisioner"]
        return jsonify({"ports": provisioner.list_ports()})

    @app.route("/api/devices", methods=["GET"])
    def api_devices():
        repository = current_app.extensions["device_repository"]
        try:
            devices = repository.list_devices()
        except RepositoryError as exc:
            return jsonify({"error": str(exc), "devices": []}), 500
        return jsonify({"devices": devices})
