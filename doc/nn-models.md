<p align="center">
  <img src="img/nn-models/hero.svg" alt="Load a fine-tuned person detector onto D555, D585 or D585F" width="100%"/>
</p>

<h1 align="center">Run Your Own AI Model on a RealSense Camera</h1>

<p align="center">
  Fine-tune a person detector on your own images, load it to a <b>D555</b>, <b>D585</b> or <b>D585F</b>, and stream what it detects, with the distance to each person in meters.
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

**Contents:** [How it works](#how-it-works) · [What you need](#what-you-need) · [Set up the SDK](#set-up-the-sdk) · [1. Get the model](#step-1---get-the-pre-trained-model) · [2. Fine-tune](#step-2---fine-tune-it-on-your-data-optional) · [3. Convert](#step-3---convert-it-for-the-camera) · [4. Load](#step-4---load-it-to-the-camera) · [5. Stream](#step-5---stream-the-detections) · [Troubleshooting](#troubleshooting) · [FAQ](#faq) · [Learn more](#learn-more)

---

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="img/nn-models/workflow-narrow.svg"/>
  <img src="img/nn-models/workflow.svg" alt="1. Get the model, 2. Fine-tune (optional), 3. Convert, 4. Load and stream" width="100%"/>
</picture>

| Step | Where | You get |
| :---: | --- | --- |
| **1. Get the model** | [RealSense AI Models][model-zoo] | `person-detector.onnx`, the pre-trained person detector |
| **2. Fine-tune** *(optional)* | Your own training setup, following the [training guide][training-guide] | `person-detector.onnx`, trained on your images |
| **3. Convert** | [RealSense Perception][convert] | `person-detector.hkrp`, the package the camera loads |
| **4. Load & stream** | **librealsense** (this repo) | The camera streams what your model detects |

The camera runs the model. Your computer only reads the results.

<p align="center">
  <img src="img/nn-models/on-camera.svg" alt="The camera runs the model on its color and depth and sends only the detections over USB" width="100%"/>
</p>

## What you need

- [ ] A **RealSense D555, D585 or D585F**, connected over **USB**
- [ ] The camera **unlocked**, with **firmware 7.61 or later** ([how to update](./viewer-sw-fw-update.md)). See [Unlocked cameras](#unlocked-cameras) below
- [ ] The **RealSense SDK** from the `development` branch, which includes `rs-nn-load` ([set it up](#set-up-the-sdk))
- [ ] The **person detector** in ONNX format ([Step 1](#step-1---get-the-pre-trained-model))
- [ ] **100 or more images** from the scenes where the camera will run, 8-bit RGB, in a zip, for the conversion
- [ ] An account on [RealSense Perception][perception-site], to convert

> [!NOTE]
> D555 over Ethernet, D585 over GMSL, D585S and D535 can't load models.

### Unlocked cameras

In this release, models can only be loaded to unlocked cameras. Once the SDK is set up, run `rs-nn-load -l`: it lists your camera with `upload supported`, or says that it is locked. If it is locked, contact [RealSense support](https://realsenseai.com/support).

<!-- TODO(author): say what "unlocked" means and how a user gets a camera unlocked -->

## Set up the SDK

Build the SDK from the `development` branch. `rs-nn-load` is built with the SDK tools, which are on by default. The Python code in this guide needs the `pyrealsense2` from this build: an older one installed with `pip` doesn't have the model upload or Object Detection.

**Linux**

```sh
git clone -b development https://github.com/realsenseai/librealsense.git
cd librealsense && mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release -DBUILD_PYTHON_BINDINGS=ON
cmake --build . --parallel
sudo cmake --install .              # puts rs-nn-load and realsense-viewer on your PATH
export PYTHONPATH=$PWD/Release      # Python uses this build's pyrealsense2
```

<details>
<summary><b>Windows</b></summary>

```bat
git clone -b development https://github.com/realsenseai/librealsense.git
cd librealsense && mkdir build && cd build
cmake .. -DBUILD_PYTHON_BINDINGS=ON
cmake --build . --config Release --parallel
cd Release
set PYTHONPATH=%CD%
```

Run `rs-nn-load` and `realsense-viewer` from `build\Release`.

</details>

For the first-time setup (Linux udev rules and kernel, Windows drivers), see [Linux](./installation.md) and [Windows](./installation_windows.md).

## Step 1 - Get the pre-trained model

Download the **person detector** in ONNX format from [RealSense AI Models][model-zoo]: **DAMO-YOLO Nano-middle**, 416 × 416 input, one class (person). Its page lists its accuracy and the data it was trained on. This guide calls the file `person-detector.onnx`.

> [!TIP]
> If the pre-trained detector already works well in your scenes, skip to [Step 3](#step-3---convert-it-for-the-camera) and convert it as it is.

## Step 2 - Fine-tune it on your data (optional)

Train the detector on images from your own scenes, as described in the [training guide][training-guide]. The camera runs only this network, so keep it as it is:

| Keep | Value |
| --- | --- |
| Network | DAMO-YOLO Nano-middle |
| Input size | 416 × 416 |
| Classes | 1 (person) |
| Export format | ONNX, **raw outputs**, **batch size 1** |

*Raw outputs* means the model's output tensors as they are, without post-processing such as NMS (non-maximum suppression, which merges overlapping boxes into one). The camera does that post-processing itself.

The conversion in Step 3 checks that the model still fits the camera and tells you if it doesn't.

> [!IMPORTANT]
> Other networks, including our other models, are not supported yet.

## Step 3 - Convert it for the camera

1. Sign in to [RealSense Perception][convert].
2. Upload your **ONNX model** (up to 512 MB).
3. Upload your **calibration images**: a zip, up to 2 GB, of 100 or more 8-bit RGB images from the scenes where the camera will run. The conversion uses them to tune the model to the camera's hardware, so pick images that look like what the camera will see.
4. Wait **20 minutes to 2.5 hours**. You can close the page: you get an email when the package is ready.
5. Download the package, `person-detector.hkrp`. An `.hkrp` file holds the converted model, ready for the camera to load.

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/convert/"><img src="https://img.shields.io/badge/Convert%20a%20model-%E2%86%92-22D3EE?style=for-the-badge" alt="Convert a model"/></a>
</p>

## Step 4 - Load it to the camera

Stop any app that streams Object Detection, then:

```sh
rs-nn-load -l                          # list cameras that accept models
rs-nn-load -f person-detector.hkrp     # upload; add -s <serial> if more than one is connected
```

<p align="center">
  <img src="img/nn-models/terminal.svg" alt="rs-nn-load lists a D585, uploads person-detector.hkrp and the camera reconnects with the new model" width="85%"/>
</p>

The camera installs the model, resets and comes back with it. When `rs-nn-load` prints `reconnected with the new NN model`, it's done. The model is written to the camera's flash, so it stays after a power-off.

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

int main() try
{
    rs2::context ctx;
    rs2::nn_loader loader( ctx.query_devices().front() );
    std::string reason;
    if( ! loader || ! loader.is_upload_supported( &reason ) )
        throw std::runtime_error( reason.empty() ? "This camera can't load models" : reason );

    std::ifstream file( "person-detector.hkrp", std::ios::binary );
    std::vector< uint8_t > package( ( std::istreambuf_iterator< char >( file ) ), std::istreambuf_iterator< char >() );

    // Blocks until the model is installed, then the camera resets and reconnects
    loader.nn_upload( package, []( float progress ) { std::cout << "\r" << int( progress * 100 ) << "%"; } );
    return EXIT_SUCCESS;
}
catch( const std::exception & e )
{
    std::cerr << e.what() << std::endl;
    return EXIT_FAILURE;
}
```

The [nn-load example](../examples/nn-load) also waits for the camera to reconnect and then prints its detections.

</details>

## Step 5 - Stream the detections

The camera sends its results on the **Object Detection** stream. Each detection has a **class**, a **score** (0 - 100), a **bounding box** in color image pixels and the **distance** to the object in meters. The model runs on the color image, so always turn on the Color stream with it.

<p align="center">
  <img src="img/nn-models/streaming.svg" alt="Illustration: people in the color image with boxes labeled Person, score and distance" width="85%"/>
</p>

### In the RealSense Viewer

1. Run `realsense-viewer`.
2. Turn on the **Color** stream.
3. Turn on **Object Detection**. In the Viewer it is under the camera's **Perception** sensor (the camera's group of perception streams, not the RealSense Perception website).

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
#include <librealsense2/rs.hpp>
#include <iostream>

int main() try
{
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
}
catch( const std::exception & e )
{
    std::cerr << e.what() << std::endl;
    return EXIT_FAILURE;
}
```

The full program is the [object-detection example](../examples/object-detection/rs-object-detection.cpp).

</details>

## Troubleshooting

| You see | What to do |
| --- | --- |
| `NN model upload is not supported on this camera` | Use a D555, D585 or D585F over USB |
| `NN model upload is not supported by this camera's firmware` | Update the firmware to 7.61 or later ([how](./viewer-sw-fw-update.md)) |
| `... because it is locked` | See [Unlocked cameras](#unlocked-cameras) |
| `stop Object Detection before uploading` | Close the Viewer or any app that streams Object Detection, then upload again |
| `No NN loader device was found` | Check the USB cable and that `rs-nn-load -l` lists the camera |
| Upload stopped halfway | Wait a minute, reconnect the camera and upload again |
| Python: `AttributeError: ... has no attribute 'is_nn_loader'` (or `object_detection`) | Python found an older `pyrealsense2`; set `PYTHONPATH` as in [Set up the SDK](#set-up-the-sdk) |
| Viewer: `Object detection needs a Color stream running` | Turn on Color first |
| Object Detection won't start on a D585 with two color sensors | Turn off dual RGB rectification, the setting that aligns the two color images ([stream rules](./perception.md#stream-rules)) |
| The conversion rejected the model | Check the [rules in Step 2](#step-2---fine-tune-it-on-your-data-optional): same network, 416 × 416, one class, raw outputs, batch 1 |

## FAQ

<details>
<summary><b>Can I load the same model to several cameras?</b></summary>

Yes. Run `rs-nn-load -f person-detector.hkrp -s <serial>` once for each camera. `rs-nn-load -l` lists their serial numbers.
</details>

<details>
<summary><b>Where do I get help?</b></summary>

For the SDK and `rs-nn-load`, open an [issue on GitHub](https://github.com/realsenseai/librealsense/issues). For the conversion and your account, use [RealSense support](https://realsenseai.com/support).
</details>

## Learn more

| Resource | What it's for |
| --- | --- |
| :globe_with_meridians: [RealSense Perception][perception-site] | Convert models and read the full guides |
| :package: [RealSense AI Models][model-zoo] | The pre-trained models and their accuracy |
| :wrench: [`rs-nn-load` tool](../tools/nn-load/readme.md) | All the upload flags |
| :computer: [nn-load example](../examples/nn-load) | Upload a model and print its detections, in C++ |
| :dart: [object-detection example](../examples/object-detection) | Stream detections, in C++ |
| :snake: [object_detection_example.py](../wrappers/python/examples/object_detection_example.py) | Draw detections on the live image, in Python |
| :books: [Perception streams on D555 / D585](./perception.md) | The Perception sensor, its streams and their rules |
| :page_facing_up: [`rs_nn.h`](../include/librealsense2/h/rs_nn.h) / [`rs_nn.hpp`](../include/librealsense2/hpp/rs_nn.hpp) | The model upload API |

---

<h3 align="center">Ready to run your model on the camera?</h3>

<p align="center">
  <a href="https://rs-claw-01.realsenseai.com:8443/convert/"><img src="https://img.shields.io/badge/Convert%20a%20model-%E2%86%92-22D3EE?style=for-the-badge" alt="Convert a model"/></a>
</p>

<!-- RealSense Perception site links: update when the site is published, together with the four button links (two at the top, one in Step 3, one at the end) -->
[perception-site]: https://rs-claw-01.realsenseai.com:8443/
[convert]: https://rs-claw-01.realsenseai.com:8443/convert/
[model-zoo]: http://10.189.198.77:4321/realsense-ai-models/
[training-guide]: http://10.189.198.77:4321/realsense-ai-models/docs/detection/guides/training/
