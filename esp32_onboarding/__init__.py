from pathlib import Path

from flask import Flask

from .repository import DeviceRepository
from .routes import register_routes
from .serial_service import SerialProvisioner


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATA_FILE=Path(app.root_path).parent / "data" / "devices.json",
        SERIAL_BAUDRATE=115200,
        SERIAL_TIMEOUT=5,
    )

    if test_config:
        app.config.update(test_config)

    data_file = Path(app.config["DATA_FILE"])
    data_file.parent.mkdir(parents=True, exist_ok=True)

    repository = DeviceRepository(data_file)
    provisioner = SerialProvisioner(
        baudrate=app.config["SERIAL_BAUDRATE"],
        timeout=app.config["SERIAL_TIMEOUT"],
    )

    app.extensions["device_repository"] = repository
    app.extensions["serial_provisioner"] = provisioner

    register_routes(app)
    return app
