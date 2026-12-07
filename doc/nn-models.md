<p align="center">
  <img src="img/nn-models/hero.svg" alt="Your AI model, running on a RealSense camera" width="100%"/>
</p>

<h1 align="center">Run Your Own AI Model on a RealSense Camera</h1>

<p align="center">
  Fine-tune a person detector on your own images, load its weights to a <b>D555</b> or <b>D585</b>,<br/>
  and stream detections with distance in meters, computed on the camera.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Cameras-D555%20%7C%20D585%20%7C%20D585F-0071C5" alt="Cameras: D555, D585, D585F"/>
  <img src="https://img.shields.io/badge/Firmware-7.61%2B-0071C5" alt="Firmware 7.61 or later"/>
  <img src="https://img.shields.io/badge/Connection-USB-0071C5" alt="Connection: USB"/>
  <img src="https://img.shields.io/badge/Model-DAMO--YOLO%20416%C3%97416-0071C5" alt="Model: DAMO-YOLO 416x416"/>
</p>

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/"><img src="https://img.shields.io/badge/Open%20RealSense%20Perception-%E2%86%92-22D3EE?style=for-the-badge" alt="Open RealSense Perception"/></a>
  &nbsp;
  <a href="http://10.189.198.77:4321/realsense-ai-models/"><img src="https://img.shields.io/badge/Browse%20models-%E2%86%92-0E2A4D?style=for-the-badge" alt="Browse models"/></a>
</p>

---

## How it works

<p align="center">
  <img src="img/nn-models/workflow.svg" alt="1. Get the model, 2. Fine-tune (optional), 3. Convert, 4. Load and stream" width="100%"/>
</p>

| Step | Where | You get |
| :---: | --- | --- |
| **1. Get the model** | [RealSense AI Models][model-zoo] | The pre-trained person detector |
| **2. Fine-tune** *(optional)* | Your own training setup, following the [training guide][training-guide] | `model.onnx` |
| **3. Convert** | [RealSense Perception][convert] | `model.hkrp`, the package for the camera |
| **4. Load & stream** | **librealsense** (this repo) | The camera streams your model's detections |

The model runs **on the camera**. Your computer only reads the results, so you don't need a GPU to use it.

<p align="center">
  <img src="img/nn-models/on-camera.svg" alt="The camera runs the model on its color and depth and sends only the detections over USB" width="100%"/>
</p>

## Contents

- [What you need](#what-you-need)
- [Step 1 - Get the pre-trained model](#step-1---get-the-pre-trained-model)
- [Step 2 - Fine-tune it on your data (optional)](#step-2---fine-tune-it-on-your-data-optional)
- [Step 3 - Convert it for the camera](#step-3---convert-it-for-the-camera)
- [Step 4 - Load it to the camera](#step-4---load-it-to-the-camera)
- [Step 5 - Stream the detections](#step-5---stream-the-detections)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Learn more](#learn-more)

## What you need

- [ ] A **RealSense D555, D585 or D585F**, connected over **USB**
- [ ] The camera **unlocked**, with **firmware 7.61 or later** ([how to update](./viewer-sw-fw-update.md))
- [ ] The **RealSense SDK** from the `development` branch, which includes `rs-nn-load` ([build it](#build-the-sdk))
- [ ] **100 or more images** from the scenes where the camera will run, 8-bit RGB, in a zip, for the conversion
- [ ] An account on [RealSense Perception][perception-site], to convert

> [!NOTE]
> D555 over Ethernet, D585 over GMSL, D585S and D535 can't load models. Run `rs-nn-load -l` to check your camera.

## Step 1 - Get the pre-trained model

Start from the **person detector** in [RealSense AI Models][model-zoo]: **DAMO-YOLO Nano-middle**, 416 × 416 input, one class (person). Its page lists its accuracy and the data it was trained on.

> [!TIP]
> If the pre-trained detector already works well in your scenes, skip to [Step 3](#step-3---convert-it-for-the-camera) and convert it as it is.

## Step 2 - Fine-tune it on your data (optional)

Train the detector on images from your own scenes, as described in the [training guide][training-guide]. The camera runs only this network, so keep it as it is:

| Keep | Value |
| --- | --- |
| Network | DAMO-YOLO Nano-middle |
| Input size | 416 × 416 |
| Classes | 1 (person) |
| Export format | ONNX, **raw outputs** (no post-processing, no NMS), **batch size 1** |

The conversion in Step 3 checks that the model still fits the camera and tells you if it doesn't.

> [!IMPORTANT]
> Other networks, including our other models, are not supported yet.

## Step 3 - Convert it for the camera

1. Sign in to [RealSense Perception][convert].
2. Upload your **ONNX model** and a **zip of 100 or more images** from your scenes (8-bit RGB).
3. Wait **20 minutes to 2.5 hours**. You can close the page: you get an email when the package is ready.
4. Download the package, a **`.hkrp`** file.

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/convert/"><img src="https://img.shields.io/badge/Convert%20a%20model-%E2%86%92-22D3EE?style=for-the-badge" alt="Convert a model"/></a>
</p>

## Step 4 - Load it to the camera

### Build the SDK

`rs-nn-load` is built with the SDK tools, which are on by default (`BUILD_TOOLS`). On Linux:

```sh
git clone -b development https://github.com/realsenseai/librealsense.git
cd librealsense && mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release -DBUILD_PYTHON_BINDINGS=ON
cmake --build . --parallel
```

On Windows, or for the first-time setup on Linux (udev rules, kernel), see [Windows](./installation_windows.md) and [Linux](./installation.md).

### Upload with `rs-nn-load`

Stop any app that streams Object Detection, then:

```sh
rs-nn-load -l                          # list cameras that accept models
rs-nn-load -f person-detector.hkrp     # upload; add -s <serial> if more than one is connected
```

<p align="center">
  <img src="img/nn-models/terminal.svg" alt="rs-nn-load lists a D585, uploads person-detector.hkrp and the camera reconnects with the new model" width="85%"/>
</p>

The camera installs the model, resets and comes back with it. The model stays on the camera after power-off.

> [!WARNING]
> Don't disconnect the camera during the upload. If the upload doesn't complete, wait a minute before reconnecting the camera, as it may still be writing the model, then upload again.

All the flags are in the [`rs-nn-load` readme](../tools/nn-load/readme.md).

### Or upload from your own code

<details open>
<summary><b>Python</b></summary>

```python
import pyrealsense2 as rs

dev = rs.context().query_devices()[0]
if not dev.is_nn_loader():
    raise SystemExit("This camera can't load models")

loader = dev.as_nn_loader()
supported, reason = loader.is_upload_supported()
if not supported:
    raise SystemExit(reason)

# Blocks until the model is installed, then the camera resets and reconnects
loader.nn_upload("person-detector.hkrp", callback=lambda p: print(f"\r{p:.0%}", end=""))
```

</details>

<details>
<summary><b>C++</b></summary>

```cpp
#include <librealsense2/rs.hpp>
#include <fstream>
#include <iostream>
#include <iterator>

rs2::context ctx;
rs2::nn_loader loader( ctx.query_devices().front() );
std::string reason;
if( ! loader || ! loader.is_upload_supported( &reason ) )
    throw std::runtime_error( reason.empty() ? "This camera can't load models" : reason );

std::ifstream file( "person-detector.hkrp", std::ios::binary );
std::vector< uint8_t > package( ( std::istreambuf_iterator< char >( file ) ), std::istreambuf_iterator< char >() );

// Blocks until the model is installed, then the camera resets and reconnects
loader.nn_upload( package, []( float progress ) { std::cout << "\r" << int( progress * 100 ) << "%"; } );
```

The [nn-load example](../examples/nn-load) also waits for the camera to reconnect and then prints its detections.

</details>

## Step 5 - Stream the detections

Each detection has a **class**, a **score** (0 - 100), a **bounding box** in color pixels and the **distance** to the object in meters. Object Detection runs on top of the Color stream, so always enable Color with it.

<p align="center">
  <img src="img/nn-models/streaming.svg" alt="Illustration: people in the color image with boxes labeled Person, score and distance" width="85%"/>
</p>

### In the RealSense Viewer

1. Run `realsense-viewer`.
2. Turn on the **Color** stream.
3. Turn on **Object Detection** on the **Perception** sensor.

The Viewer draws the detections on the color image.

### In your own code

<details open>
<summary><b>Python</b></summary>

```python
import pyrealsense2 as rs

pipe, cfg = rs.pipeline(), rs.config()
cfg.enable_stream(rs.stream.color)
cfg.enable_stream(rs.stream.object_detection)
pipe.start(cfg)

while True:
    frames = pipe.wait_for_frames()
    od = frames.get_object_detection_frame()  # may be missing: detections can come slower than color
    if not od:
        continue
    for i in range(od.get_detection_count()):
        d = od.get_detection(i)
        print(f"class {d.class_id}  {d.score}%  "
              f"box ({d.top_left_x},{d.top_left_y})-({d.bottom_right_x},{d.bottom_right_y})  {d.depth:.2f} m")
```

For boxes drawn on the live image with OpenCV, run [object_detection_example.py](../wrappers/python/examples/object_detection_example.py).

</details>

<details>
<summary><b>C++</b></summary>

```cpp
rs2::pipeline pipe;
rs2::config cfg;
cfg.enable_stream( RS2_STREAM_COLOR );
cfg.enable_stream( RS2_STREAM_OBJECT_DETECTION );
pipe.start( cfg );

while( true )
{
    rs2::frameset frames = pipe.wait_for_frames();
    rs2::object_detection_frame od = frames.get_object_detection_frame();
    if( ! od )
        continue;
    for( unsigned i = 0; i < od.get_detection_count(); ++i )
    {
        rs2_object_detection d = od.get_detection( i );
        std::cout << "class " << d.class_id << "  " << d.score << "%  " << d.depth << " m\n";
    }
}
```

The full program is the [object-detection example](../examples/object-detection/rs-object-detection.cpp).

</details>

## Troubleshooting

| You see | What to do |
| --- | --- |
| `NN model upload is not supported on this camera` | Use a D555, D585 or D585F over USB |
| `NN model upload is not supported by this camera's firmware` | Update the firmware to 7.61 or later ([how](./viewer-sw-fw-update.md)) |
| `... because it is locked` | In this release, models can only be loaded to unlocked cameras |
| `stop Object Detection before uploading` | Close the Viewer or any app that streams Object Detection, then upload again |
| `No NN loader device was found` | Check the USB cable and that `rs-nn-load -l` lists the camera |
| Upload stopped halfway | Wait a minute, reconnect the camera and upload again |
| Viewer: `Object detection needs a Color stream running` | Turn on Color first |
| Object Detection won't start on a D585 with two color sensors | Turn off dual RGB rectification ([stream rules](./perception.md#stream-rules)) |
| The conversion rejected the model | Check the [rules in Step 2](#step-2---fine-tune-it-on-your-data-optional): same network, 416 × 416, one class, raw outputs, batch 1 |

## FAQ

<details>
<summary><b>Does my computer run the model?</b></summary>

No. The camera runs it and reports each object it finds with its distance. Your computer only reads the results.
</details>

<details>
<summary><b>Which models can I load?</b></summary>

The DAMO-YOLO Nano-middle person detector, as it is or fine-tuned. Other networks are not supported yet.
</details>

<details>
<summary><b>How long does the conversion take?</b></summary>

20 minutes to 2.5 hours. You get an email when the package is ready.
</details>

<details>
<summary><b>Does the model survive a reboot?</b></summary>

Yes. `rs-nn-load` writes it to the camera's flash.
</details>

<details>
<summary><b>Do I need an account?</b></summary>

Only to convert a model on [RealSense Perception][perception-site]. The models, the guides and the SDK are open to all.
</details>

## Learn more

| | |
| --- | --- |
| :globe_with_meridians: [RealSense Perception][perception-site] | Convert models and read the full guides |
| :package: [RealSense AI Models][model-zoo] | The pre-trained models and their accuracy |
| :wrench: [`rs-nn-load` tool](../tools/nn-load/readme.md) | All the upload flags |
| :computer: [nn-load example](../examples/nn-load) | Upload a model and print its detections, in C++ |
| :eyes: [object-detection example](../examples/object-detection) | Stream detections, in C++ |
| :snake: [object_detection_example.py](../wrappers/python/examples/object_detection_example.py) | Draw detections on the live image, in Python |
| :books: [Perception on D5x5 cameras](./perception.md) | The Perception sensor, its streams and their rules |
| :page_facing_up: [`rs_nn.h`](../include/librealsense2/h/rs_nn.h) / [`rs_nn.hpp`](../include/librealsense2/hpp/rs_nn.hpp) | The NN upload API |

<!-- RealSense Perception site links: update when the site is published, with the button links at the top and in Step 3 -->
[perception-site]: https://rs-claw-01.realsenseai.com:8443/
[convert]: https://rs-claw-01.realsenseai.com:8443/convert/
[model-zoo]: http://10.189.198.77:4321/realsense-ai-models/
[training-guide]: http://10.189.198.77:4321/realsense-ai-models/docs/detection/guides/training/
