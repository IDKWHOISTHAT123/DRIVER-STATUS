"""
Main GUI Window for DBAS Application
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime, timedelta

from .themes import COLORS, FONTS, DIMENSIONS
from .components.video_panel import VideoPanel
from .components.alert_panel import AlertPanel
from .components.stats_panel import StatsPanel
from .components.controls_panel import ControlsPanel
from .windows.settings_window import SettingsWindow
from .windows.recordings_window import RecordingsWindow
from .windows.reports_window import ReportsWindow

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class DBASMainWindow:
    def __init__(self):
        self.root = ctk.CTk()
        self.setup_window()
        self.setup_variables()
        self.create_widgets()
        self.setup_layout()
        
        # DBAS core components (will be integrated)
        self.dbas_app = None
        self.is_running = False
        
    def setup_window(self):
        """Configure main window properties"""
        self.root.title("DBAS - Driver Behavior Analysis System v2.0")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Set window icon (if available)
        try:
            self.root.iconbitmap("assets/icon.ico")
        except:
            pass
            
        # Configure grid weights for responsive design
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
        
    def setup_variables(self):
        """Initialize application variables"""
        self.session_start_time = None
        self.total_alerts = 0
        self.last_alert_time = None
        self.current_alert_state = "NORMAL"
        
        # Statistics tracking
        self.stats = {
            "session_duration": 0,
            "total_alerts": 0,
            "warning_alerts": 0,
            "critical_alerts": 0,
            "eyes_closed_count": 0,
            "head_tilt_count": 0,
            "phone_usage_count": 0,
            "last_alert": None
        }
        
    def create_widgets(self):
        """Create all GUI components"""
        # Header frame with title and controls
        self.header_frame = ctk.CTkFrame(self.root, height=60)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        self.header_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        self.title_label = ctk.CTkLabel(
            self.header_frame, 
            text="DBAS - Driver Behavior Analysis System",
            font=FONTS["header"]
        )
        self.title_label.grid(row=0, column=0, padx=20, pady=15)
        
        # Header buttons
        self.header_buttons_frame = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.header_buttons_frame.grid(row=0, column=2, padx=20, pady=10)
        
        self.settings_btn = ctk.CTkButton(
            self.header_buttons_frame,
            text="⚙️ Settings",
            width=100,
            command=self.open_settings
        )
        self.settings_btn.grid(row=0, column=0, padx=5)
        
        self.recordings_btn = ctk.CTkButton(
            self.header_buttons_frame,
            text="📹 Recordings", 
            width=100,
            command=self.open_recordings
        )
        self.recordings_btn.grid(row=0, column=1, padx=5)
        
        self.reports_btn = ctk.CTkButton(
            self.header_buttons_frame,
            text="📊 Reports",
            width=100, 
            command=self.open_reports
        )
        self.reports_btn.grid(row=0, column=2, padx=5)
        
        # Main content frame
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.main_frame.grid_columnconfigure(0, weight=2)
        self.main_frame.grid_columnconfigure(1, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Create component panels
        self.video_panel = VideoPanel(self.main_frame)
        self.video_panel.frame.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        # Right panel for alerts and stats
        self.right_panel = ctk.CTkFrame(self.main_frame)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.right_panel.grid_rowconfigure(1, weight=1)
        
        self.alert_panel = AlertPanel(self.right_panel)
        self.alert_panel.frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        
        self.stats_panel = StatsPanel(self.right_panel)
        self.stats_panel.frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        # Bottom control panel
        self.controls_panel = ControlsPanel(self.main_frame, self)
        self.controls_panel.frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(5, 10))
        
    def setup_layout(self):
        """Configure layout and responsive behavior"""
        # Start the GUI update loop
        self.update_gui()
        
    def start_detection(self):
        """Start the DBAS detection system"""
        if not self.is_running:
            self.is_running = True
            self.session_start_time = datetime.now()
            
            # Start DBAS in separate thread
            self.detection_thread = threading.Thread(target=self.run_dbas_detection, daemon=True)
            self.detection_thread.start()
            
            # Update UI
            self.controls_panel.update_buttons(running=True)
            self.alert_panel.update_status("NORMAL", "System Started")
            
            print("DBAS Detection Started")
            
    def stop_detection(self):
        """Stop the DBAS detection system"""
        if self.is_running:
            self.is_running = False
            
            # Update UI
            self.controls_panel.update_buttons(running=False)
            self.alert_panel.update_status("STOPPED", "System Stopped")
            
            print("DBAS Detection Stopped")
            
    def run_dbas_detection(self):
        """Run the original DBAS detection in a separate thread"""
        # This method will be overridden by the GUI application
        # The actual detection logic is handled in gui_app.py
        print("Detection thread started - waiting for GUI app integration...")

        # Keep the thread alive while detection is running
        while self.is_running:
            time.sleep(0.1)

        print("Detection thread stopped")
            
    def update_from_dbas(self, frame, drowsiness_results, object_results, alert_summary):
        """Callback to update GUI from DBAS detection results"""
        # Update video panel
        self.video_panel.update_frame(frame)
        
        # Update alert panel
        if alert_summary:
            self.alert_panel.update_status(
                alert_summary['overall_state'],
                self.get_alert_message(drowsiness_results, object_results)
            )
            
            # Update statistics
            if alert_summary['overall_state'] != "NORMAL":
                self.stats["total_alerts"] += 1
                if alert_summary['overall_state'] == "WARNING":
                    self.stats["warning_alerts"] += 1
                elif alert_summary['overall_state'] == "CRITICAL":
                    self.stats["critical_alerts"] += 1
                    
                self.stats["last_alert"] = datetime.now()
        
        # Update stats panel
        if self.session_start_time:
            self.stats["session_duration"] = (datetime.now() - self.session_start_time).total_seconds()
            
        self.stats_panel.update_stats(self.stats)
        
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
        
    def update_gui(self):
        """Main GUI update loop"""
        # Update components that need regular updates
        if hasattr(self, 'stats_panel'):
            if self.session_start_time and self.is_running:
                self.stats["session_duration"] = (datetime.now() - self.session_start_time).total_seconds()
                self.stats_panel.update_stats(self.stats)
        
        # Schedule next update
        self.root.after(1000, self.update_gui)  # Update every second
        
    def open_settings(self):
        """Open settings window"""
        SettingsWindow(self.root)
        
    def open_recordings(self):
        """Open recordings window"""
        RecordingsWindow(self.root)
        
    def open_reports(self):
        """Open reports window"""
        ReportsWindow(self.root)
        
    def on_closing(self):
        """Handle window closing"""
        if self.is_running:
            self.stop_detection()
        self.root.destroy()
        
    def run(self):
        """Start the GUI application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    app = DBASMainWindow()
    app.run()
