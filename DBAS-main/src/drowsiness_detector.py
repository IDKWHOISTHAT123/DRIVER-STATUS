"""
Drowsiness Detection Module for DBAS
Detects drowsiness based on:
1. Eye aspect ratio (closed eyes)
2. Head tilt angle
3. Blink rate
4. Yawn detection
5. Face detection
"""
import cv2
import mediapipe as mp
import numpy as np
import time
from collections import deque
try:
    from .utils import (calculate_eye_aspect_ratio, calculate_mouth_aspect_ratio,
                       calculate_head_tilt, calculate_head_forward_tilt, get_eye_center)
    from .config import *
except ImportError:
    from utils import (calculate_eye_aspect_ratio, calculate_mouth_aspect_ratio,
                      calculate_head_tilt, calculate_head_forward_tilt, get_eye_center)
    from config import *

class DrowsinessDetector:
    def __init__(self):
        # Initialize MediaPipe face mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # MediaPipe landmark indices for eyes and mouth
        self.left_eye_indices = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.right_eye_indices = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        self.mouth_indices = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 78]
        
        # Tracking variables
        self.eye_closed_counter = 0
        self.head_tilt_counter = 0
        self.blink_counter = 0
        self.yawn_counter = 0
        self.no_face_counter = 0
        
        # Time tracking
        self.last_blink_time = time.time()
        self.last_yawn_time = time.time()
        self.minute_start_time = time.time()
        
        # Blink and yawn tracking for rates
        self.blinks_per_minute = deque(maxlen=60)  # Track blinks over 60 seconds
        self.yawns_per_minute = deque(maxlen=60)   # Track yawns over 60 seconds
        
        # Alert state
        self.alert_state = ALERT_NORMAL
        self.drowsiness_factors = {
            'closed_eyes': False,
            'head_tilt': False,
            'low_blink_rate': False,
            'high_yawn_rate': False,
            'no_face': False
        }
    
    def detect_landmarks(self, frame, rgb_frame):
        """Detect face landmarks using MediaPipe"""
        results = self.face_mesh.process(rgb_frame)

        if not results.multi_face_landmarks:
            return None, None

        # Get the first face landmarks
        face_landmarks = results.multi_face_landmarks[0]

        # Convert to numpy array with pixel coordinates
        h, w = frame.shape[:2]
        landmarks_points = np.array([[int(landmark.x * w), int(landmark.y * h)]
                                   for landmark in face_landmarks.landmark])

        # Create a simple face bounding box from landmarks
        x_coords = landmarks_points[:, 0]
        y_coords = landmarks_points[:, 1]
        face_bbox = {
            'left': int(np.min(x_coords)),
            'top': int(np.min(y_coords)),
            'right': int(np.max(x_coords)),
            'bottom': int(np.max(y_coords))
        }

        return face_bbox, landmarks_points
    
    def analyze_eyes(self, landmarks):
        """Analyze eye state for drowsiness indicators"""
        # Get eye landmarks
        left_eye = landmarks[self.left_eye_indices]
        right_eye = landmarks[self.right_eye_indices]
        
        # Calculate eye aspect ratios
        left_ear = calculate_eye_aspect_ratio(left_eye)
        right_ear = calculate_eye_aspect_ratio(right_eye)
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Check for closed eyes
        if avg_ear < EYE_AR_THRESH:
            self.eye_closed_counter += 1
        else:
            # Eyes are open, check if this was a blink
            if self.eye_closed_counter > 0:
                self.blink_counter += 1
                self.last_blink_time = time.time()
            self.eye_closed_counter = 0
        
        # Update drowsiness factor for closed eyes
        self.drowsiness_factors['closed_eyes'] = self.eye_closed_counter >= EYE_AR_CONSEC_FRAMES

        # Debug output for eye detection
        if self.eye_closed_counter > 0:
            print(f"👁️ Eyes closed counter: {self.eye_closed_counter}/{EYE_AR_CONSEC_FRAMES} (EAR: {avg_ear:.3f})")
        if self.drowsiness_factors['closed_eyes']:
            print(f"🚨 EYES CLOSED DETECTED! Counter: {self.eye_closed_counter}")

        # Store for debugging
        self.current_ear = avg_ear

        return avg_ear, left_eye, right_eye
    
    def analyze_head_pose(self, landmarks):
        """Analyze head pose for forward tilt detection (drowsiness)"""
        # Calculate forward head tilt (head nodding/dropping)
        forward_tilt_angle = calculate_head_forward_tilt(landmarks)

        # Check for excessive forward head tilt (head dropping due to drowsiness)
        if forward_tilt_angle > HEAD_TILT_THRESH:  # Positive value = head tilted forward
            self.head_tilt_counter += 1
        else:
            self.head_tilt_counter = 0

        # Update drowsiness factor for head tilt (use shorter threshold)
        self.drowsiness_factors['head_tilted'] = self.head_tilt_counter >= 15  # 0.5 seconds at 30fps

        # Store for debugging
        self.current_tilt = forward_tilt_angle

        return forward_tilt_angle
    
    def analyze_mouth(self, landmarks):
        """Analyze mouth for yawn detection"""
        mouth = landmarks[self.mouth_indices]
        mar = calculate_mouth_aspect_ratio(mouth)
        
        # Check for yawn
        if mar > YAWN_THRESH:
            current_time = time.time()
            if current_time - self.last_yawn_time > 1.0:  # Avoid counting same yawn multiple times
                self.yawn_counter += 1
                self.last_yawn_time = current_time
        
        return mar
    
    def update_rates(self):
        """Update blink and yawn rates"""
        current_time = time.time()
        
        # Update rates every second
        if current_time - self.minute_start_time >= 1.0:
            self.blinks_per_minute.append(self.blink_counter)
            self.yawns_per_minute.append(self.yawn_counter)
            
            # Reset counters
            self.blink_counter = 0
            self.yawn_counter = 0
            self.minute_start_time = current_time
            
            # Calculate rates
            blink_rate = sum(self.blinks_per_minute)
            yawn_rate = sum(self.yawns_per_minute)
            
            # Update drowsiness factors - Only use head tilt and eye closure
            self.drowsiness_factors['low_blink_rate'] = False  # Disabled
            self.drowsiness_factors['high_yawn_rate'] = False  # Disabled
    
    def determine_alert_state(self):
        """Determine overall alert state based on drowsiness factors - Focus on head tilt + closed eyes"""
        # Only consider the two key factors: closed eyes and head tilt
        closed_eyes = self.drowsiness_factors.get('closed_eyes', False)
        head_tilted = self.drowsiness_factors.get('head_tilted', False)

        # Alert logic focused on the two most reliable indicators
        if closed_eyes and head_tilted:
            # Both key factors present - critical drowsiness
            self.alert_state = ALERT_CRITICAL
        elif closed_eyes:
            # Eyes closed for extended period - warning
            self.alert_state = ALERT_WARNING
        elif head_tilted:
            # Head tilted significantly - mild warning
            self.alert_state = ALERT_WARNING
        else:
            # Neither key factor present - normal
            self.alert_state = ALERT_NORMAL

        return self.alert_state
    
    def process_frame(self, frame):
        """Process a single frame for drowsiness detection"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Detect face and landmarks
        face, landmarks = self.detect_landmarks(frame, rgb_frame)
        
        if landmarks is None:
            self.no_face_counter += 1
            self.drowsiness_factors['no_face'] = self.no_face_counter >= EYE_AR_CONSEC_FRAMES
            return frame, None
        else:
            self.no_face_counter = 0
            self.drowsiness_factors['no_face'] = False
        
        # Analyze different aspects
        ear, left_eye, right_eye = self.analyze_eyes(landmarks)
        tilt_angle = self.analyze_head_pose(landmarks)
        mar = self.analyze_mouth(landmarks)
        
        # Update rates
        self.update_rates()
        
        # Determine alert state
        alert_state = self.determine_alert_state()
        
        # Return processed frame and detection results
        results = {
            'ear': ear,
            'mar': mar,
            'tilt_angle': tilt_angle,
            'alert_state': alert_state,
            'drowsiness_factors': self.drowsiness_factors.copy(),
            'blink_rate': sum(self.blinks_per_minute),
            'yawn_rate': sum(self.yawns_per_minute),
            'landmarks': landmarks,
            'left_eye': left_eye,
            'right_eye': right_eye,
            'face': face
        }
        
        return frame, results
