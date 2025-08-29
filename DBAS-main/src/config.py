"""
Configuration settings for DBAS
"""
import os

# Camera settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30

# Detection thresholds - Focused on forward head tilt and eye closure only
EYE_AR_THRESH = 0.22  # Eye aspect ratio threshold for drowsiness (balanced for real drowsiness)
EYE_AR_CONSEC_FRAMES = 30  # Consecutive frames below threshold for drowsiness (1 second at 30fps)
BLINK_RATE_THRESH = 0  # Disabled - not used for drowsiness detection
YAWN_THRESH = 1.0  # Disabled - set very high so it never triggers
HEAD_TILT_THRESH = 15  # Forward head tilt threshold (head nodding/dropping forward)

# Alert timing (in seconds)
WARNING_TIME = 3  # Time before warning alert
CRITICAL_TIME = 5  # Time before critical alert

# YOLO model settings
YOLO_MODEL_PATH = "yolov8n.pt"  # Use YOLOv8 nano model
SEATBELT_MODEL_PATH = "models/seatbelt_model.pt"
SMOKING_MODEL_PATH = "models/smoking_model.pt"
CONFIDENCE_THRESH = 0.3  # Lowered for better detection
NMS_THRESH = 0.4

# YOLO class IDs for detection (COCO dataset)
DEVICE_CLASSES = [67]  # Cell Phone (main target)
ALL_DEVICE_CLASSES = [62, 63, 65, 67, 73]  # TV Monitor, Laptop, Remote, Cell Phone, Book
FOOD_DRINK_CLASSES = [39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55]
# Bottle, Wine glass, Cup, Fork, Knife, Spoon, Bowl, Banana, Apple, Sandwich, Orange, Broccoli, Carrot, Hot dog, Pizza, Donut, Cake

# Audio settings
AUDIO_PATH = "audios"
AUDIO_VOLUME = 0.7

# MediaPipe is used for face detection (no external model files needed)

# Alert states
ALERT_NORMAL = "NORMAL"
ALERT_WARNING = "WARNING" 
ALERT_CRITICAL = "CRITICAL"

# Colors for display (BGR format)
COLOR_GREEN = (0, 255, 0)
COLOR_YELLOW = (0, 255, 255)
COLOR_RED = (0, 0, 255)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
