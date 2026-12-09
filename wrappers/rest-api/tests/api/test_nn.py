# License: Apache 2.0. See LICENSE file in root directory.
# Copyright(c) 2026 RealSense, Inc. All Rights Reserved.

from unittest.mock import MagicMock

from .conftest import client

URL = "/api/v1/devices/device1/nn"
PACKAGE = {"content": b"\x00\x01\x02\x03", "headers": {"Content-Type": "application/octet-stream"}}


def _loader(setup_mock_managers, monkeypatch):
    """Make the camera an NN loader, a mock; returns it and the camera"""
    camera = setup_mock_managers["rs_manager"].cameras["device1"]
    loader = MagicMock()
    loader.is_upload_supported.return_value = (True, "")
    monkeypatch.setattr(camera.dev, "is_nn_loader", lambda: True, raising=False)
    monkeypatch.setattr(camera.dev, "as_nn_loader", lambda: loader, raising=False)
    return loader, camera


def test_a_camera_without_nn_upload_says_so(setup_mock_managers):
    answer = client.get(f"{URL}/upload_supported").json()
    assert answer["available"] is False and answer["supported"] is False and answer["reason"]


def test_upload_supported_answers_as_the_sdk(setup_mock_managers, monkeypatch):
    loader, _ = _loader(setup_mock_managers, monkeypatch)
    assert client.get(f"{URL}/upload_supported").json() == {"available": True, "supported": True, "reason": ""}
    loader.is_upload_supported.return_value = (False, "the camera is locked")
    assert client.get(f"{URL}/upload_supported").json() == {"available": True, "supported": False,
                                                            "reason": "the camera is locked"}


def test_upload_loads_the_package_reporting_each_percent_once(setup_mock_managers, monkeypatch):
    loader, camera = _loader(setup_mock_managers, monkeypatch)

    def nn_upload(package, callback):
        assert package == bytearray(b"\x00\x01\x02\x03")
        for tick in range(1001):  # the SDK ticks far more often than each percent
            callback(tick / 1000)
    loader.nn_upload.side_effect = nn_upload
    monkeypatch.setattr(camera, "_events", MagicMock())

    assert client.post(f"{URL}/upload", **PACKAGE).status_code == 200
    calls = camera._events.emit.call_args_list
    assert all(c.args[0] == "nn_progress" and c.args[1]["device_id"] == camera.id for c in calls)
    progress = [c.args[1]["progress"] for c in calls]
    assert len(progress) == 101 and progress[-1] == 1.0


def test_a_refused_package_is_a_bad_request_with_the_sdks_message(setup_mock_managers, monkeypatch):
    loader, _ = _loader(setup_mock_managers, monkeypatch)
    loader.nn_upload.side_effect = RuntimeError("NN upload failed: the model file is not valid for this camera (-5)")
    response = client.post(f"{URL}/upload", **PACKAGE)
    assert response.status_code == 400 and "not valid for this camera" in response.json()["detail"]
