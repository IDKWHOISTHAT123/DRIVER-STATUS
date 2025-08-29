"""
Settings Window for DBAS Application Configuration
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import json
import os

from ..themes import COLORS, FONTS

class SettingsWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = None
        self.settings = self.load_settings()
        self.create_window()
        
    def create_window(self):
        """Create settings window"""
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title("DBAS Settings")
        self.window.geometry("800x600")
        self.window.resizable(True, True)
        
        # Make window modal
        self.window.transient(self.parent)
        self.window.grab_set()
        
        # Configure grid
        self.window.grid_columnconfigure(0, weight=1)
        self.window.grid_rowconfigure(0, weight=1)
        
        # Create main frame with tabs
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            self.main_frame,
            text="⚙️ DBAS Settings",
            font=FONTS["header"]
        )
        header_label.grid(row=0, column=0, pady=(20, 10))
        
        # Create tabview
        self.tabview = ctk.CTkTabview(self.main_frame)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        # Create tabs
        self.create_detection_tab()
        self.create_audio_tab()
        self.create_video_tab()
        self.create_alerts_tab()
        self.create_advanced_tab()
        
        # Buttons frame
        buttons_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        buttons_frame.grid(row=2, column=0, pady=20)
        
        # Save button
        save_btn = ctk.CTkButton(
            buttons_frame,
            text="💾 Save Settings",
            width=120,
            command=self.save_settings
        )
        save_btn.grid(row=0, column=0, padx=10)
        
        # Reset button
        reset_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Reset to Defaults",
            width=140,
            command=self.reset_settings
        )
        reset_btn.grid(row=0, column=1, padx=10)
        
        # Cancel button
        cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Cancel",
            width=100,
            command=self.close_window
        )
        cancel_btn.grid(row=0, column=2, padx=10)
        
    def create_detection_tab(self):
        """Create detection settings tab"""
        tab = self.tabview.add("Detection")
        tab.grid_columnconfigure(0, weight=1)
        
        # Drowsiness detection settings
        drowsiness_frame = ctk.CTkFrame(tab)
        drowsiness_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        drowsiness_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            drowsiness_frame,
            text="👁️ Drowsiness Detection",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, columnspan=2, pady=(15, 10))
        
        # Eye closure threshold
        ctk.CTkLabel(
            drowsiness_frame,
            text="Eye Closure Threshold (seconds):",
            font=FONTS["body"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        self.eye_threshold_var = tk.DoubleVar(value=self.settings.get('eye_closure_threshold', 2.0))
        eye_threshold_slider = ctk.CTkSlider(
            drowsiness_frame,
            from_=0.5,
            to=5.0,
            variable=self.eye_threshold_var,
            number_of_steps=18
        )
        eye_threshold_slider.grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        
        self.eye_threshold_label = ctk.CTkLabel(
            drowsiness_frame,
            text=f"{self.eye_threshold_var.get():.1f}s",
            font=FONTS["small"]
        )
        self.eye_threshold_label.grid(row=1, column=2, padx=10, pady=5)
        
        # Head tilt sensitivity
        ctk.CTkLabel(
            drowsiness_frame,
            text="Head Tilt Sensitivity:",
            font=FONTS["body"]
        ).grid(row=2, column=0, sticky="w", padx=15, pady=5)
        
        self.head_sensitivity_var = tk.DoubleVar(value=self.settings.get('head_tilt_sensitivity', 0.7))
        head_sensitivity_slider = ctk.CTkSlider(
            drowsiness_frame,
            from_=0.1,
            to=1.0,
            variable=self.head_sensitivity_var,
            number_of_steps=9
        )
        head_sensitivity_slider.grid(row=2, column=1, sticky="ew", padx=15, pady=5)
        
        self.head_sensitivity_label = ctk.CTkLabel(
            drowsiness_frame,
            text=f"{self.head_sensitivity_var.get():.1f}",
            font=FONTS["small"]
        )
        self.head_sensitivity_label.grid(row=2, column=2, padx=10, pady=(5, 15))
        
        # Object detection settings
        object_frame = ctk.CTkFrame(tab)
        object_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        object_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            object_frame,
            text="📱 Object Detection",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, pady=(15, 10))
        
        # Detection toggles
        self.phone_detection_var = tk.BooleanVar(value=self.settings.get('phone_detection', True))
        phone_check = ctk.CTkCheckBox(
            object_frame,
            text="📱 Phone Detection",
            variable=self.phone_detection_var
        )
        phone_check.grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        self.food_detection_var = tk.BooleanVar(value=self.settings.get('food_detection', True))
        food_check = ctk.CTkCheckBox(
            object_frame,
            text="🍔 Food/Drink Detection",
            variable=self.food_detection_var
        )
        food_check.grid(row=2, column=0, sticky="w", padx=15, pady=(5, 15))
        
        # Update labels when sliders change
        self.eye_threshold_var.trace('w', lambda *args: self.eye_threshold_label.configure(text=f"{self.eye_threshold_var.get():.1f}s"))
        self.head_sensitivity_var.trace('w', lambda *args: self.head_sensitivity_label.configure(text=f"{self.head_sensitivity_var.get():.1f}"))
        
    def create_audio_tab(self):
        """Create audio settings tab"""
        tab = self.tabview.add("Audio")
        tab.grid_columnconfigure(0, weight=1)
        
        # Audio settings frame
        audio_frame = ctk.CTkFrame(tab)
        audio_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        audio_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            audio_frame,
            text="🔊 Audio Settings",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, columnspan=3, pady=(15, 10))
        
        # Volume control
        ctk.CTkLabel(
            audio_frame,
            text="Alert Volume:",
            font=FONTS["body"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        self.volume_var = tk.DoubleVar(value=self.settings.get('alert_volume', 0.8))
        volume_slider = ctk.CTkSlider(
            audio_frame,
            from_=0.0,
            to=1.0,
            variable=self.volume_var,
            number_of_steps=10
        )
        volume_slider.grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        
        self.volume_label = ctk.CTkLabel(
            audio_frame,
            text=f"{int(self.volume_var.get() * 100)}%",
            font=FONTS["small"]
        )
        self.volume_label.grid(row=1, column=2, padx=10, pady=5)
        
        # Alert sound selection
        ctk.CTkLabel(
            audio_frame,
            text="Alert Sound File:",
            font=FONTS["body"]
        ).grid(row=2, column=0, sticky="w", padx=15, pady=5)
        
        self.sound_file_var = tk.StringVar(value=self.settings.get('alert_sound_file', ''))
        sound_entry = ctk.CTkEntry(
            audio_frame,
            textvariable=self.sound_file_var,
            placeholder_text="Select alert sound file..."
        )
        sound_entry.grid(row=2, column=1, sticky="ew", padx=15, pady=5)
        
        browse_btn = ctk.CTkButton(
            audio_frame,
            text="📁 Browse",
            width=80,
            command=self.browse_sound_file
        )
        browse_btn.grid(row=2, column=2, padx=10, pady=5)
        
        # Test sound button
        test_sound_btn = ctk.CTkButton(
            audio_frame,
            text="🔊 Test Sound",
            width=120,
            command=self.test_alert_sound
        )
        test_sound_btn.grid(row=3, column=1, pady=(10, 15))
        
        # Update volume label
        self.volume_var.trace('w', lambda *args: self.volume_label.configure(text=f"{int(self.volume_var.get() * 100)}%"))
        
    def create_video_tab(self):
        """Create video settings tab"""
        tab = self.tabview.add("Video")
        tab.grid_columnconfigure(0, weight=1)
        
        # Video settings frame
        video_frame = ctk.CTkFrame(tab)
        video_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        video_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            video_frame,
            text="🎥 Video Settings",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, columnspan=2, pady=(15, 10))
        
        # Camera selection
        ctk.CTkLabel(
            video_frame,
            text="Camera:",
            font=FONTS["body"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        self.camera_var = tk.StringVar(value=self.settings.get('camera_id', '0'))
        camera_combo = ctk.CTkComboBox(
            video_frame,
            values=["0", "1", "2"],
            variable=self.camera_var
        )
        camera_combo.grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        
        # Resolution
        ctk.CTkLabel(
            video_frame,
            text="Resolution:",
            font=FONTS["body"]
        ).grid(row=2, column=0, sticky="w", padx=15, pady=5)
        
        self.resolution_var = tk.StringVar(value=self.settings.get('resolution', '640x480'))
        resolution_combo = ctk.CTkComboBox(
            video_frame,
            values=["640x480", "1280x720", "1920x1080"],
            variable=self.resolution_var
        )
        resolution_combo.grid(row=2, column=1, sticky="ew", padx=15, pady=5)
        
        # FPS
        ctk.CTkLabel(
            video_frame,
            text="Target FPS:",
            font=FONTS["body"]
        ).grid(row=3, column=0, sticky="w", padx=15, pady=5)
        
        self.fps_var = tk.IntVar(value=self.settings.get('target_fps', 30))
        fps_combo = ctk.CTkComboBox(
            video_frame,
            values=["15", "30", "60"],
            variable=self.fps_var
        )
        fps_combo.grid(row=3, column=1, sticky="ew", padx=15, pady=(5, 15))
        
    def create_alerts_tab(self):
        """Create alerts settings tab"""
        tab = self.tabview.add("Alerts")
        tab.grid_columnconfigure(0, weight=1)
        
        # Alert settings frame
        alert_frame = ctk.CTkFrame(tab)
        alert_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            alert_frame,
            text="🚨 Alert Settings",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, columnspan=2, pady=(15, 10))
        
        # Alert cooldown
        ctk.CTkLabel(
            alert_frame,
            text="Alert Cooldown (seconds):",
            font=FONTS["body"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        self.cooldown_var = tk.DoubleVar(value=self.settings.get('alert_cooldown', 3.0))
        cooldown_slider = ctk.CTkSlider(
            alert_frame,
            from_=1.0,
            to=10.0,
            variable=self.cooldown_var,
            number_of_steps=18
        )
        cooldown_slider.grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        
        # Recording settings
        self.auto_record_var = tk.BooleanVar(value=self.settings.get('auto_record', True))
        record_check = ctk.CTkCheckBox(
            alert_frame,
            text="📹 Auto-record incidents",
            variable=self.auto_record_var
        )
        record_check.grid(row=2, column=0, columnspan=2, sticky="w", padx=15, pady=(10, 15))
        
    def create_advanced_tab(self):
        """Create advanced settings tab"""
        tab = self.tabview.add("Advanced")
        tab.grid_columnconfigure(0, weight=1)
        
        # Advanced settings frame
        advanced_frame = ctk.CTkFrame(tab)
        advanced_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            advanced_frame,
            text="⚡ Advanced Settings",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, columnspan=2, pady=(15, 10))
        
        # Debug mode
        self.debug_var = tk.BooleanVar(value=self.settings.get('debug_mode', False))
        debug_check = ctk.CTkCheckBox(
            advanced_frame,
            text="🐛 Debug Mode",
            variable=self.debug_var
        )
        debug_check.grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        # Performance mode
        self.performance_var = tk.BooleanVar(value=self.settings.get('performance_mode', False))
        performance_check = ctk.CTkCheckBox(
            advanced_frame,
            text="⚡ Performance Mode",
            variable=self.performance_var
        )
        performance_check.grid(row=2, column=0, sticky="w", padx=15, pady=(5, 15))
        
    def browse_sound_file(self):
        """Browse for alert sound file"""
        filename = filedialog.askopenfilename(
            title="Select Alert Sound File",
            filetypes=[("Audio files", "*.mp3 *.wav *.ogg"), ("All files", "*.*")]
        )
        if filename:
            self.sound_file_var.set(filename)
            
    def test_alert_sound(self):
        """Test the selected alert sound"""
        messagebox.showinfo("Sound Test", "Testing alert sound...")
        
    def load_settings(self):
        """Load settings from file"""
        try:
            if os.path.exists("settings.json"):
                with open("settings.json", "r") as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading settings: {e}")
        
        # Return default settings
        return {
            'eye_closure_threshold': 2.0,
            'head_tilt_sensitivity': 0.7,
            'phone_detection': True,
            'food_detection': True,
            'alert_volume': 0.8,
            'alert_sound_file': '',
            'camera_id': '0',
            'resolution': '640x480',
            'target_fps': 30,
            'alert_cooldown': 3.0,
            'auto_record': True,
            'debug_mode': False,
            'performance_mode': False
        }
        
    def save_settings(self):
        """Save current settings"""
        try:
            settings = {
                'eye_closure_threshold': self.eye_threshold_var.get(),
                'head_tilt_sensitivity': self.head_sensitivity_var.get(),
                'phone_detection': self.phone_detection_var.get(),
                'food_detection': self.food_detection_var.get(),
                'alert_volume': self.volume_var.get(),
                'alert_sound_file': self.sound_file_var.get(),
                'camera_id': self.camera_var.get(),
                'resolution': self.resolution_var.get(),
                'target_fps': int(self.fps_var.get()),
                'alert_cooldown': self.cooldown_var.get(),
                'auto_record': self.auto_record_var.get(),
                'debug_mode': self.debug_var.get(),
                'performance_mode': self.performance_var.get()
            }
            
            with open("settings.json", "w") as f:
                json.dump(settings, f, indent=4)
                
            messagebox.showinfo("Settings", "Settings saved successfully!")
            self.close_window()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")
            
    def reset_settings(self):
        """Reset settings to defaults"""
        result = messagebox.askyesno(
            "Reset Settings",
            "Are you sure you want to reset all settings to defaults?"
        )
        
        if result:
            # Reset all variables to defaults
            defaults = self.load_settings()  # This returns defaults if file doesn't exist
            
            self.eye_threshold_var.set(defaults['eye_closure_threshold'])
            self.head_sensitivity_var.set(defaults['head_tilt_sensitivity'])
            self.phone_detection_var.set(defaults['phone_detection'])
            self.food_detection_var.set(defaults['food_detection'])
            self.volume_var.set(defaults['alert_volume'])
            self.sound_file_var.set(defaults['alert_sound_file'])
            self.camera_var.set(defaults['camera_id'])
            self.resolution_var.set(defaults['resolution'])
            self.fps_var.set(defaults['target_fps'])
            self.cooldown_var.set(defaults['alert_cooldown'])
            self.auto_record_var.set(defaults['auto_record'])
            self.debug_var.set(defaults['debug_mode'])
            self.performance_var.set(defaults['performance_mode'])
            
    def close_window(self):
        """Close settings window"""
        self.window.destroy()
