"""
Main Application for DBAS
Integrates all detection modules and provides real-time monitoring interface
"""
import cv2
import numpy as np
import time
import threading
from datetime import datetime
import os
try:
    from .drowsiness_detector import DrowsinessDetector
    from .object_detector import ObjectDetector
    from .alert_system import AlertSystem
    from .utils import draw_text_with_background, resize_frame
    from .config import *
except ImportError:
    from drowsiness_detector import DrowsinessDetector
    from object_detector import ObjectDetector
    from alert_system import AlertSystem
    from utils import draw_text_with_background, resize_frame
    from config import *

class DBASApp:
    def __init__(self):
        # Initialize detection modules
        self.drowsiness_detector = DrowsinessDetector()
        self.object_detector = ObjectDetector()
        self.alert_system = AlertSystem()
        
        # Camera setup
        self.cap = None
        self.running = False
        
        # Display settings
        self.display_width = 1280
        self.display_height = 720
        
        # Performance tracking
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        
        # Detection results
        self.latest_drowsiness_results = None
        self.latest_object_results = None
        self.latest_alert_summary = None

        # Video recording for alerts
        self.video_writer = None
        self.recording = False
        self.alert_start_time = None
        self.current_alert_state = "NORMAL"
        self.recording_duration = 30  # Record for 30 seconds after alert starts
        self.alert_threshold_time = 10  # Start recording after 10 seconds of alert

        # Create recordings directory
        self.recordings_dir = "recordings"
        if not os.path.exists(self.recordings_dir):
            os.makedirs(self.recordings_dir)
    
    def initialize_camera(self):
        """Initialize camera capture"""
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        if not self.cap.isOpened():
            print("Error: Could not open camera")
            return False
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, FPS)
        
        return True
    
    def draw_detection_info(self, frame, drowsiness_results, object_results, alert_summary):
        """Draw only essential detection information on frame"""
        y_offset = 30
        line_height = 35

        # Draw only the overall alert state - large and prominent
        if alert_summary:
            overall_state = alert_summary['overall_state']
            overall_color = self.alert_system.get_alert_color(overall_state)
            overall_text = f"ALERT: {overall_state}"

            # Make the alert text larger and more prominent
            cv2.putText(frame, overall_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, overall_color, 3)
            y_offset += line_height * 2

        # Only show active drowsiness factors (if any)
        if drowsiness_results:
            factors = drowsiness_results['drowsiness_factors']
            active_factors = [factor for factor, active in factors.items() if active]

            if active_factors:
                # Show which specific drowsiness factors are detected
                for factor in active_factors:
                    if factor == 'closed_eyes':
                        factor_text = "⚠️ EYES CLOSED"
                    elif factor == 'head_tilted':
                        factor_text = "⚠️ HEAD TILTED FORWARD"
                    else:
                        continue  # Skip other factors

                    cv2.putText(frame, factor_text, (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, COLOR_RED, 2)
                    y_offset += line_height

    def start_recording(self, frame):
        """Start video recording for alert incident"""
        if self.recording:
            return

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"alert_incident_{timestamp}.mp4"
        filepath = os.path.join(self.recordings_dir, filename)

        # Initialize video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(
            filepath, fourcc, 20.0, (frame.shape[1], frame.shape[0])
        )

        self.recording = True
        print(f"🎥 Started recording alert incident: {filename}")

    def stop_recording(self):
        """Stop video recording"""
        if not self.recording:
            return

        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None

        self.recording = False
        print("🎥 Stopped recording alert incident")

    def handle_alert_recording(self, alert_state, frame):
        """Handle automatic video recording based on alert state"""
        current_time = time.time()

        # Check if alert state changed
        if alert_state != self.current_alert_state:
            self.current_alert_state = alert_state

            if alert_state in ["WARNING", "CRITICAL"]:
                # Alert started
                self.alert_start_time = current_time
                print(f"⚠️ Alert started: {alert_state}")
            else:
                # Alert ended
                if self.recording:
                    # Continue recording for a bit after alert ends
                    threading.Timer(5.0, self.stop_recording).start()
                self.alert_start_time = None

        # Check if we should start recording
        if (alert_state in ["WARNING", "CRITICAL"] and
            self.alert_start_time and
            not self.recording and
            current_time - self.alert_start_time >= self.alert_threshold_time):

            self.start_recording(frame)

        # Write frame to video if recording
        if self.recording and self.video_writer:
            self.video_writer.write(frame)

            # Add recording indicator to frame
            cv2.circle(frame, (frame.shape[1] - 30, 30), 10, (0, 0, 255), -1)
            cv2.putText(frame, "REC", (frame.shape[1] - 60, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    def draw_detections(self, frame, object_results, original_frame_shape):
        """Draw detection bounding boxes"""
        if not object_results:
            return

        # Calculate scaling factors from processing frame to display frame
        display_height, display_width = frame.shape[:2]
        original_height, original_width = original_frame_shape[:2]

        scale_x = display_width / original_width
        scale_y = display_height / original_height

        # Draw device detections
        for device in object_results['devices']:
            bbox = device['bbox']
            scaled_bbox = [
                int(bbox[0] * scale_x), int(bbox[1] * scale_y),
                int(bbox[2] * scale_x), int(bbox[3] * scale_y)
            ]
            cv2.rectangle(frame, (scaled_bbox[0], scaled_bbox[1]), (scaled_bbox[2], scaled_bbox[3]), COLOR_YELLOW, 2)
            cv2.putText(frame, f"Device {device['confidence']:.2f}",
                       (scaled_bbox[0], scaled_bbox[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_YELLOW, 2)

        # Draw food/drink detections
        for food_drink in object_results['food_drinks']:
            bbox = food_drink['bbox']
            scaled_bbox = [
                int(bbox[0] * scale_x), int(bbox[1] * scale_y),
                int(bbox[2] * scale_x), int(bbox[3] * scale_y)
            ]
            cv2.rectangle(frame, (scaled_bbox[0], scaled_bbox[1]), (scaled_bbox[2], scaled_bbox[3]), COLOR_RED, 2)
            cv2.putText(frame, f"Food/Drink {food_drink['confidence']:.2f}",
                       (scaled_bbox[0], scaled_bbox[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_RED, 2)
    
    def draw_face_landmarks(self, frame, drowsiness_results, original_frame_shape):
        """Draw face landmarks and eye/mouth regions"""
        if not drowsiness_results or drowsiness_results['landmarks'] is None:
            return

        landmarks = drowsiness_results['landmarks']
        left_eye = drowsiness_results['left_eye']
        right_eye = drowsiness_results['right_eye']

        # Calculate scaling factors from processing frame to display frame
        display_height, display_width = frame.shape[:2]
        original_height, original_width = original_frame_shape[:2]

        scale_x = display_width / original_width
        scale_y = display_height / original_height

        # Scale eye contours
        if left_eye is not None:
            scaled_left_eye = np.array([[int(pt[0] * scale_x), int(pt[1] * scale_y)] for pt in left_eye])
            cv2.drawContours(frame, [scaled_left_eye], -1, COLOR_GREEN, 2)

        if right_eye is not None:
            scaled_right_eye = np.array([[int(pt[0] * scale_x), int(pt[1] * scale_y)] for pt in right_eye])
            cv2.drawContours(frame, [scaled_right_eye], -1, COLOR_GREEN, 2)

        # Draw face rectangle
        if drowsiness_results['face']:
            face = drowsiness_results['face']
            scaled_left = int(face['left'] * scale_x)
            scaled_top = int(face['top'] * scale_y)
            scaled_right = int(face['right'] * scale_x)
            scaled_bottom = int(face['bottom'] * scale_y)
            cv2.rectangle(frame, (scaled_left, scaled_top), (scaled_right, scaled_bottom), COLOR_WHITE, 2)
    
    def update_fps(self):
        """Update FPS counter"""
        self.fps_counter += 1
        current_time = time.time()
        
        if current_time - self.fps_start_time >= 1.0:
            self.current_fps = self.fps_counter
            self.fps_counter = 0
            self.fps_start_time = current_time
    
    def process_frame(self, frame):
        """Process a single frame through all detection modules"""
        # Resize frame for processing
        processed_frame = resize_frame(frame, FRAME_WIDTH)
        
        # Run drowsiness detection
        _, drowsiness_results = self.drowsiness_detector.process_frame(processed_frame.copy())
        
        # Run object detection
        _, object_results = self.object_detector.process_frame(processed_frame.copy())
        
        # Process alerts
        self.alert_system.process_all_alerts(drowsiness_results, object_results)
        alert_summary = self.alert_system.get_alert_summary()
        
        # Store latest results
        self.latest_drowsiness_results = drowsiness_results
        self.latest_object_results = object_results
        self.latest_alert_summary = alert_summary
        
        return drowsiness_results, object_results, alert_summary
    
    def run(self):
        """Main application loop"""
        if not self.initialize_camera():
            return
        
        self.running = True
        print("DBAS Application Started. Press 'q' to quit.")
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Process frame
                drowsiness_results, object_results, alert_summary = self.process_frame(frame)

                # Store original frame shape for coordinate scaling
                original_frame_shape = frame.shape

                # Resize frame for display
                display_frame = cv2.resize(frame, (self.display_width, self.display_height))

                # Draw all information
                self.draw_face_landmarks(display_frame, drowsiness_results, original_frame_shape)
                self.draw_detections(display_frame, object_results, original_frame_shape)
                self.draw_detection_info(display_frame, drowsiness_results, object_results, alert_summary)

                # Handle alert recording
                if alert_summary:
                    self.handle_alert_recording(alert_summary['overall_state'], display_frame)

                # Update FPS
                self.update_fps()

                # Display frame
                cv2.imshow('DBAS - Driver Behaviour Analysis System', display_frame)
                
                # Check for quit (multiple ways to exit)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q') or key == 27:  # q, Q, or ESC
                    print("Exit key pressed - stopping application...")
                    break

                # Check if window was closed
                if cv2.getWindowProperty('DBAS - Driver Behaviour Analysis System', cv2.WND_PROP_VISIBLE) < 1:
                    print("Window closed - stopping application...")
                    break
        
        except KeyboardInterrupt:
            print("\nApplication interrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        self.running = False

        # Stop any ongoing recording
        self.stop_recording()

        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.alert_system.cleanup()
        print("DBAS Application stopped.")

def main():
    """Main entry point"""
    app = DBASApp()
    app.run()

if __name__ == "__main__":
    main()
