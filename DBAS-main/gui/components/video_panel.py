"""
Video Panel Component for live video feed display
"""

import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageTk
import cv2
import numpy as np

from ..themes import COLORS, FONTS, DIMENSIONS

class VideoPanel:
    def __init__(self, parent):
        self.parent = parent
        self.current_frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create video panel widgets"""
        # Main frame
        self.frame = ctk.CTkFrame(self.parent)
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header_frame = ctk.CTkFrame(self.frame, height=40, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        self.header_frame.grid_columnconfigure(1, weight=1)
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="🎥 Live Video Feed",
            font=FONTS["subheader"]
        )
        self.title_label.grid(row=0, column=0, sticky="w")
        
        # Status indicator
        self.status_label = ctk.CTkLabel(
            self.header_frame,
            text="● OFFLINE",
            font=FONTS["small"],
            text_color=COLORS["critical"]
        )
        self.status_label.grid(row=0, column=2, sticky="e")
        
        # Video display area
        self.video_frame = ctk.CTkFrame(self.frame)
        self.video_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.video_frame.grid_columnconfigure(0, weight=1)
        self.video_frame.grid_rowconfigure(0, weight=1)
        
        # Video canvas
        self.canvas = tk.Canvas(
            self.video_frame,
            bg="#2B2B2B",
            highlightthickness=0,
            width=DIMENSIONS["video_width"],
            height=DIMENSIONS["video_height"]
        )
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        
        # Placeholder text
        self.placeholder_text = self.canvas.create_text(
            DIMENSIONS["video_width"] // 2,
            DIMENSIONS["video_height"] // 2,
            text="No Video Feed\nClick 'Start Detection' to begin",
            fill=COLORS["text_secondary"],
            font=FONTS["body"],
            justify="center"
        )
        
        # Info panel
        self.info_frame = ctk.CTkFrame(self.frame, height=60)
        self.info_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.info_frame.grid_columnconfigure(0, weight=1)
        self.info_frame.grid_columnconfigure(1, weight=1)
        self.info_frame.grid_columnconfigure(2, weight=1)
        
        # FPS display
        self.fps_label = ctk.CTkLabel(
            self.info_frame,
            text="FPS: --",
            font=FONTS["small"]
        )
        self.fps_label.grid(row=0, column=0, padx=10, pady=10)
        
        # Resolution display
        self.resolution_label = ctk.CTkLabel(
            self.info_frame,
            text="Resolution: --",
            font=FONTS["small"]
        )
        self.resolution_label.grid(row=0, column=1, padx=10, pady=10)
        
        # Recording indicator
        self.recording_label = ctk.CTkLabel(
            self.info_frame,
            text="",
            font=FONTS["small"],
            text_color=COLORS["critical"]
        )
        self.recording_label.grid(row=0, column=2, padx=10, pady=10)
        
    def update_frame(self, frame, fps=None, recording=False):
        """Update the video display with new frame"""
        if frame is None:
            return
            
        try:
            # Convert frame to RGB
            if len(frame.shape) == 3:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            else:
                frame_rgb = frame
                
            # Resize frame to fit canvas
            height, width = frame_rgb.shape[:2]
            canvas_width = DIMENSIONS["video_width"]
            canvas_height = DIMENSIONS["video_height"]
            
            # Calculate scaling to maintain aspect ratio
            scale = min(canvas_width / width, canvas_height / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            # Resize frame
            frame_resized = cv2.resize(frame_rgb, (new_width, new_height))
            
            # Convert to PIL Image and then to PhotoImage
            pil_image = Image.fromarray(frame_resized)
            self.photo = ImageTk.PhotoImage(pil_image)
            
            # Clear canvas and display new frame
            self.canvas.delete("all")
            
            # Center the image on canvas
            x_offset = (canvas_width - new_width) // 2
            y_offset = (canvas_height - new_height) // 2
            
            self.canvas.create_image(
                x_offset, y_offset,
                anchor="nw",
                image=self.photo
            )
            
            # Update status
            self.status_label.configure(
                text="● ONLINE",
                text_color=COLORS["normal"]
            )
            
            # Update info
            if fps:
                self.fps_label.configure(text=f"FPS: {fps:.1f}")
            
            self.resolution_label.configure(text=f"Resolution: {width}x{height}")
            
            if recording:
                self.recording_label.configure(text="🔴 REC")
            else:
                self.recording_label.configure(text="")
                
        except Exception as e:
            print(f"Error updating video frame: {e}")
            
    def show_offline(self):
        """Show offline status"""
        self.canvas.delete("all")
        self.canvas.create_text(
            DIMENSIONS["video_width"] // 2,
            DIMENSIONS["video_height"] // 2,
            text="No Video Feed\nClick 'Start Detection' to begin",
            fill=COLORS["text_secondary"],
            font=FONTS["body"],
            justify="center"
        )
        
        self.status_label.configure(
            text="● OFFLINE",
            text_color=COLORS["critical"]
        )
        
        self.fps_label.configure(text="FPS: --")
        self.resolution_label.configure(text="Resolution: --")
        self.recording_label.configure(text="")
        
    def show_error(self, message):
        """Show error message"""
        self.canvas.delete("all")
        self.canvas.create_text(
            DIMENSIONS["video_width"] // 2,
            DIMENSIONS["video_height"] // 2,
            text=f"Error: {message}",
            fill=COLORS["critical"],
            font=FONTS["body"],
            justify="center"
        )
        
        self.status_label.configure(
            text="● ERROR",
            text_color=COLORS["critical"]
        )

    def set_camera_info(self, camera_id, camera_name="Default Camera"):
        """Set camera information display"""
        # Could add camera info display in the future
        pass
