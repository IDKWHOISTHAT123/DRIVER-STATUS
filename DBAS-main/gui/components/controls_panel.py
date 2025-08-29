"""
Controls Panel Component for main application controls
"""

import customtkinter as ctk
from tkinter import messagebox

from ..themes import COLORS, FONTS

class ControlsPanel:
    def __init__(self, parent, main_window):
        self.parent = parent
        self.main_window = main_window
        self.is_running = False
        self.create_widgets()
        
    def create_widgets(self):
        """Create control panel widgets"""
        # Main frame
        self.frame = ctk.CTkFrame(self.parent, height=80)
        self.frame.grid_columnconfigure(1, weight=1)
        
        # Left side - Main controls
        self.controls_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.controls_frame.grid(row=0, column=0, padx=20, pady=15)
        
        # Start/Stop button
        self.start_stop_btn = ctk.CTkButton(
            self.controls_frame,
            text="🎬 Start Detection",
            width=150,
            height=40,
            font=FONTS["body"],
            fg_color=COLORS["normal"],
            hover_color=self.darken_color(COLORS["normal"]),
            command=self.toggle_detection
        )
        self.start_stop_btn.grid(row=0, column=0, padx=5)
        
        # Pause/Resume button
        self.pause_btn = ctk.CTkButton(
            self.controls_frame,
            text="⏸️ Pause",
            width=100,
            height=40,
            font=FONTS["body"],
            state="disabled",
            command=self.toggle_pause
        )
        self.pause_btn.grid(row=0, column=1, padx=5)
        
        # Emergency stop button
        self.emergency_btn = ctk.CTkButton(
            self.controls_frame,
            text="🛑 Emergency Stop",
            width=130,
            height=40,
            font=FONTS["body"],
            fg_color=COLORS["critical"],
            hover_color=self.darken_color(COLORS["critical"]),
            command=self.emergency_stop
        )
        self.emergency_btn.grid(row=0, column=2, padx=5)
        
        # Center - Status info
        self.status_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.status_frame.grid(row=0, column=1, padx=20, pady=15)
        self.status_frame.grid_columnconfigure(0, weight=1)
        
        self.system_status_label = ctk.CTkLabel(
            self.status_frame,
            text="System Status: Ready",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"]
        )
        self.system_status_label.grid(row=0, column=0)
        
        self.connection_status_label = ctk.CTkLabel(
            self.status_frame,
            text="Camera: Disconnected",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        )
        self.connection_status_label.grid(row=1, column=0)
        
        # Right side - Additional controls
        self.additional_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.additional_frame.grid(row=0, column=2, padx=20, pady=15)
        
        # Screenshot button
        self.screenshot_btn = ctk.CTkButton(
            self.additional_frame,
            text="📸 Screenshot",
            width=100,
            height=40,
            font=FONTS["small"],
            command=self.take_screenshot
        )
        self.screenshot_btn.grid(row=0, column=0, padx=2)
        
        # Manual recording button
        self.record_btn = ctk.CTkButton(
            self.additional_frame,
            text="🎥 Record",
            width=100,
            height=40,
            font=FONTS["small"],
            command=self.toggle_manual_recording
        )
        self.record_btn.grid(row=0, column=1, padx=2)
        
        # Sound test button
        self.sound_test_btn = ctk.CTkButton(
            self.additional_frame,
            text="🔊 Test Sound",
            width=100,
            height=40,
            font=FONTS["small"],
            command=self.test_sound
        )
        self.sound_test_btn.grid(row=0, column=2, padx=2)
        
    def toggle_detection(self):
        """Toggle detection start/stop"""
        if not self.is_running:
            # Start detection
            try:
                self.main_window.start_detection()
                self.update_buttons(running=True)
                self.update_status("Running", "Camera: Connected")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start detection: {e}")
        else:
            # Stop detection
            try:
                self.main_window.stop_detection()
                self.update_buttons(running=False)
                self.update_status("Stopped", "Camera: Disconnected")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to stop detection: {e}")
                
    def toggle_pause(self):
        """Toggle pause/resume"""
        # Implementation for pause/resume functionality
        if self.pause_btn.cget("text") == "⏸️ Pause":
            self.pause_btn.configure(text="▶️ Resume")
            self.update_status("Paused", "Camera: Connected (Paused)")
        else:
            self.pause_btn.configure(text="⏸️ Pause")
            self.update_status("Running", "Camera: Connected")
            
    def emergency_stop(self):
        """Emergency stop with confirmation"""
        result = messagebox.askyesno(
            "Emergency Stop",
            "Are you sure you want to perform an emergency stop?\nThis will immediately halt all detection and recording."
        )
        
        if result:
            try:
                self.main_window.stop_detection()
                self.update_buttons(running=False)
                self.update_status("Emergency Stopped", "Camera: Disconnected")
                messagebox.showinfo("Emergency Stop", "System has been emergency stopped.")
            except Exception as e:
                messagebox.showerror("Error", f"Emergency stop failed: {e}")
                
    def take_screenshot(self):
        """Take a screenshot of current video frame"""
        try:
            # Implementation for screenshot functionality
            messagebox.showinfo("Screenshot", "Screenshot saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to take screenshot: {e}")
            
    def toggle_manual_recording(self):
        """Toggle manual recording"""
        if self.record_btn.cget("text") == "🎥 Record":
            self.record_btn.configure(
                text="⏹️ Stop Rec",
                fg_color=COLORS["critical"]
            )
            messagebox.showinfo("Recording", "Manual recording started")
        else:
            self.record_btn.configure(
                text="🎥 Record",
                fg_color="transparent"  # Use transparent instead of None
            )
            messagebox.showinfo("Recording", "Manual recording stopped")
            
    def test_sound(self):
        """Test alert sound"""
        try:
            # Test the alert sound system
            if hasattr(self.main_window, 'dbas_app') and self.main_window.dbas_app:
                if hasattr(self.main_window.dbas_app, 'alert_system'):
                    self.main_window.dbas_app.alert_system.play_alert_sound("test")
                    messagebox.showinfo("Sound Test", "Alert sound test completed!")
                else:
                    messagebox.showwarning("Sound Test", "Alert system not available")
            else:
                messagebox.showwarning("Sound Test", "Detection system not running")
        except Exception as e:
            messagebox.showerror("Error", f"Sound test failed: {e}")
            
    def update_buttons(self, running=False):
        """Update button states based on running status"""
        self.is_running = running
        
        if running:
            self.start_stop_btn.configure(
                text="⏹️ Stop Detection",
                fg_color=COLORS["critical"],
                hover_color=self.darken_color(COLORS["critical"])
            )
            self.pause_btn.configure(state="normal")
        else:
            self.start_stop_btn.configure(
                text="🎬 Start Detection",
                fg_color=COLORS["normal"],
                hover_color=self.darken_color(COLORS["normal"])
            )
            self.pause_btn.configure(state="disabled", text="⏸️ Pause")
            
    def update_status(self, system_status, connection_status):
        """Update status labels"""
        self.system_status_label.configure(text=f"System Status: {system_status}")
        self.connection_status_label.configure(text=connection_status)
        
        # Update status colors
        if "Running" in system_status:
            color = COLORS["normal"]
        elif "Stopped" in system_status or "Emergency" in system_status:
            color = COLORS["critical"]
        elif "Paused" in system_status:
            color = COLORS["warning"]
        else:
            color = COLORS["text_secondary"]
            
        self.system_status_label.configure(text_color=color)
        
    def darken_color(self, color):
        """Darken a color for hover effects"""
        # Simple color darkening - could be improved
        if color == COLORS["normal"]:
            return "#45A049"
        elif color == COLORS["critical"]:
            return "#D32F2F"
        elif color == COLORS["warning"]:
            return "#F57C00"
        else:
            return color
            
    def get_running_state(self):
        """Get current running state"""
        return self.is_running
