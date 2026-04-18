# AI4Sight 👁️ (Docilis Vision Engine)

AI4Sight is an assistive spatial awareness and hazard detection system designed for visually impaired users, built to run efficiently on a Raspberry Pi 4. The system uses a real-time object detection model combined with spatial and proximity logic to provide directional voice guidance (e.g., "Warning! Chair directly in front of you").

## 🚀 Key Features

*   **Real-time Object Detection:** Powered by a lightweight YOLO11-NCNN model optimized for edge devices.
*   **Spatial & Proximity Logic:** Analyzes the bounding boxes of detected objects to determine their location relative to the user (left, right, center) and calculates proximity based on vertical height ratio.
*   **Intelligent Voice Feedback:** Uses `espeak` to generate context-aware spoken alerts with dynamic phrasing. It includes a cooldown system to prevent auditory overload.
*   **Hardware Safety Checks:** Continuously monitors the Raspberry Pi's power status via `vcgencmd` to alert the user of critical battery levels or voltage drops.
*   **Hazard Prioritization:** Automatically sorts detected objects by size/proximity so the most immediate threat in the frame is announced first.

## 🛠️ Hardware Requirements

*   Raspberry Pi 4 (or newer)
*   Raspberry Pi Camera Module
*   Speaker or Headphones (for audio feedback)
*   Battery Pack/Power Supply

## 📦 Software Dependencies

Ensure the following packages are installed on your system:

*   Python 3.x
*   `opencv-python` (cv2)
*   `ultralytics`
*   `picamera2` (requires Raspberry Pi OS Bullseye/Bookworm)
*   `espeak` (System dependency: `sudo apt-get install espeak`)

The system specifically expects a pre-exported NCNN model folder named `yolo11n_ncnn_model` in the root directory.

## 🚀 Getting Started

1.  Clone this repository to your Raspberry Pi.
2.  Ensure your camera module is enabled and connected.
3.  Install the required Python dependencies.
4.  Run the system:

```bash
python3 detect_hazards.py
```

Press `q` on the preview window to exit the application.
