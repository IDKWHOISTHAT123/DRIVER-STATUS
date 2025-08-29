"""
Statistics Panel Component for displaying session statistics and metrics
"""

import customtkinter as ctk
from datetime import datetime, timedelta

from ..themes import COLORS, FONTS

class StatsPanel:
    def __init__(self, parent):
        self.parent = parent
        self.stats = {}
        self.create_widgets()
        
    def create_widgets(self):
        """Create statistics panel widgets"""
        # Main frame
        self.frame = ctk.CTkScrollableFrame(self.parent)
        self.frame.grid_columnconfigure(0, weight=1)
        
        # Header
        self.header_label = ctk.CTkLabel(
            self.frame,
            text="📊 Session Statistics",
            font=FONTS["subheader"]
        )
        self.header_label.grid(row=0, column=0, padx=20, pady=(15, 10))
        
        # Session info section
        self.session_frame = ctk.CTkFrame(self.frame)
        self.session_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        self.session_frame.grid_columnconfigure(1, weight=1)
        
        # Session duration
        ctk.CTkLabel(
            self.session_frame,
            text="⏱️ Session Duration:",
            font=FONTS["small"]
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        self.duration_label = ctk.CTkLabel(
            self.session_frame,
            text="00:00:00",
            font=FONTS["small"],
            text_color=COLORS["accent"]
        )
        self.duration_label.grid(row=0, column=1, sticky="e", padx=10, pady=5)
        
        # Total alerts
        ctk.CTkLabel(
            self.session_frame,
            text="🚨 Total Alerts:",
            font=FONTS["small"]
        ).grid(row=1, column=0, sticky="w", padx=10, pady=5)
        
        self.total_alerts_label = ctk.CTkLabel(
            self.session_frame,
            text="0",
            font=FONTS["small"],
            text_color=COLORS["accent"]
        )
        self.total_alerts_label.grid(row=1, column=1, sticky="e", padx=10, pady=5)
        
        # Alert breakdown section
        self.alerts_frame = ctk.CTkFrame(self.frame)
        self.alerts_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=(10, 5))
        self.alerts_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            self.alerts_frame,
            text="Alert Breakdown:",
            font=FONTS["body"]
        ).grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 5))
        
        # Warning alerts
        ctk.CTkLabel(
            self.alerts_frame,
            text="⚠️ Warnings:",
            font=FONTS["small"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=2)
        
        self.warning_alerts_label = ctk.CTkLabel(
            self.alerts_frame,
            text="0",
            font=FONTS["small"],
            text_color=COLORS["warning"]
        )
        self.warning_alerts_label.grid(row=1, column=1, sticky="e", padx=15, pady=2)
        
        # Critical alerts
        ctk.CTkLabel(
            self.alerts_frame,
            text="🔴 Critical:",
            font=FONTS["small"]
        ).grid(row=2, column=0, sticky="w", padx=15, pady=2)
        
        self.critical_alerts_label = ctk.CTkLabel(
            self.alerts_frame,
            text="0",
            font=FONTS["small"],
            text_color=COLORS["critical"]
        )
        self.critical_alerts_label.grid(row=2, column=1, sticky="e", padx=15, pady=(2, 10))
        
        # Detection breakdown section
        self.detections_frame = ctk.CTkFrame(self.frame)
        self.detections_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=5)
        self.detections_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            self.detections_frame,
            text="Detection Breakdown:",
            font=FONTS["body"]
        ).grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 5))
        
        # Eyes closed count
        ctk.CTkLabel(
            self.detections_frame,
            text="👁️ Eyes Closed:",
            font=FONTS["small"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=2)
        
        self.eyes_closed_label = ctk.CTkLabel(
            self.detections_frame,
            text="0",
            font=FONTS["small"],
            text_color=COLORS["info"]
        )
        self.eyes_closed_label.grid(row=1, column=1, sticky="e", padx=15, pady=2)
        
        # Head tilt count
        ctk.CTkLabel(
            self.detections_frame,
            text="🤕 Head Tilts:",
            font=FONTS["small"]
        ).grid(row=2, column=0, sticky="w", padx=15, pady=2)
        
        self.head_tilt_label = ctk.CTkLabel(
            self.detections_frame,
            text="0",
            font=FONTS["small"],
            text_color=COLORS["info"]
        )
        self.head_tilt_label.grid(row=2, column=1, sticky="e", padx=15, pady=2)
        
        # Phone usage count
        ctk.CTkLabel(
            self.detections_frame,
            text="📱 Phone Usage:",
            font=FONTS["small"]
        ).grid(row=3, column=0, sticky="w", padx=15, pady=2)
        
        self.phone_usage_label = ctk.CTkLabel(
            self.detections_frame,
            text="0",
            font=FONTS["small"],
            text_color=COLORS["info"]
        )
        self.phone_usage_label.grid(row=3, column=1, sticky="e", padx=15, pady=(2, 10))
        
        # Performance section
        self.performance_frame = ctk.CTkFrame(self.frame)
        self.performance_frame.grid(row=4, column=0, sticky="ew", padx=15, pady=5)
        self.performance_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            self.performance_frame,
            text="Performance:",
            font=FONTS["body"]
        ).grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 5))
        
        # Average FPS
        ctk.CTkLabel(
            self.performance_frame,
            text="📈 Avg FPS:",
            font=FONTS["small"]
        ).grid(row=1, column=0, sticky="w", padx=15, pady=2)
        
        self.avg_fps_label = ctk.CTkLabel(
            self.performance_frame,
            text="--",
            font=FONTS["small"],
            text_color=COLORS["accent"]
        )
        self.avg_fps_label.grid(row=1, column=1, sticky="e", padx=15, pady=2)
        
        # Last alert time
        ctk.CTkLabel(
            self.performance_frame,
            text="🕐 Last Alert:",
            font=FONTS["small"]
        ).grid(row=2, column=0, sticky="w", padx=15, pady=2)
        
        self.last_alert_time_label = ctk.CTkLabel(
            self.performance_frame,
            text="Never",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        )
        self.last_alert_time_label.grid(row=2, column=1, sticky="e", padx=15, pady=(2, 10))
        
    def update_stats(self, stats):
        """Update statistics display"""
        self.stats = stats
        
        # Update session duration
        duration = stats.get('session_duration', 0)
        duration_str = str(timedelta(seconds=int(duration)))
        if '.' in duration_str:
            duration_str = duration_str.split('.')[0]
        self.duration_label.configure(text=duration_str)
        
        # Update alert counts
        total_alerts = stats.get('total_alerts', 0)
        warning_alerts = stats.get('warning_alerts', 0)
        critical_alerts = stats.get('critical_alerts', 0)
        
        self.total_alerts_label.configure(text=str(total_alerts))
        self.warning_alerts_label.configure(text=str(warning_alerts))
        self.critical_alerts_label.configure(text=str(critical_alerts))
        
        # Update detection counts
        eyes_closed = stats.get('eyes_closed_count', 0)
        head_tilt = stats.get('head_tilt_count', 0)
        phone_usage = stats.get('phone_usage_count', 0)
        
        self.eyes_closed_label.configure(text=str(eyes_closed))
        self.head_tilt_label.configure(text=str(head_tilt))
        self.phone_usage_label.configure(text=str(phone_usage))
        
        # Update performance metrics
        avg_fps = stats.get('avg_fps', 0)
        if avg_fps > 0:
            self.avg_fps_label.configure(text=f"{avg_fps:.1f}")
        else:
            self.avg_fps_label.configure(text="--")
            
        # Update last alert time
        last_alert = stats.get('last_alert')
        if last_alert:
            if isinstance(last_alert, datetime):
                time_str = last_alert.strftime("%H:%M:%S")
            else:
                time_str = str(last_alert)
            self.last_alert_time_label.configure(text=time_str)
        else:
            self.last_alert_time_label.configure(text="Never")
            
    def reset_stats(self):
        """Reset all statistics to zero"""
        self.stats = {}
        self.duration_label.configure(text="00:00:00")
        self.total_alerts_label.configure(text="0")
        self.warning_alerts_label.configure(text="0")
        self.critical_alerts_label.configure(text="0")
        self.eyes_closed_label.configure(text="0")
        self.head_tilt_label.configure(text="0")
        self.phone_usage_label.configure(text="0")
        self.avg_fps_label.configure(text="--")
        self.last_alert_time_label.configure(text="Never")
        
    def get_stats(self):
        """Get current statistics"""
        return self.stats.copy()
