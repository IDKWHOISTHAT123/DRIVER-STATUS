# Driver Behaviour Analysis System (DBAS) - Python Implementation

A Python-based application for monitoring and analyzing driver behaviour in real-time. This is a complete reimplementation of the original ROS-based DBAS system, designed to work on Windows, Linux, and macOS.

## Features

- **Real-time Driver Monitoring**: Continuous analysis of driver behavior through camera feed
- **Multi-platform Support**: Works on Windows, Linux, and macOS
- **Comprehensive Detection**: Multiple behavior analysis modules

## Requirements

- Python 3.8+
- OpenCV 4.5.0+
- Dlib
- YOLOv5 (ultralytics)
- NumPy, SciPy
- Pygame (for audio alerts)
- Tkinter (for GUI)

This Python implementation provides real-time monitoring and analysis of driver behavior through computer vision and machine learning. The system detects the following driver behavior use cases:
1. **Drowsiness** - The system detects whether the driver is in a drowsy state or not based on five conditions:
	 - *Closed eye duration:* If the eyes are closed for a certain amount of time continuously checked via the eye aspect ratios (EAR) from the shape detected using Dlib library
	 - *Head tilt angle:* If the head is observed to tilt more than 10 degrees on either side for a certain    amount of time continuously - checked from the angle of the line joining the eye centers
	 - *Eye blink rate:* If the person is blinking less than 10 times per minute - checked from the EAR
	 - *Yawn rate:* If the person is yawning more than once per minute - checked from the size of the mouth opening
	 - A face is not detected in the camera feed

	Based on which of the five conditions are satisfied, the program concludes that the person is in any one of three states (alert - normal, semi-alert - warning, not alert - critical) and issues an appropriate alert.

2. **Device Usage** - The system detects whether the driver is using electronic devices (particularly cell phones) for a long period of time, in which case it concludes that the person is in a semi-alert - warning or not-alert - critical state based on the duration of the object captured in camera and issues an appropriate alert.
	- *DNN Framework* - YOLOv5
	- *Devices detected* - TV Monitor (62), Laptop (63), Remote (65), Cell Phone (67), Book (73)
3. **Eating/Drinking** - The system detects whether the driver is consuming food/drinks for a long period of time, in which case it concludes that the person is in a semi-alert - warning or not-alert - critical state based on the duration of the object captured in camera and issues an appropriate alert.
	- *DNN Framework* - YOLOv5
	- *Items detected* - Bottle (39), Wine glass  (40), Cup (41), Fork (42), Knife (43), Spoon (44), Bowl (45), Banana (46), Apple (47), Sandwich (48), Orange (49), Broccoli (50), Carrot (51), Hot dog (52), Pizza (53), Donut (54), Cake (55)
4. **Smoking** - The system detects whether the driver is smoking for a long period of time, in which case it concludes that the person is in a semi-alert - warning or not-alert - critical state based on the duration of the object captured in camera and issues an appropriate alert.
	- *ML Object Detection Framework* - Pre-trained YOLOv5 DNN model (exported in ONNX format)
5. **Seat belt** - The system detects whether the driver is wearing a seat belt or not. When the driver is not wearing a seat belt it concludes that the person is in a semi-alert - warning or not-alert - critical state based on the duration captured in camera and issues an appropriate alert.
	- *ML Object Detection Framework* - Custom-trained YOLOv5 DNN model (exported in ONNX format)
6. **Impairment by Alcohol/Drugs/Prescription** - Using the general YOLOv5 DNN framework discussed below under *3. Eating/Drinking* that checks for food and beverage items used by the driver, the system can detect consumption of alcoholic drinks while driving.
Using the pre-trained YOLOv5 DNN model discussed below under *4. Smoking*, the system can detect consumption of drugs via cigarettes.
7. **Fatigue/Ignorance** - Symptoms of fatigue are checked with the Drowsiness Detection module (discussed under *1. Drowsiness*), and appropriately alerted to the user.
The Drowsiness detection module also detects when the driver is not focused on the road or is not visible in the camera, thereby detecting signs of ignorant behaviour.

In the application window, the program displays:
- Real-time camera feed with detection overlays
- Eye aspect ratio and mouth aspect ratio values
- Blink rate and yawn rate per minute
- Head tilt angle
- Device usage detection
- Food/beverage consumption detection
- Smoking detection
- Seatbelt usage status
- Overall alertness state (Normal/Warning/Critical)

Audio alerts are played using the existing audio files for different warning and critical states.

![Car_4](https://github.com/rishn/DBAS/blob/main/assets/Car_4.png)
![Car_1](https://github.com/rishn/DBAS/blob/main/assets/Car_1.png)
![Car_3](https://github.com/rishn/DBAS/blob/main/assets/Car_3.png)
![Car_2](https://github.com/rishn/DBAS/blob/main/assets/Car_2.png)

## Demos

https://github.com/rishn/DBAS/assets/91053141/d273e78a-bd3a-4c6d-ac9b-5319bd201197

https://github.com/rishn/DBAS/assets/91053141/9492f15e-a066-4f53-a357-e4aff60c9ad6

https://github.com/rishn/DBAS/assets/91053141/f01228ef-0d8d-4e3e-8339-f2e3885402b8

https://github.com/rishn/DBAS/assets/91053141/5f75ba31-aaf7-495e-bce8-3405649a9446

https://github.com/rishn/DBAS/assets/91053141/28bfe589-1e93-4384-a727-a940d68e3ef2

https://github.com/rishn/DBAS/assets/91053141/211b4714-5f37-4598-9a6e-b11dde958552

https://github.com/rishn/DBAS/assets/91053141/5caa7eff-ab42-4375-9694-61bc1bb4f46d

https://github.com/rishn/DBAS/assets/91053141/638dc73c-d837-4a72-b7ea-0b3066ffacf4

https://github.com/rishn/DBAS/assets/91053141/33dff907-02b7-44e5-9eb1-29bab46c9eca

## Installation and Setup

### Prerequisites
- Python 3.8 or higher
- Webcam or camera device
- Windows, Linux, or macOS

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DBAS-main
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run setup script**
   ```bash
   python setup.py
   ```
   This will:
   - Create necessary directories
   - Download the dlib face landmark predictor model
   - Set up the project structure

4. **Download YOLOv5 models** (optional for enhanced detection)
   - The basic YOLOv5 model will be downloaded automatically
   - For custom seatbelt and smoking detection, you'll need to train or obtain custom models

### Running the Application

```bash
python run_dbas.py
```

Or alternatively:
```bash
python -m src.main_app
```

### Controls
- Press 'q' to quit the application
- The application will automatically detect your default camera

## Project Structure

```
DBAS-main/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   ├── utils.py               # Utility functions
│   ├── drowsiness_detector.py # Drowsiness detection module
│   ├── object_detector.py     # Object detection module
│   ├── alert_system.py        # Alert and notification system
│   └── main_app.py           # Main application
├── models/                    # AI models directory
├── audios/                   # Audio alert files
├── assets/                   # Demo images and videos
├── requirements.txt          # Python dependencies
├── setup.py                 # Setup script
├── run_dbas.py             # Main entry point
└── README.md               # This file
```

## Configuration

Edit `src/config.py` to customize:
- Camera settings (resolution, FPS)
- Detection thresholds
- Alert timing
- Model paths
- Audio settings

## Features in Detail

### Drowsiness Detection
- **Eye Aspect Ratio (EAR)**: Detects closed eyes
- **Head Tilt**: Monitors head position
- **Blink Rate**: Tracks blinking frequency
- **Yawn Detection**: Identifies yawning behavior
- **Face Detection**: Ensures driver is present

### Object Detection
- **Device Usage**: Detects phones, laptops, tablets
- **Food/Beverage**: Identifies eating and drinking
- **Smoking**: Detects smoking activity
- **Seatbelt**: Monitors seatbelt usage

### Alert System
- **Visual Alerts**: Color-coded status indicators
- **Audio Alerts**: Voice warnings for different scenarios
- **Three Alert Levels**: Normal, Warning, Critical

## Troubleshooting

### Common Issues

1. **Camera not detected**
   - Check camera permissions
   - Try different camera indices in config.py
   - Ensure no other applications are using the camera

2. **Dlib model not found**
   - Run `python setup.py` again
   - Manually download from: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2

3. **Audio not working**
   - Check audio file paths in audios/ directory
   - Verify pygame installation
   - Check system audio settings

4. **Poor detection accuracy**
   - Ensure good lighting conditions
   - Position camera at eye level
   - Adjust detection thresholds in config.py

## Development

### Adding Custom Models
1. Train your custom YOLO models for specific detection tasks
2. Place model files in the `models/` directory
3. Update paths in `src/config.py`

### Extending Functionality
- Add new detection modules in `src/`
- Implement additional alert types in `alert_system.py`
- Customize the UI in `main_app.py`

## License

This project is licensed under the GNU Affero General Public License v3.0 - see the LICENSE file for details.
