"""
Alert Panel Component for displaying alert status and active detections
"""

import customtkinter as ctk
from datetime import datetime

from ..themes import COLORS, FONTS

class AlertPanel:
    def __init__(self, parent):
        self.parent = parent
        self.current_state = "NORMAL"
        self.active_detections = []
        self.create_widgets()
        
    def create_widgets(self):
        """Create alert panel widgets"""
        # Main frame
        self.frame = ctk.CTkFrame(self.parent)
        self.frame.grid_columnconfigure(0, weight=1)
        
        # Header
        self.header_label = ctk.CTkLabel(
            self.frame,
            text="🚨 Alert Status",
            font=FONTS["subheader"]
        )
        self.header_label.grid(row=0, column=0, padx=20, pady=(15, 10))
        
        # Main status display
        self.status_frame = ctk.CTkFrame(self.frame, height=80)
        self.status_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        self.status_frame.grid_columnconfigure(0, weight=1)
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="NORMAL",
            font=FONTS["status"],
            text_color=COLORS["normal"]
        )
        self.status_label.grid(row=0, column=0, pady=15)
        
        self.status_message = ctk.CTkLabel(
            self.status_frame,
            text="System Ready",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        )
        self.status_message.grid(row=1, column=0, pady=(0, 15))
        
        # Active detections section
        self.detections_label = ctk.CTkLabel(
            self.frame,
            text="Active Detections:",
            font=FONTS["body"]
        )
        self.detections_label.grid(row=2, column=0, padx=20, pady=(15, 5), sticky="w")
        
        # Detection indicators frame
        self.detections_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.detections_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=5)
        self.detections_frame.grid_columnconfigure(0, weight=1)
        
        # Create detection indicators
        self.detection_indicators = {}
        detection_types = [
            ("eyes_closed", "👁️ Eyes Closed"),
            ("head_tilted", "🤕 Head Tilted Forward"),
            ("phone_usage", "📱 Phone Usage"),
            ("food_drink", "🍔 Food/Drink"),
            ("smoking", "🚬 Smoking"),
            ("no_seatbelt", "🔒 No Seatbelt")
        ]
        
        for i, (key, label) in enumerate(detection_types):
            indicator = ctk.CTkLabel(
                self.detections_frame,
                text=f"⚪ {label}",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
                anchor="w"
            )
            indicator.grid(row=i, column=0, sticky="w", padx=10, pady=2)
            self.detection_indicators[key] = indicator
            
        # Last alert time
        self.last_alert_frame = ctk.CTkFrame(self.frame, height=40)
        self.last_alert_frame.grid(row=4, column=0, sticky="ew", padx=15, pady=(15, 10))
        
        self.last_alert_label = ctk.CTkLabel(
            self.last_alert_frame,
            text="Last Alert: Never",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        )
        self.last_alert_label.grid(row=0, column=0, padx=15, pady=10)
        
    def update_status(self, state, message="", detections=None):
        """Update alert status display"""
        self.current_state = state
        
        # Update main status
        color_map = {
            "NORMAL": COLORS["normal"],
            "WARNING": COLORS["warning"], 
            "CRITICAL": COLORS["critical"],
            "STOPPED": COLORS["text_secondary"]
        }
        
        self.status_label.configure(
            text=state,
            text_color=color_map.get(state, COLORS["text"])
        )
        
        self.status_message.configure(text=message)
        
        # Update detection indicators
        if detections:
            self.update_detections(detections)
            
        # Update last alert time if not normal
        if state != "NORMAL" and state != "STOPPED":
            current_time = datetime.now().strftime("%H:%M:%S")
            self.last_alert_label.configure(text=f"Last Alert: {current_time}")
            
    def update_detections(self, detections):
        """Update active detection indicators"""
        # Reset all indicators
        for key, indicator in self.detection_indicators.items():
            label_text = indicator.cget("text")
            base_text = label_text[2:]  # Remove the indicator symbol
            indicator.configure(
                text=f"⚪ {base_text}",
                text_color=COLORS["text_secondary"]
            )
            
        # Activate relevant indicators
        active_detections = []
        
        if isinstance(detections, dict):
            # Handle drowsiness factors
            if detections.get('closed_eyes'):
                active_detections.append('eyes_closed')
            if detections.get('head_tilted'):
                active_detections.append('head_tilted')
        elif isinstance(detections, list):
            # Handle list of detection strings
            for detection in detections:
                if 'eyes' in detection.lower():
                    active_detections.append('eyes_closed')
                elif 'head' in detection.lower():
                    active_detections.append('head_tilted')
                elif 'phone' in detection.lower():
                    active_detections.append('phone_usage')
                elif 'food' in detection.lower() or 'drink' in detection.lower():
                    active_detections.append('food_drink')
                elif 'smok' in detection.lower():
                    active_detections.append('smoking')
                elif 'seatbelt' in detection.lower():
                    active_detections.append('no_seatbelt')
                    
        # Update active indicators
        for detection in active_detections:
            if detection in self.detection_indicators:
                indicator = self.detection_indicators[detection]
                label_text = indicator.cget("text")
                base_text = label_text[2:]  # Remove the indicator symbol
                indicator.configure(
                    text=f"🔴 {base_text}",
                    text_color=COLORS["critical"]
                )
                
        self.active_detections = active_detections
        
    def get_current_state(self):
        """Get current alert state"""
        return self.current_state
        
    def get_active_detections(self):
        """Get list of active detections"""
        return self.active_detections
        
    def clear_detections(self):
        """Clear all active detections"""
        for key, indicator in self.detection_indicators.items():
            label_text = indicator.cget("text")
            base_text = label_text[2:]  # Remove the indicator symbol
            indicator.configure(
                text=f"⚪ {base_text}",
                text_color=COLORS["text_secondary"]
            )
        self.active_detections = []
