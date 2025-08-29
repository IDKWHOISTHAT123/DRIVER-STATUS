"""
Utility functions for DBAS
"""
import cv2
import numpy as np
import math
from scipy.spatial import distance as dist

def calculate_eye_aspect_ratio(eye_landmarks):
    """
    Calculate the eye aspect ratio (EAR) for drowsiness detection
    """
    # Compute the euclidean distances between the two sets of
    # vertical eye landmarks (x, y)-coordinates
    A = dist.euclidean(eye_landmarks[1], eye_landmarks[5])
    B = dist.euclidean(eye_landmarks[2], eye_landmarks[4])
    
    # Compute the euclidean distance between the horizontal
    # eye landmark (x, y)-coordinates
    C = dist.euclidean(eye_landmarks[0], eye_landmarks[3])
    
    # Compute the eye aspect ratio
    ear = (A + B) / (2.0 * C)
    return ear

def calculate_mouth_aspect_ratio(mouth_landmarks):
    """
    Calculate the mouth aspect ratio (MAR) for yawn detection
    """
    # Compute the euclidean distances between the vertical mouth landmarks
    A = dist.euclidean(mouth_landmarks[2], mouth_landmarks[10])  # 51, 59
    B = dist.euclidean(mouth_landmarks[4], mouth_landmarks[8])   # 53, 57
    
    # Compute the euclidean distance between the horizontal mouth landmarks
    C = dist.euclidean(mouth_landmarks[0], mouth_landmarks[6])   # 49, 55
    
    # Compute the mouth aspect ratio
    mar = (A + B) / (2.0 * C)
    return mar

def calculate_head_tilt(left_eye_center, right_eye_center):
    """
    Calculate head tilt angle based on eye centers (left/right tilt)
    """
    # Calculate the angle between the eye centers
    dY = right_eye_center[1] - left_eye_center[1]
    dX = right_eye_center[0] - left_eye_center[0]
    angle = np.degrees(np.arctan2(dY, dX))
    return angle

def calculate_head_forward_tilt(landmarks):
    """
    Calculate forward head tilt (pitch) for drowsiness detection
    Uses nose tip and eye centers to detect head nodding
    """
    # Get key facial landmarks
    nose_tip = landmarks[1]  # Nose tip landmark
    left_eye_center = get_eye_center(landmarks[33:42])  # Left eye landmarks
    right_eye_center = get_eye_center(landmarks[362:374])  # Right eye landmarks

    # Calculate the center point between eyes
    eye_center_y = (left_eye_center[1] + right_eye_center[1]) / 2

    # Calculate vertical distance from nose tip to eye center line
    # When head tilts forward, nose moves down relative to eyes
    nose_to_eye_distance = nose_tip[1] - eye_center_y

    # Normalize by face width for consistency across different distances
    face_width = abs(right_eye_center[0] - left_eye_center[0])
    if face_width > 0:
        normalized_distance = nose_to_eye_distance / face_width
    else:
        normalized_distance = 0

    # Convert to angle-like measure (positive = head tilted forward)
    forward_tilt_angle = normalized_distance * 100  # Scale for easier interpretation

    return forward_tilt_angle

def get_eye_center(eye_landmarks):
    """
    Get the center point of an eye from landmarks
    """
    x = int(np.mean([point[0] for point in eye_landmarks]))
    y = int(np.mean([point[1] for point in eye_landmarks]))
    return (x, y)

def draw_text_with_background(img, text, position, font_scale=0.7, color=(255, 255, 255), bg_color=(0, 0, 0)):
    """
    Draw text with background for better visibility
    """
    font = cv2.FONT_HERSHEY_SIMPLEX
    thickness = 2
    
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    # Draw background rectangle
    cv2.rectangle(img, 
                  (position[0], position[1] - text_height - baseline),
                  (position[0] + text_width, position[1] + baseline),
                  bg_color, -1)
    
    # Draw text
    cv2.putText(img, text, position, font, font_scale, color, thickness)

def resize_frame(frame, width=640):
    """
    Resize frame while maintaining aspect ratio
    """
    height = int(frame.shape[0] * (width / frame.shape[1]))
    return cv2.resize(frame, (width, height))

def calculate_distance_from_camera(face_width_pixels, known_face_width_cm=15, focal_length=600):
    """
    Estimate distance from camera based on face width
    """
    return (known_face_width_cm * focal_length) / face_width_pixels
