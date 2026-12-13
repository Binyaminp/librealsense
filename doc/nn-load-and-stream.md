<p align="center">
  <img src="img/realsense-logo-light-mode.png#gh-light-mode-only" alt="RealSense" width="22%"/>
  <img src="img/realsense-logo-dark-mode.png#gh-dark-mode-only" alt="RealSense" width="22%"/>
</p>

<picture>
  <source media="(max-width: 600px)" srcset="img/nn-models/steps-bar-narrow.svg"/>
  <img src="img/nn-models/steps-bar.svg" alt="Steps: 1. Browse models, 2. Train on your data, 3. Convert for the camera, 4. Load and run (this page)" width="100%"/>
</picture>

<h1 align="center">Load Your Trained Weights and Stream Detections</h1>

<p align="center">
  You trained our object detector on your data and converted it into a weights package (<code>.hkrp</code>) on RealSense Perception. Load it to a <b>D555</b>, <b>D585</b> or <b>D585F</b> with the RealSense SDK, and the camera's detector runs with your weights. Then stream what it detects, with the distance to each object in meters.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Cameras-D555%20%7C%20D585%20%7C%20D585F-0077a3" alt="Cameras: D555, D585, D585F"/>
  <img src="https://img.shields.io/badge/Firmware-7.61%2B-0077a3" alt="Firmware 7.61 or later"/>
  <img src="https://img.shields.io/badge/Connection-USB-0077a3" alt="Connection: USB"/>
</p>

> [!TIP]
> This page is **step 4**. No `.hkrp` file yet? Steps 1 - 3 are in [Train the RealSense Object Detector on Your Data](./nn-models.md).

**Contents:** [What you need](#what-you-need) · [Set up the SDK](#set-up-the-sdk) · [Load the weights](#load-the-weights) · [Stream the detections](#stream-the-detections) · [Troubleshooting](#troubleshooting) · [FAQ](#faq) · [Learn more](#learn-more)

---

## What you need

- [ ] A **RealSense D555, D585 or D585F**, connected over **USB**
- [ ] **Firmware 7.61 or later** on the camera ([how to update](./viewer-sw-fw-update.md))
- [ ] Your weights package, for example `my-detector.hkrp`, downloaded from [RealSense Perception][perception-site]
- [ ] The **RealSense SDK** from the `development` branch, which includes `rs-nn-load` ([set it up](#set-up-the-sdk))

> [!NOTE]
> D555 over Ethernet, D585 over GMSL, D585S and D535 can't load weights.

## Set up the SDK

Build the SDK from the `development` branch. `rs-nn-load` is built with the SDK tools, which are on by default. The Python code on this page needs the `pyrealsense2` from this build: an older one installed with `pip` doesn't have the model upload or Object Detection.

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

## Load the weights

Load them in the RealSense Viewer, with `rs-nn-load`, or from your own code. Each writes them to the camera's flash, so they stay after a power-off.

### In the RealSense Viewer

<img src="img/nn-models/viewer-load-button.png" align="right" width="240" alt="Viewer panel: Perception expanded, with the Load NN Weights button at the top of its section"/>

1. Run `realsense-viewer`, and stop the camera's streams: **Load NN Weights** is greyed out while the camera streams.
2. Expand **Perception** and click **Load NN Weights**, at the top of its section; it shows only on a camera that accepts weights.
3. Click **Browse...** and choose your package (`my-detector.hkrp`). Check its size, the camera and the firmware the dialog shows, and click **Load**.
4. Keep the camera connected. The dialog shows the progress while it sends the package, writes the weights and waits for the camera to restart, then says **The camera restarted with your weights**. Click **Close**.

<br clear="all"/>

<p align="center">
  <img src="img/nn-models/viewer-load-dialog.png" width="32%" alt="Load Your Weights: the package picked, with its size, the camera and its firmware; Ready to load"/>
  <img src="img/nn-models/viewer-load-progress.png" width="32%" alt="Loading Weights: Sending the package to the camera, 71%"/>
  <img src="img/nn-models/viewer-load-done.png" width="32%" alt="Weights Loaded: The camera restarted with your weights, 100%"/>
</p>

If the camera refuses the package, the dialog shows why, with the SDK's error.

### With rs-nn-load

Stop any app that streams Object Detection, then:

```sh
rs-nn-load -l                          # list cameras that accept weights
rs-nn-load -f my-detector.hkrp     # upload; add -s <serial> if more than one is connected
```

<p align="center">
  <img src="img/nn-models/terminal.svg" alt="rs-nn-load lists a D585, uploads my-detector.hkrp and the camera reconnects with the new weights" width="85%"/>
</p>

The camera installs the weights, resets and comes back with them. When `rs-nn-load` prints `reconnected with the new NN model`, it's done.

> [!WARNING]
> Don't disconnect the camera during the upload. If the upload doesn't complete, wait a minute before reconnecting the camera, as it may still be writing the weights, then upload again.

All the flags are in the [`rs-nn-load` readme](../tools/nn-load/readme.md).

### Or load it from your own code

<details open>
<summary><b>Python</b></summary>

```python
import pyrealsense2 as rs

dev = rs.context().query_devices()[0]
if not dev.is_nn_loader():
    raise SystemExit("This camera can't load weights")

loader = dev.as_nn_loader()
supported, reason = loader.is_upload_supported()
if not supported:
    raise SystemExit(reason)

# Blocks until the weights are installed, then the camera resets and reconnects
loader.nn_upload("my-detector.hkrp", callback=lambda p: print(f"\r{p:.0%}", end=""))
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
        throw std::runtime_error( reason.empty() ? "This camera can't load weights" : reason );

    std::ifstream file( "my-detector.hkrp", std::ios::binary );
    std::vector< uint8_t > package( ( std::istreambuf_iterator< char >( file ) ), std::istreambuf_iterator< char >() );

    // Blocks until the weights are installed, then the camera resets and reconnects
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

## Stream the detections

The camera sends its results on the **Object Detection** stream. Each detection has a **class**, a **score** (0 - 100), a **bounding box** in color image pixels and the **distance** to the object in meters. The detector runs on the color image, so always turn on the Color stream with it.

The class is a number: the index of the object class you trained the detector on. In the pre-trained detector, 0 is a person. Your app maps the numbers to names, as `CLASS_LABELS` does in [object_detection_example.py](../wrappers/python/examples/object_detection_example.py).

<p align="center">
  <img src="img/nn-models/streaming.svg" alt="Illustration: detected people and an object in the color image, each labeled with score and distance" width="85%"/>
</p>

### In the RealSense Viewer

<img src="img/nn-models/viewer-controls.png" align="right" width="300" alt="Viewer panel: RGB Camera on, and Perception on with Object Detection toggled on"/>

1. Run `realsense-viewer`.
2. Turn **RGB Camera** on. This starts the **Color** stream.
3. Expand **Perception**, the camera's sensor for perception streams (not the RealSense Perception website), and turn **Object Detection** on with the toggle on its row.
4. Turn **Perception** on.

The Viewer draws the detections on the Color view. Object Detection doesn't get a view of its own.

<br clear="all"/>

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
| `stop the Object Detection stream before uploading` | Close the Viewer or any app that streams Object Detection, then upload again |
| `No NN loader device was found` | Check the USB cable and that `rs-nn-load -l` lists the camera |
| Upload stopped halfway | Wait a minute, reconnect the camera and upload again |
| Python: `AttributeError: ... has no attribute 'is_nn_loader'` (or `object_detection`) | Python found an older `pyrealsense2`; set `PYTHONPATH` as in [Set up the SDK](#set-up-the-sdk) |
| Viewer: **Load NN Weights** is greyed out | Stop the camera's streams, then click it |
| Viewer: no **Load NN Weights** under **Perception** | The camera can't load weights: use a D555, D585 or D585F over USB, with firmware 7.61 or later |
| Viewer: `Object detection needs a Color stream running` | Turn **RGB Camera** on first, then **Perception** |
| Object Detection won't start on a D585 with two color sensors | Turn off dual RGB rectification, the setting that aligns the two color images ([stream rules](./perception.md#stream-rules)) |

## FAQ

<details>
<summary><b>Can I load the same weights to several cameras?</b></summary>

Yes. Run `rs-nn-load -f my-detector.hkrp -s <serial>` once for each camera. `rs-nn-load -l` lists their serial numbers.
</details>

<details>
<summary><b>Where do I get help?</b></summary>

For the SDK and `rs-nn-load`, open an [issue on GitHub](https://github.com/realsenseai/librealsense/issues). For the conversion and your account, use [RealSense support](https://realsenseai.com/support).
</details>

## Learn more

| Resource | What it's for |
| --- | --- |
| :house: [Train the RealSense Object Detector on Your Data](./nn-models.md) | The whole workflow, from training the detector to converting its weights |
| :globe_with_meridians: [RealSense Perception][perception-site] | Convert models and read the full guides |
| :wrench: [`rs-nn-load` tool](../tools/nn-load/readme.md) | All the upload flags |
| :computer: [nn-load example](../examples/nn-load) | Upload weights and print the detections, in C++ |
| :dart: [object-detection example](../examples/object-detection) | Stream detections, in C++ |
| :snake: [object_detection_example.py](../wrappers/python/examples/object_detection_example.py) | Draw detections on the live image, in Python |
| :books: [Perception streams on D555 / D585](./perception.md) | The Perception sensor, its streams and their rules |
| :page_facing_up: [`rs_nn.h`](../include/librealsense2/h/rs_nn.h) / [`rs_nn.hpp`](../include/librealsense2/hpp/rs_nn.hpp) | The model upload API |

<!-- RealSense Perception site link: update when the site is published -->
[perception-site]: https://rs-claw-01.realsenseai.com:8443/
