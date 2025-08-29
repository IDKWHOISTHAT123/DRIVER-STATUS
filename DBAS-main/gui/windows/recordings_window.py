"""
Recordings Window for managing recorded incident videos
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import os
from datetime import datetime
from PIL import Image, ImageTk
import cv2

from ..themes import COLORS, FONTS

class RecordingsWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = None
        self.recordings_path = "recordings"
        self.selected_recording = None
        self.create_window()
        self.load_recordings()
        
    def create_window(self):
        """Create recordings window"""
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title("DBAS Recordings Manager")
        self.window.geometry("1000x700")
        self.window.resizable(True, True)
        
        # Make window modal
        self.window.transient(self.parent)
        self.window.grab_set()
        
        # Configure grid
        self.window.grid_columnconfigure(0, weight=1)
        self.window.grid_rowconfigure(0, weight=1)
        
        # Main frame
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=2)
        self.main_frame.grid_columnconfigure(1, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            self.main_frame,
            text="📹 Recordings Manager",
            font=FONTS["header"]
        )
        header_label.grid(row=0, column=0, columnspan=2, pady=(20, 10))
        
        # Left panel - Recordings list
        self.create_recordings_list()
        
        # Right panel - Recording details and controls
        self.create_details_panel()
        
        # Bottom buttons
        self.create_bottom_buttons()
        
    def create_recordings_list(self):
        """Create recordings list panel"""
        # List frame
        list_frame = ctk.CTkFrame(self.main_frame)
        list_frame.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=10)
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)
        
        # List header
        list_header = ctk.CTkFrame(list_frame, height=40)
        list_header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        list_header.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            list_header,
            text="📁 Recorded Incidents",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, padx=15, pady=10)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            list_header,
            text="🔄 Refresh",
            width=80,
            command=self.load_recordings
        )
        refresh_btn.grid(row=0, column=2, padx=15, pady=5)
        
        # Scrollable frame for recordings
        self.recordings_frame = ctk.CTkScrollableFrame(list_frame)
        self.recordings_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.recordings_frame.grid_columnconfigure(0, weight=1)
        
        # Search frame
        search_frame = ctk.CTkFrame(list_frame, height=50)
        search_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        search_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            search_frame,
            text="🔍 Search:",
            font=FONTS["body"]
        ).grid(row=0, column=0, padx=15, pady=10)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_recordings)
        search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Search recordings..."
        )
        search_entry.grid(row=0, column=1, sticky="ew", padx=15, pady=10)
        
    def create_details_panel(self):
        """Create recording details panel"""
        # Details frame
        details_frame = ctk.CTkFrame(self.main_frame)
        details_frame.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=10)
        details_frame.grid_columnconfigure(0, weight=1)
        details_frame.grid_rowconfigure(2, weight=1)
        
        # Details header
        ctk.CTkLabel(
            details_frame,
            text="📋 Recording Details",
            font=FONTS["subheader"]
        ).grid(row=0, column=0, pady=(15, 10))
        
        # Thumbnail frame
        self.thumbnail_frame = ctk.CTkFrame(details_frame, height=200)
        self.thumbnail_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        
        self.thumbnail_label = ctk.CTkLabel(
            self.thumbnail_frame,
            text="No recording selected",
            font=FONTS["body"]
        )
        self.thumbnail_label.grid(row=0, column=0, padx=20, pady=20)
        
        # Info frame
        self.info_frame = ctk.CTkScrollableFrame(details_frame)
        self.info_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=5)
        self.info_frame.grid_columnconfigure(1, weight=1)
        
        # Initially empty - will be populated when recording is selected
        self.info_labels = {}
        
        # Controls frame
        controls_frame = ctk.CTkFrame(details_frame, height=80)
        controls_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=(5, 15))
        
        # Play button
        self.play_btn = ctk.CTkButton(
            controls_frame,
            text="▶️ Play",
            width=80,
            state="disabled",
            command=self.play_recording
        )
        self.play_btn.grid(row=0, column=0, padx=10, pady=15)
        
        # Export button
        self.export_btn = ctk.CTkButton(
            controls_frame,
            text="📤 Export",
            width=80,
            state="disabled",
            command=self.export_recording
        )
        self.export_btn.grid(row=0, column=1, padx=10, pady=15)
        
        # Delete button
        self.delete_btn = ctk.CTkButton(
            controls_frame,
            text="🗑️ Delete",
            width=80,
            fg_color=COLORS["critical"],
            state="disabled",
            command=self.delete_recording
        )
        self.delete_btn.grid(row=0, column=2, padx=10, pady=15)
        
    def create_bottom_buttons(self):
        """Create bottom control buttons"""
        buttons_frame = ctk.CTkFrame(self.main_frame, height=60, fg_color="transparent")
        buttons_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Open recordings folder
        open_folder_btn = ctk.CTkButton(
            buttons_frame,
            text="📁 Open Recordings Folder",
            width=180,
            command=self.open_recordings_folder
        )
        open_folder_btn.grid(row=0, column=0, padx=10)
        
        # Clear all recordings
        clear_all_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Clear All Recordings",
            width=160,
            fg_color=COLORS["critical"],
            command=self.clear_all_recordings
        )
        clear_all_btn.grid(row=0, column=1, padx=10)
        
        # Close button
        close_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Close",
            width=100,
            command=self.close_window
        )
        close_btn.grid(row=0, column=2, padx=10)
        
    def load_recordings(self):
        """Load recordings from directory"""
        # Clear existing recordings
        for widget in self.recordings_frame.winfo_children():
            widget.destroy()
            
        self.recordings = []
        
        if not os.path.exists(self.recordings_path):
            # No recordings directory
            no_recordings_label = ctk.CTkLabel(
                self.recordings_frame,
                text="No recordings found\nRecordings will appear here after incidents are detected",
                font=FONTS["body"],
                text_color=COLORS["text_secondary"]
            )
            no_recordings_label.grid(row=0, column=0, pady=50)
            return
            
        # Get all video files
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv']
        files = []
        
        for filename in os.listdir(self.recordings_path):
            if any(filename.lower().endswith(ext) for ext in video_extensions):
                filepath = os.path.join(self.recordings_path, filename)
                stat = os.stat(filepath)
                files.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime)
                })
                
        # Sort by modification time (newest first)
        files.sort(key=lambda x: x['modified'], reverse=True)
        self.recordings = files
        
        # Create recording items
        for i, recording in enumerate(self.recordings):
            self.create_recording_item(i, recording)
            
        if not files:
            no_recordings_label = ctk.CTkLabel(
                self.recordings_frame,
                text="No video recordings found",
                font=FONTS["body"],
                text_color=COLORS["text_secondary"]
            )
            no_recordings_label.grid(row=0, column=0, pady=50)
            
    def create_recording_item(self, index, recording):
        """Create a recording item in the list"""
        # Item frame
        item_frame = ctk.CTkFrame(self.recordings_frame)
        item_frame.grid(row=index, column=0, sticky="ew", padx=5, pady=2)
        item_frame.grid_columnconfigure(1, weight=1)
        
        # Make clickable
        item_frame.bind("<Button-1>", lambda e: self.select_recording(index))
        
        # Icon
        icon_label = ctk.CTkLabel(
            item_frame,
            text="🎥",
            font=FONTS["body"]
        )
        icon_label.grid(row=0, column=0, padx=10, pady=10)
        icon_label.bind("<Button-1>", lambda e: self.select_recording(index))
        
        # Info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.bind("<Button-1>", lambda e: self.select_recording(index))
        
        # Filename
        filename_label = ctk.CTkLabel(
            info_frame,
            text=recording['filename'],
            font=FONTS["body"],
            anchor="w"
        )
        filename_label.grid(row=0, column=0, sticky="ew")
        filename_label.bind("<Button-1>", lambda e: self.select_recording(index))
        
        # Details
        size_mb = recording['size'] / (1024 * 1024)
        details_text = f"{recording['modified'].strftime('%Y-%m-%d %H:%M:%S')} • {size_mb:.1f} MB"
        details_label = ctk.CTkLabel(
            info_frame,
            text=details_text,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        details_label.grid(row=1, column=0, sticky="ew")
        details_label.bind("<Button-1>", lambda e: self.select_recording(index))
        
    def select_recording(self, index):
        """Select a recording and show details"""
        if index >= len(self.recordings):
            return
            
        self.selected_recording = self.recordings[index]
        
        # Update details panel
        self.update_details_panel()
        
        # Enable buttons
        self.play_btn.configure(state="normal")
        self.export_btn.configure(state="normal")
        self.delete_btn.configure(state="normal")
        
    def update_details_panel(self):
        """Update the details panel with selected recording info"""
        if not self.selected_recording:
            return
            
        recording = self.selected_recording
        
        # Update thumbnail (extract first frame)
        try:
            cap = cv2.VideoCapture(recording['filepath'])
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                # Resize frame for thumbnail
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = cv2.resize(frame, (200, 150))
                
                # Convert to PhotoImage
                pil_image = Image.fromarray(frame)
                photo = ImageTk.PhotoImage(pil_image)
                
                self.thumbnail_label.configure(image=photo, text="")
                self.thumbnail_label.image = photo  # Keep reference
            else:
                self.thumbnail_label.configure(image="", text="No preview available")
                
        except Exception as e:
            self.thumbnail_label.configure(image="", text="Preview error")
            
        # Clear existing info
        for widget in self.info_frame.winfo_children():
            widget.destroy()
            
        # Add recording information
        info_data = [
            ("📁 Filename:", recording['filename']),
            ("📅 Date:", recording['modified'].strftime('%Y-%m-%d')),
            ("🕐 Time:", recording['modified'].strftime('%H:%M:%S')),
            ("💾 Size:", f"{recording['size'] / (1024 * 1024):.1f} MB"),
            ("📍 Path:", recording['filepath'])
        ]
        
        for i, (label, value) in enumerate(info_data):
            # Label
            ctk.CTkLabel(
                self.info_frame,
                text=label,
                font=FONTS["small"],
                anchor="w"
            ).grid(row=i, column=0, sticky="w", padx=10, pady=2)
            
            # Value
            ctk.CTkLabel(
                self.info_frame,
                text=value,
                font=FONTS["small"],
                text_color=COLORS["accent"],
                anchor="w"
            ).grid(row=i, column=1, sticky="ew", padx=10, pady=2)
            
    def filter_recordings(self, *args):
        """Filter recordings based on search term"""
        search_term = self.search_var.get().lower()
        
        # Clear existing items
        for widget in self.recordings_frame.winfo_children():
            widget.destroy()
            
        # Show filtered recordings
        filtered_recordings = []
        for i, recording in enumerate(self.recordings):
            if search_term in recording['filename'].lower():
                filtered_recordings.append((i, recording))
                
        for display_index, (original_index, recording) in enumerate(filtered_recordings):
            self.create_recording_item(display_index, recording)
            
    def play_recording(self):
        """Play selected recording"""
        if not self.selected_recording:
            return
            
        try:
            # Open with default video player
            os.startfile(self.selected_recording['filepath'])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to play recording: {e}")
            
    def export_recording(self):
        """Export selected recording"""
        if not self.selected_recording:
            return
            
        # Ask for export location
        filename = filedialog.asksaveasfilename(
            title="Export Recording",
            defaultextension=".mp4",
            filetypes=[("Video files", "*.mp4"), ("All files", "*.*")],
            initialname=self.selected_recording['filename']
        )
        
        if filename:
            try:
                # Copy file to new location
                import shutil
                shutil.copy2(self.selected_recording['filepath'], filename)
                messagebox.showinfo("Export", f"Recording exported successfully to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export recording: {e}")
                
    def delete_recording(self):
        """Delete selected recording"""
        if not self.selected_recording:
            return
            
        result = messagebox.askyesno(
            "Delete Recording",
            f"Are you sure you want to delete this recording?\n\n{self.selected_recording['filename']}\n\nThis action cannot be undone."
        )
        
        if result:
            try:
                os.remove(self.selected_recording['filepath'])
                messagebox.showinfo("Delete", "Recording deleted successfully.")
                
                # Refresh list
                self.load_recordings()
                
                # Clear selection
                self.selected_recording = None
                self.thumbnail_label.configure(image="", text="No recording selected")
                
                # Clear info panel
                for widget in self.info_frame.winfo_children():
                    widget.destroy()
                    
                # Disable buttons
                self.play_btn.configure(state="disabled")
                self.export_btn.configure(state="disabled")
                self.delete_btn.configure(state="disabled")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete recording: {e}")
                
    def open_recordings_folder(self):
        """Open recordings folder in file explorer"""
        try:
            if not os.path.exists(self.recordings_path):
                os.makedirs(self.recordings_path)
            os.startfile(self.recordings_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open recordings folder: {e}")
            
    def clear_all_recordings(self):
        """Clear all recordings"""
        if not self.recordings:
            messagebox.showinfo("Clear All", "No recordings to clear.")
            return
            
        result = messagebox.askyesno(
            "Clear All Recordings",
            f"Are you sure you want to delete ALL {len(self.recordings)} recordings?\n\nThis action cannot be undone."
        )
        
        if result:
            try:
                deleted_count = 0
                for recording in self.recordings:
                    try:
                        os.remove(recording['filepath'])
                        deleted_count += 1
                    except:
                        pass
                        
                messagebox.showinfo("Clear All", f"Deleted {deleted_count} recordings.")
                self.load_recordings()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear recordings: {e}")
                
    def close_window(self):
        """Close recordings window"""
        self.window.destroy()

    def get_recording_count(self):
        """Get total number of recordings"""
        return len(self.recordings) if hasattr(self, 'recordings') else 0
