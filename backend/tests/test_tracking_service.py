from types import SimpleNamespace

from app.services.tracking_service import resolve_traccar_device


def test_resolve_traccar_device_by_employee_id_when_device_id_is_missing():
    technician = SimpleNamespace(device_id=None, employee_id="EMP-123")
    devices = [
        {"id": 7, "name": "Técnico", "uniqueId": "EMP-123"},
    ]

    assert resolve_traccar_device(devices, technician) == devices[0]


def test_resolve_traccar_device_prefers_persisted_device_id():
    technician = SimpleNamespace(device_id="7", employee_id="EMP-123")
    devices = [
        {"id": 7, "name": "Dispositivo correto", "uniqueId": "OUTRO"},
        {"id": 8, "name": "Dispositivo por employee_id", "uniqueId": "EMP-123"},
    ]

    assert resolve_traccar_device(devices, technician) == devices[0]
