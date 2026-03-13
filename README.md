# Camera Viewer Example

A ROS2 Python package that subscribes to a camera image topic and displays live frames in an OpenCV window. Press **`s`** to save a frame and **`q`** to quit.

## Prerequisites

| Requirement | Notes |
|---|---|
| ROS2 (Humble or newer) | [Installation guide](https://docs.ros.org/en/humble/Installation.html) |
| `rclpy` | Included with ROS2 |
| `sensor_msgs` | Included with ROS2 |
| `cv_bridge` | `sudo apt install ros-$ROS_DISTRO-cv-bridge` |
| `python3-opencv` | `sudo apt install python3-opencv` |
| `colcon` | `sudo apt install python3-colcon-common-extensions` |

A camera driver that publishes `sensor_msgs/Image` messages is also required. The [usb_cam](https://index.ros.org/p/usb_cam/) package works well with USB webcams:

```bash
sudo apt install ros-$ROS_DISTRO-usb-cam
```

## Building

1. Clone this repository into a ROS2 workspace `src` directory:

   ```bash
   mkdir -p ~/ros2_ws/src
   cd ~/ros2_ws/src
   git clone https://github.com/UI-HandBuiltRobot/Camera_viewer_Example.git
   ```

2. Source your ROS2 installation:

   ```bash
   source /opt/ros/$ROS_DISTRO/setup.bash
   ```

3. Build the package from the workspace root:

   ```bash
   cd ~/ros2_ws
   colcon build --packages-select camera_viewer
   ```

4. Source the workspace overlay:

   ```bash
   source install/setup.bash
   ```

## Running

### Start a camera driver

If you are using a USB webcam, launch `usb_cam` with the provided configuration file:

```bash
ros2 run usb_cam usb_cam_node_exe --ros-args --params-file src/Camera_viewer_Example/usb_cam_params.yaml
```

The default configuration publishes frames from `/dev/video0` at 1920×1080 and 10 fps on the `/image_raw` topic. Edit `usb_cam_params.yaml` to match your camera.

### Start the camera viewer node

```bash
ros2 run camera_viewer camera_viewer_node
```

An OpenCV window titled **Camera Viewer** will open and display the live feed.

### Overriding default parameters

| Parameter | Default | Description |
|---|---|---|
| `image_topic` | `/image_raw` | Image topic to subscribe to |
| `save_directory` | `~/images` | Directory where captured frames are saved |

Pass parameters on the command line with `--ros-args`:

```bash
ros2 run camera_viewer camera_viewer_node --ros-args \
  -p image_topic:=/camera/image_raw \
  -p save_directory:=/home/$USER/captures
```

## Key Bindings

| Key | Action |
|---|---|
| `s` | Save the current frame as a timestamped JPEG in `save_directory` |
| `q` | Quit the node and close the window |

Saved files are named `capture_YYYYMMDD_HHMMSS_ms.jpg` where `ms` is the millisecond component.

## Package Structure

```
src/camera_viewer/
├── camera_viewer/
│   ├── __init__.py
│   └── camera_viewer_node.py   # Main ROS2 node
├── config/
│   └── usb_cam_params.yaml     # Example camera driver configuration
├── package.xml
├── setup.cfg
└── setup.py
```
