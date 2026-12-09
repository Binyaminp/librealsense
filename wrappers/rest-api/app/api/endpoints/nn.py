# License: Apache 2.0. See LICENSE file in root directory.
# Copyright(c) 2026 RealSense, Inc. All Rights Reserved.

from fastapi import APIRouter, Body, Depends
from pydantic import BaseModel
from typing import Annotated

from app.api.dependencies import get_camera
from app.services.camera import Camera

router = APIRouter()

# The request body is the package itself, as the SDK takes it
Package = Annotated[bytes, Body(media_type="application/octet-stream")]


class UploadSupport(BaseModel):
    available: bool  # a camera that takes NN weights at all (product and connection)
    supported: bool  # takes them now
    reason: str  # why not, empty when supported


@router.get("/upload_supported", response_model=UploadSupport)
def upload_supported(
    camera: Camera = Depends(get_camera),
):
    """Whether the camera takes NN weights, and now (firmware, not locked), and why not"""
    if not camera.is_nn_loader():
        return UploadSupport(available=False, supported=False, reason="This camera does not take NN weights")
    supported, reason = camera.nn_upload_supported()
    return UploadSupport(available=True, supported=supported, reason=reason)


@router.post("/upload")
def upload(
    package: Package,
    camera: Camera = Depends(get_camera),
):
    """Load a weights package (.hkrp) into the camera's object detector, answering once loaded; nn_progress events
    report it. The SDK then resets the camera, which devices_changed reports leaving and coming back"""
    # A copy the SDK binding needs: it takes a list of ints, which bytes are not
    camera.nn_upload(bytearray(package))
