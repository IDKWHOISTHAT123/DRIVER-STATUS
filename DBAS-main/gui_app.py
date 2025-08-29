#!/usr/bin/env python3
"""
DBAS GUI Application Launcher
Modern GUI interface for Driver Behavior Analysis System
"""

import sys
import os
import threading
import time
from datetime import datetime

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import GUI components
from gui.main_window import DBASMainWindow

# Import original DBAS components
from src.drowsiness_detector import DrowsinessDetector
from src.object_detector import ObjectDetector
from src.alert_system import AlertSystem
import cv2
import os

class DBASGUIApplication:
    """
    Main DBAS GUI Application that integrates the original detection system
    with the modern GUI interface
    """
    
    def __init__(self):
        self.gui = None
        self.detection_thread = None
        self.is_running = False
        
        # Initialize detection components
        self.drowsiness_detector = None
        self.object_detector = None
        self.alert_system = None
        self.cap = None

        # Video recording (integrated like main_app.py)
        self.video_writer = None
        self.recording = False
        self.alert_start_time = None
        self.current_alert_state = "NORMAL"
        self.recordings_dir = "recordings"
        if not os.path.exists(self.recordings_dir):
            os.makedirs(self.recordings_dir)
        
        # Statistics tracking
        self.stats = {
            'session_start': None,
            'total_frames': 0,
            'total_alerts': 0,
            'warning_alerts': 0,
            'critical_alerts': 0,
            'eyes_closed_count': 0,
            'head_tilt_count': 0,
            'phone_usage_count': 0,
            'fps_history': [],
            'last_alert': None
        }
        
    def initialize_detection_system(self):
        """Initialize all detection components"""
        try:
            print("🔧 Initializing DBAS detection system...")

            # Initialize detection components
            print("  - Initializing drowsiness detector...")
            self.drowsiness_detector = DrowsinessDetector()

            print("  - Initializing object detector...")
            self.object_detector = ObjectDetector()

            print("  - Initializing alert system...")
            self.alert_system = AlertSystem()

            # Initialize camera
            print("  - Initializing camera...")
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                # Try different camera indices
                for i in range(1, 4):
                    print(f"  - Trying camera index {i}...")
                    self.cap = cv2.VideoCapture(i)
                    if self.cap.isOpened():
                        print(f"  - Camera found at index {i}")
                        break
                else:
                    raise Exception("Could not open any camera (tried indices 0-3)")

            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)

            # Test camera by reading a frame
            ret, test_frame = self.cap.read()
            if not ret:
                raise Exception("Camera opened but cannot read frames")

            print("✅ DBAS detection system initialized successfully")
            print(f"  - Camera resolution: {test_frame.shape[1]}x{test_frame.shape[0]}")
            return True

        except Exception as e:
            print(f"❌ Error initializing detection system: {e}")
            if self.cap:
                self.cap.release()
                self.cap = None
            return False
            
    def start_detection(self):
        """Start the detection system"""
        print("🎬 start_detection() called")

        if self.is_running:
            print("⚠️ Detection already running")
            return True

        print("🔧 Initializing detection system...")
        if not self.initialize_detection_system():
            print("❌ Failed to initialize detection system")
            return False

        print("✅ Detection system initialized, starting detection loop...")
        self.is_running = True
        self.stats['session_start'] = datetime.now()

        # Start detection in separate thread
        self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
        self.detection_thread.start()

        print("🎬 Detection started successfully")
        return True
        
    def stop_detection(self):
        """Stop the detection system"""
        self.is_running = False
        
        # Clean up resources
        if self.cap:
            self.cap.release()
            self.cap = None
            
        print("⏹️ Detection stopped")
        
    def detection_loop(self):
        """Main detection loop"""
        frame_count = 0
        fps_start_time = time.time()
        consecutive_failures = 0
        max_failures = 10

        print("🎥 Starting detection loop...")

        while self.is_running:
            try:
                # Read frame from camera
                ret, frame = self.cap.read()
                if not ret:
                    consecutive_failures += 1
                    print(f"⚠️ Failed to read frame from camera (attempt {consecutive_failures}/{max_failures})")

                    if consecutive_failures >= max_failures:
                        print("❌ Too many consecutive camera failures, stopping detection")
                        break

                    time.sleep(0.1)
                    continue

                # Reset failure counter on successful frame read
                consecutive_failures = 0
                    
                frame_count += 1
                self.stats['total_frames'] = frame_count
                
                # Calculate FPS
                current_time = time.time()
                if current_time - fps_start_time >= 1.0:
                    fps = frame_count / (current_time - fps_start_time)
                    self.stats['fps_history'].append(fps)
                    if len(self.stats['fps_history']) > 10:
                        self.stats['fps_history'].pop(0)
                    frame_count = 0
                    fps_start_time = current_time
                
                # Run drowsiness detection
                processed_frame, drowsiness_results = self.drowsiness_detector.process_frame(frame)

                # Run object detection
                processed_frame, object_results = self.object_detector.process_frame(processed_frame)
                
                # Process alerts
                alert_summary = self.process_alerts(drowsiness_results, object_results)
                
                # Update GUI if callback is available
                if hasattr(self.gui, 'update_from_dbas'):
                    self.gui.update_from_dbas(processed_frame, drowsiness_results, object_results, alert_summary)

                # Handle video recording
                if alert_summary:
                    self.handle_alert_recording(alert_summary['overall_state'], processed_frame)
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.01)
                
            except Exception as e:
                print(f"Error in detection loop: {e}")
                break
                
        # Clean up
        if self.recording:
            self.stop_recording()
            
    def process_alerts(self, drowsiness_results, object_results):
        """Process detection results and generate alerts"""
        alert_factors = []
        overall_state = "NORMAL"

        # Process drowsiness results
        if drowsiness_results:
            factors = drowsiness_results.get('drowsiness_factors', {})

            if factors.get('closed_eyes'):
                alert_factors.append('eyes_closed')
                self.stats['eyes_closed_count'] += 1
                # Trigger WARNING immediately for eyes closed
                if overall_state == "NORMAL":
                    overall_state = "WARNING"

            if factors.get('head_tilted'):
                alert_factors.append('head_tilted')
                self.stats['head_tilt_count'] += 1
                # Trigger WARNING immediately for head tilt
                if overall_state == "NORMAL":
                    overall_state = "WARNING"

            # Check if drowsiness detector has its own state (keep for CRITICAL alerts)
            drowsiness_state = drowsiness_results.get('overall_state', 'NORMAL')
            if drowsiness_state == 'CRITICAL':
                overall_state = "CRITICAL"

        # Process object detection results
        if object_results:
            devices = object_results.get('devices', [])
            food_drinks = object_results.get('food_drinks', [])

            if devices:
                alert_factors.append('phone_usage')
                self.stats['phone_usage_count'] += 1
                # Trigger WARNING immediately for device detection
                if overall_state == "NORMAL":
                    overall_state = "WARNING"

            if food_drinks:
                alert_factors.append('food_drink')
                # Trigger WARNING immediately for food/drink detection
                if overall_state == "NORMAL":
                    overall_state = "WARNING"
        
        # Update statistics and trigger alerts
        if overall_state != "NORMAL":
            self.stats['total_alerts'] += 1
            self.stats['last_alert'] = datetime.now()

            if overall_state == "WARNING":
                self.stats['warning_alerts'] += 1
            elif overall_state == "CRITICAL":
                self.stats['critical_alerts'] += 1

            # Play alert sound for ANY alert factor
            if self.alert_system:
                alert_type = "drowsiness_warning" if 'eyes_closed' in alert_factors or 'head_tilted' in alert_factors else "object_warning"
                print(f"🔊 Playing alert sound: {alert_type} for factors: {alert_factors}")
                self.alert_system.play_alert_sound(alert_type)
            else:
                print("❌ No alert system available!")

            # Debug output
            print(f"🚨 ALERT TRIGGERED: {overall_state}")
            print(f"   Alert factors: {alert_factors}")

        # Also check if we have any alert factors but state is still NORMAL (shouldn't happen now)
        elif alert_factors:
            print(f"⚠️ Alert factors detected but state is NORMAL: {alert_factors}")
            # Force trigger alert anyway
            overall_state = "WARNING"
            self.stats['total_alerts'] += 1
            self.stats['warning_alerts'] += 1
            self.stats['last_alert'] = datetime.now()

            if self.alert_system:
                alert_type = "drowsiness_warning" if 'eyes_closed' in alert_factors or 'head_tilted' in alert_factors else "object_warning"
                print(f"🔊 Playing forced alert sound: {alert_type} for factors: {alert_factors}")
                self.alert_system.play_alert_sound(alert_type)
            else:
                print("❌ No alert system available for forced alert!")

            print(f"🚨 FORCED ALERT: WARNING for factors {alert_factors}")
        
        # Calculate average FPS
        if self.stats['fps_history']:
            self.stats['avg_fps'] = sum(self.stats['fps_history']) / len(self.stats['fps_history'])
        
        return {
            'overall_state': overall_state,
            'alert_factors': alert_factors,
            'drowsiness_results': drowsiness_results,
            'object_results': object_results
        }
        
    def run_gui(self):
        """Run the GUI application"""
        try:
            print("🚀 Starting DBAS GUI Application...")
            
            # Create and configure GUI
            self.gui = DBASMainWindow()
            
            # Set up GUI callbacks and override methods
            self.gui.dbas_app = self

            # Override the GUI's detection methods with our implementations
            self.gui.start_detection = self.gui_start_detection
            self.gui.stop_detection = self.gui_stop_detection
            
            # Override the GUI's update method to use our stats
            original_update = self.gui.update_from_dbas
            def enhanced_update(frame, drowsiness_results, object_results, alert_summary):
                # Update video panel
                if hasattr(self.gui, 'video_panel'):
                    fps = self.stats.get('avg_fps', 0)
                    recording = self.recording
                    self.gui.video_panel.update_frame(frame, fps, recording)
                
                # Update alert panel
                if hasattr(self.gui, 'alert_panel') and alert_summary:
                    detections = alert_summary.get('alert_factors', [])
                    message = self.get_alert_message(drowsiness_results, object_results)
                    self.gui.alert_panel.update_status(alert_summary['overall_state'], message, detections)
                
                # Update stats panel
                if hasattr(self.gui, 'stats_panel'):
                    # Calculate session duration
                    if self.stats['session_start']:
                        duration = (datetime.now() - self.stats['session_start']).total_seconds()
                        self.stats['session_duration'] = duration
                    
                    self.gui.stats_panel.update_stats(self.stats)
            
            self.gui.update_from_dbas = enhanced_update
            
            # Run the GUI
            print("✅ GUI initialized successfully")

            # Auto-start detection for testing (remove this in production)
            print("🚀 Auto-starting detection for testing...")
            import threading
            def auto_start():
                time.sleep(2)  # Wait 2 seconds for GUI to fully load
                print("🎬 Auto-starting detection...")
                self.gui_start_detection()

            auto_start_thread = threading.Thread(target=auto_start, daemon=True)
            auto_start_thread.start()

            self.gui.run()
            
        except Exception as e:
            print(f"❌ Error running GUI: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Clean up
            if self.is_running:
                self.stop_detection()
                
    def get_alert_message(self, drowsiness_results, object_results):
        """Generate alert message from detection results"""
        messages = []
        
        if drowsiness_results:
            factors = drowsiness_results.get('drowsiness_factors', {})
            if factors.get('closed_eyes'):
                messages.append("Eyes Closed")
            if factors.get('head_tilted'):
                messages.append("Head Tilted Forward")
                
        if object_results:
            if len(object_results.get('devices', [])) > 0:
                messages.append("Phone Detected")
            if len(object_results.get('food_drinks', [])) > 0:
                messages.append("Food/Drink Detected")
                
        return " | ".join(messages) if messages else "Alert Detected"

    def gui_start_detection(self):
        """GUI-specific start detection method"""
        print("🎬 GUI: Start Detection button clicked!")
        try:
            print("🔧 GUI: Calling start_detection()...")
            success = self.start_detection()
            print(f"🔧 GUI: start_detection() returned: {success}")

            if success:
                self.gui.controls_panel.update_buttons(running=True)
                self.gui.alert_panel.update_status("NORMAL", "System Started")
                print("✅ GUI: Detection started successfully")
                return True
            else:
                self.gui.controls_panel.update_buttons(running=False)
                self.gui.alert_panel.update_status("ERROR", "Failed to start camera")
                print("❌ GUI: Failed to start detection")
                return False
        except Exception as e:
            print(f"❌ GUI: Error starting detection: {e}")
            import traceback
            traceback.print_exc()
            self.gui.controls_panel.update_buttons(running=False)
            self.gui.alert_panel.update_status("ERROR", f"Error: {e}")
            return False

    def gui_stop_detection(self):
        """GUI-specific stop detection method"""
        try:
            self.stop_detection()
            self.gui.controls_panel.update_buttons(running=False)
            self.gui.alert_panel.update_status("STOPPED", "System Stopped")
            self.gui.video_panel.show_offline()
            print("✅ GUI: Detection stopped successfully")
        except Exception as e:
            print(f"❌ GUI: Error stopping detection: {e}")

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
                    import threading
                    threading.Timer(5.0, self.stop_recording).start()
                self.alert_start_time = None

        # Check if we should start recording (after 10 seconds of alert)
        if (alert_state in ["WARNING", "CRITICAL"] and
            self.alert_start_time and
            not self.recording and
            current_time - self.alert_start_time >= 10):

            self.start_recording(frame)

        # Write frame to video if recording
        if self.recording and self.video_writer:
            self.video_writer.write(frame)

def main():
    """Main entry point"""
    print("=" * 60)
    print("🚗 DBAS - Driver Behavior Analysis System v2.0")
    print("🎨 Modern GUI Edition")
    print("=" * 60)
    
    try:
        # Create and run the application
        app = DBASGUIApplication()
        app.run_gui()
        
    except KeyboardInterrupt:
        print("\n👋 Application interrupted by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("🔚 Application terminated")

if __name__ == "__main__":
    main()
