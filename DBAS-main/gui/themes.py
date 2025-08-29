"""
Theme configuration for DBAS GUI
"""

# Color schemes
COLORS = {
    "normal": "#4CAF50",      # Green
    "warning": "#FF9800",     # Orange  
    "critical": "#F44336",    # Red
    "info": "#2196F3",        # Blue
    "background": "#2B2B2B",  # Dark gray
    "surface": "#3C3C3C",     # Lighter gray
    "text": "#FFFFFF",        # White
    "text_secondary": "#B0B0B0",  # Light gray
    "accent": "#00BCD4",      # Cyan
}

# Light theme colors
LIGHT_COLORS = {
    "normal": "#4CAF50",
    "warning": "#FF9800", 
    "critical": "#F44336",
    "info": "#2196F3",
    "background": "#F5F5F5",
    "surface": "#FFFFFF",
    "text": "#212121",
    "text_secondary": "#757575",
    "accent": "#00BCD4",
}

# Font configurations
FONTS = {
    "header": ("Segoe UI", 18, "bold"),
    "subheader": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 12),
    "small": ("Segoe UI", 10),
    "status": ("Segoe UI", 16, "bold"),
}

# Widget dimensions
DIMENSIONS = {
    "video_width": 640,
    "video_height": 480,
    "panel_width": 300,
    "button_height": 40,
    "padding": 10,
    "border_radius": 8,
}

# Animation settings
ANIMATIONS = {
    "fade_duration": 200,
    "slide_duration": 300,
    "bounce_duration": 150,
}
