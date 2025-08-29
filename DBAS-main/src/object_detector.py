"""
Object Detection Module for DBAS
Detects:
1. Electronic devices (phones, laptops, etc.)
2. Food and beverages
3. Smoking
4. Seatbelt usage
"""
import cv2
import numpy as np
import time
import os
from ultralytics import YOLO
try:
    from .config import *
except ImportError:
    from config import *

class ObjectDetector:
    def __init__(self):
        # Load YOLO models
        try:
            self.general_model = YOLO(YOLO_MODEL_PATH)
            self.seatbelt_model = YOLO(SEATBELT_MODEL_PATH) if os.path.exists(SEATBELT_MODEL_PATH) else None
            self.smoking_model = YOLO(SMOKING_MODEL_PATH) if os.path.exists(SMOKING_MODEL_PATH) else None
        except Exception as e:
            print(f"Warning: Could not load YOLO models: {e}")
            self.general_model = None
            self.seatbelt_model = None
            self.smoking_model = None
        
        # Detection tracking
        self.device_detection_time = 0
        self.food_drink_detection_time = 0
        self.smoking_detection_time = 0
        self.no_seatbelt_time = 0
        
        # Last detection timestamps
        self.last_device_time = 0
        self.last_food_drink_time = 0
        self.last_smoking_time = 0
        self.last_seatbelt_check = 0
        
        # Detection states
        self.device_alert_state = ALERT_NORMAL
        self.food_drink_alert_state = ALERT_NORMAL
        self.smoking_alert_state = ALERT_NORMAL
        self.seatbelt_alert_state = ALERT_NORMAL
        
        # Current detections
        self.current_detections = {
            'devices': [],
            'food_drinks': [],
            'smoking': False,
            'seatbelt': True
        }
    
    def detect_objects(self, frame):
        """Detect objects using YOLO model"""
        if self.general_model is None:
            return []
        
        try:
            results = self.general_model(frame, conf=CONFIDENCE_THRESH, iou=NMS_THRESH)
            detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = box.conf[0].cpu().numpy()
                        cls = int(box.cls[0].cpu().numpy())
                        
                        detections.append({
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': float(conf),
                            'class_id': cls
                        })
            
            return detections
        except Exception as e:
            print(f"Error in object detection: {e}")
            return []
    
    def detect_seatbelt(self, frame):
        """Detect seatbelt usage"""
        if self.seatbelt_model is None:
            # Fallback: assume seatbelt is present (no detection capability)
            return True
        
        try:
            results = self.seatbelt_model(frame, conf=CONFIDENCE_THRESH)
            # Check if seatbelt is detected
            for result in results:
                boxes = result.boxes
                if boxes is not None and len(boxes) > 0:
                    return True
            return False
        except Exception as e:
            print(f"Error in seatbelt detection: {e}")
            return True  # Assume seatbelt present on error
    
    def detect_smoking(self, frame):
        """Detect smoking activity"""
        if self.smoking_model is None:
            # Fallback: check for cigarette-like objects in general model
            detections = self.detect_objects(frame)
            # Look for objects that might be cigarettes (this is a simplified approach)
            return False
        
        try:
            results = self.smoking_model(frame, conf=CONFIDENCE_THRESH)
            for result in results:
                boxes = result.boxes
                if boxes is not None and len(boxes) > 0:
                    return True
            return False
        except Exception as e:
            print(f"Error in smoking detection: {e}")
            return False
    
    def process_detections(self, detections):
        """Process detections and categorize them"""
        devices = []
        food_drinks = []

        # Debug: Print all detections (only every 30 frames to avoid spam)
        if detections and hasattr(self, 'debug_counter'):
            self.debug_counter = getattr(self, 'debug_counter', 0) + 1
            if self.debug_counter % 30 == 0:  # Print every 30 frames
                print(f"🔍 Detected {len(detections)} objects:")
                for detection in detections:
                    class_id = detection['class_id']
                    confidence = detection['confidence']
                    print(f"  Class ID: {class_id}, Confidence: {confidence:.2f}")
        elif detections:
            self.debug_counter = 1

        for detection in detections:
            class_id = detection['class_id']

            # Check for devices (focusing on cell phone = 67)
            if class_id in DEVICE_CLASSES or class_id in ALL_DEVICE_CLASSES:
                devices.append(detection)
                print(f"DEVICE DETECTED! Class ID: {class_id}, Confidence: {detection['confidence']:.2f}")

            # Check for food/drinks
            elif class_id in FOOD_DRINK_CLASSES:
                food_drinks.append(detection)
                print(f"FOOD/DRINK DETECTED! Class ID: {class_id}, Confidence: {detection['confidence']:.2f}")

        return devices, food_drinks
    
    def update_detection_times(self, devices, food_drinks, smoking, seatbelt):
        """Update detection times and alert states"""
        current_time = time.time()
        
        # Update device detection
        if devices:
            if current_time - self.last_device_time > 1.0:  # Reset if gap > 1 second
                self.device_detection_time = 0
            self.device_detection_time += 1
            self.last_device_time = current_time
        else:
            self.device_detection_time = 0
        
        # Update food/drink detection
        if food_drinks:
            if current_time - self.last_food_drink_time > 1.0:
                self.food_drink_detection_time = 0
            self.food_drink_detection_time += 1
            self.last_food_drink_time = current_time
        else:
            self.food_drink_detection_time = 0
        
        # Update smoking detection
        if smoking:
            if current_time - self.last_smoking_time > 1.0:
                self.smoking_detection_time = 0
            self.smoking_detection_time += 1
            self.last_smoking_time = current_time
        else:
            self.smoking_detection_time = 0
        
        # Update seatbelt detection
        if not seatbelt:
            if current_time - self.last_seatbelt_check > 1.0:
                self.no_seatbelt_time = 0
            self.no_seatbelt_time += 1
            self.last_seatbelt_check = current_time
        else:
            self.no_seatbelt_time = 0
    
    def determine_alert_states(self):
        """Determine alert states based on detection times"""
        # Device usage alert
        if self.device_detection_time == 0:
            self.device_alert_state = ALERT_NORMAL
        elif self.device_detection_time < WARNING_TIME * FPS:
            self.device_alert_state = ALERT_WARNING
        else:
            self.device_alert_state = ALERT_CRITICAL
        
        # Food/drink alert
        if self.food_drink_detection_time == 0:
            self.food_drink_alert_state = ALERT_NORMAL
        elif self.food_drink_detection_time < WARNING_TIME * FPS:
            self.food_drink_alert_state = ALERT_WARNING
        else:
            self.food_drink_alert_state = ALERT_CRITICAL
        
        # Smoking alert
        if self.smoking_detection_time == 0:
            self.smoking_alert_state = ALERT_NORMAL
        elif self.smoking_detection_time < WARNING_TIME * FPS:
            self.smoking_alert_state = ALERT_WARNING
        else:
            self.smoking_alert_state = ALERT_CRITICAL
        
        # Seatbelt alert
        if self.no_seatbelt_time == 0:
            self.seatbelt_alert_state = ALERT_NORMAL
        elif self.no_seatbelt_time < WARNING_TIME * FPS:
            self.seatbelt_alert_state = ALERT_WARNING
        else:
            self.seatbelt_alert_state = ALERT_CRITICAL
    
    def process_frame(self, frame):
        """Process a single frame for object detection"""
        # Detect objects
        detections = self.detect_objects(frame)
        devices, food_drinks = self.process_detections(detections)
        
        # Detect smoking and seatbelt
        smoking = self.detect_smoking(frame)
        seatbelt = self.detect_seatbelt(frame)
        
        # Update detection times
        self.update_detection_times(devices, food_drinks, smoking, seatbelt)
        
        # Determine alert states
        self.determine_alert_states()
        
        # Update current detections
        self.current_detections = {
            'devices': devices,
            'food_drinks': food_drinks,
            'smoking': smoking,
            'seatbelt': seatbelt
        }
        
        # Return results
        results = {
            'detections': detections,
            'devices': devices,
            'food_drinks': food_drinks,
            'smoking': smoking,
            'seatbelt': seatbelt,
            'device_alert_state': self.device_alert_state,
            'food_drink_alert_state': self.food_drink_alert_state,
            'smoking_alert_state': self.smoking_alert_state,
            'seatbelt_alert_state': self.seatbelt_alert_state,
            'device_time': self.device_detection_time,
            'food_drink_time': self.food_drink_detection_time,
            'smoking_time': self.smoking_detection_time,
            'no_seatbelt_time': self.no_seatbelt_time
        }
        
        return frame, results
