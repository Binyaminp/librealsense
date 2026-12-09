<p align="center">
  <img src="img/realsense-logo-light-mode.png#gh-light-mode-only" alt="RealSense" width="22%"/>
  <img src="img/realsense-logo-dark-mode.png#gh-dark-mode-only" alt="RealSense" width="22%"/>
</p>

<p align="center">
  <img src="img/nn-models/hero.svg" alt="Our object detector, trained on your data, running on your D555, D585 or D585F" width="100%"/>
</p>

<h1 align="center">Train the RealSense Object Detector on Your Data</h1>

<p align="center">
  Start from our pre-trained object detector, train it to find your own objects, load it to a <b>D555</b>, <b>D585</b> or <b>D585F</b>, and stream what it detects, with the distance to each object in meters.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Cameras-D555%20%7C%20D585%20%7C%20D585F-0077a3" alt="Cameras: D555, D585, D585F"/>
  <img src="https://img.shields.io/badge/Firmware-7.61%2B-0077a3" alt="Firmware 7.61 or later"/>
  <img src="https://img.shields.io/badge/Connection-USB-0077a3" alt="Connection: USB"/>
  <img src="https://img.shields.io/badge/Task-Object%20detection-0077a3" alt="Task: object detection"/>
  <img src="https://img.shields.io/badge/Model-DAMO--YOLO%20416%C3%97416-0077a3" alt="Model: DAMO-YOLO 416x416"/>
</p>

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/"><img src="https://img.shields.io/badge/Open%20RealSense%20Perception-%E2%86%92-0077a3?style=for-the-badge" alt="Open RealSense Perception"/></a>
  &nbsp;
  <a href="./nn-load-and-stream.md"><img src="https://img.shields.io/badge/I%20have%20a%20.hkrp-Load%20%26%20stream%20%E2%86%92-2c2c2c?style=for-the-badge" alt="I have a .hkrp: load and stream"/></a>
</p>

---

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="img/nn-models/workflow-narrow.svg"/>
  <img src="img/nn-models/workflow.svg" alt="1. Get a model, 2. Train it, 3. Convert, 4. Load and run" width="100%"/>
</picture>

| Step | Where | You get |
| :---: | --- | --- |
| **1. Get a pre-trained model** | [RealSense AI Models][model-zoo] | `detector.onnx`, our pre-trained object detector (finds people) |
| **2. Train it on your data** | Your own training setup, following the [training guide][training-guide] | `my-detector.onnx`, trained to find your objects |
| **3. Convert it for the camera** | [RealSense Perception][convert] | `my-detector.hkrp`, the package the camera loads |
| **4. Load it and run it** | **librealsense** (this repo): [Load and stream](./nn-load-and-stream.md) | The camera streams what the detector finds |

The camera runs the model. Your computer only reads the results.

<p align="center">
  <img src="img/nn-models/on-camera.svg" alt="The camera runs the object detector with your trained weights on its color and depth, and sends only the detections over USB" width="100%"/>
</p>

## What you need

- [ ] A **RealSense D555, D585 or D585F**, connected over **USB**, with **firmware 7.61 or later** ([how to update](./viewer-sw-fw-update.md))
- [ ] A **pre-trained model** in ONNX from [Step 1](#step-1---get-a-pre-trained-model), trained on your images in [Step 2](#step-2---train-it-on-your-data)
- [ ] **100 or more images** from the scenes where the camera will run, 8-bit RGB, in a zip, for the conversion
- [ ] An account on [RealSense Perception][perception-site], to convert
- [ ] The **RealSense SDK** from the `development` branch, to load the model ([set it up](./nn-load-and-stream.md#set-up-the-sdk))

> [!NOTE]
> D555 over Ethernet, D585 over GMSL, D585S and D535 can't load models.

## Step 1 - Get a pre-trained model

Choose one of our pre-trained models in [RealSense AI Models][model-zoo]. Each model's page shows what it detects, how accurate it is and what it was trained on. Today that is our **object detector**, DAMO-YOLO Nano-middle with a 416 × 416 input. Out of the box it detects **people**. In Step 2 you train it to detect your own objects. More models will follow. This guide calls its file `detector.onnx`.

## Step 2 - Train it on your data

Fine-tune the detector with images of the objects you want it to find, taken in your own scenes, then export it to ONNX, as its [training guide][training-guide] shows. This guide calls the trained model `my-detector.onnx`. Keep its network and its input size: the conversion checks that it still fits the camera. Networks of your own are not supported yet.

## Step 3 - Convert it for the camera

On [RealSense Perception][convert], upload your ONNX model (up to 512 MB) and a zip of 100 or more **calibration images** (up to 2 GB): 8-bit RGB images from your scenes, so the model is tuned for what the camera will see. It takes **20 minutes to 2.5 hours**, and you get an email when your package, `my-detector.hkrp`, is ready.

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/convert/"><img src="https://img.shields.io/badge/Convert%20a%20model-%E2%86%92-0077a3?style=for-the-badge" alt="Convert a model"/></a>
</p>

## Step 4 - Load it and run it

Load the package in the RealSense Viewer (**Perception** > **Load Weights...**) or with `rs-nn-load` from this SDK, then stream the detections in the Viewer or your own code:

```sh
rs-nn-load -f my-detector.hkrp
```

<p align="center">
  <a href="./nn-load-and-stream.md"><img src="https://img.shields.io/badge/Load%20weights%20%26%20stream-%E2%86%92-0077a3?style=for-the-badge" alt="Load your weights and stream"/></a>
</p>

## Learn more

| Resource | What it's for |
| --- | --- |
| :globe_with_meridians: [RealSense Perception][perception-site] | Convert models and read the full guides |
| :package: [RealSense AI Models][model-zoo] | The pre-trained models and their accuracy |
| :rocket: [Load and stream](./nn-load-and-stream.md) | Set up the SDK, load the model and stream its detections |
| :books: [Perception streams on D555 / D585](./perception.md) | The Perception sensor, its streams and their rules |

---

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/convert/"><img src="img/nn-models/band.svg" alt="Ready to see your detector on a camera? Convert a model" width="100%"/></a>
</p>

<!-- RealSense Perception site links: update when the site is published, together with the button links at the top and in Step 3 and the band link above -->
[perception-site]: https://rs-claw-01.realsenseai.com:8443/
[convert]: https://rs-claw-01.realsenseai.com:8443/convert/
[model-zoo]: https://rs-claw-01.realsenseai.com:8443/models/
[training-guide]: https://rs-claw-01.realsenseai.com:8443/models/detection/docs/guides/training/
