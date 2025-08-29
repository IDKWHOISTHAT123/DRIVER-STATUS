"""
Alert System for DBAS
Handles audio and visual alerts based on detection results
"""
import pygame
import os
import time
import threading
try:
    from .config import *
except ImportError:
    from config import *

class AlertSystem:
    def __init__(self):
        # Initialize pygame mixer for audio
        pygame.mixer.init()
        
        # Audio file mappings
        self.audio_files = {
            'drowsiness_warning': 'W.mp3',
            'drowsiness_critical': 'C.mp3',
            'device_warning': 'W-Device.mp3',
            'device_critical': 'C-Device.mp3',
            'food_drink_warning': 'W-FB.mp3',
            'food_drink_critical': 'C-FB.mp3',
            'smoking_warning': 'W-Smoke.mp3',
            'smoking_critical': 'C-Smoke.mp3',
            'seatbelt_warning': 'W-Seatbelt.mp3',
            'seatbelt_critical': 'C-Seatbelt.mp3'
        }
        
        # Load audio files
        self.loaded_sounds = {}
        self.load_audio_files()
        
        # Alert timing
        self.last_alert_time = {}
        self.alert_cooldown = 3.0  # Minimum time between same alerts
        
        # Current alert states
        self.current_alerts = {
            'drowsiness': ALERT_NORMAL,
            'device': ALERT_NORMAL,
            'food_drink': ALERT_NORMAL,
            'smoking': ALERT_NORMAL,
            'seatbelt': ALERT_NORMAL
        }
    
    def load_audio_files(self):
        """Load all audio files"""
        for alert_type, filename in self.audio_files.items():
            file_path = os.path.join(AUDIO_PATH, filename)
            if os.path.exists(file_path):
                try:
                    self.loaded_sounds[alert_type] = pygame.mixer.Sound(file_path)
                    self.loaded_sounds[alert_type].set_volume(AUDIO_VOLUME)
                except Exception as e:
                    print(f"Error loading audio file {filename}: {e}")
            else:
                print(f"Audio file not found: {file_path}")
    
    def play_alert_sound(self, alert_type):
        """Play alert sound with cooldown"""
        current_time = time.time()
        
        # Check cooldown
        if alert_type in self.last_alert_time:
            if current_time - self.last_alert_time[alert_type] < self.alert_cooldown:
                return
        
        # Play sound
        if alert_type in self.loaded_sounds:
            try:
                # Stop any currently playing sound
                pygame.mixer.stop()
                # Play new sound
                self.loaded_sounds[alert_type].play()
                self.last_alert_time[alert_type] = current_time
            except Exception as e:
                print(f"Error playing sound {alert_type}: {e}")
    
    def get_alert_color(self, alert_state):
        """Get color for alert state"""
        if alert_state == ALERT_NORMAL:
            return COLOR_GREEN
        elif alert_state == ALERT_WARNING:
            return COLOR_YELLOW
        else:  # CRITICAL
            return COLOR_RED
    
    def get_alert_text(self, alert_type, alert_state):
        """Get alert text for display"""
        if alert_state == ALERT_NORMAL:
            return f"{alert_type.upper()}: NORMAL"
        elif alert_state == ALERT_WARNING:
            return f"{alert_type.upper()}: WARNING"
        else:  # CRITICAL
            return f"{alert_type.upper()}: CRITICAL"
    
    def process_drowsiness_alert(self, drowsiness_state, drowsiness_factors):
        """Process drowsiness alerts"""
        self.current_alerts['drowsiness'] = drowsiness_state
        
        if drowsiness_state == ALERT_WARNING:
            self.play_alert_sound('drowsiness_warning')
        elif drowsiness_state == ALERT_CRITICAL:
            self.play_alert_sound('drowsiness_critical')
    
    def process_device_alert(self, device_state):
        """Process device usage alerts"""
        self.current_alerts['device'] = device_state
        
        if device_state == ALERT_WARNING:
            self.play_alert_sound('device_warning')
        elif device_state == ALERT_CRITICAL:
            self.play_alert_sound('device_critical')
    
    def process_food_drink_alert(self, food_drink_state):
        """Process food/drink alerts"""
        self.current_alerts['food_drink'] = food_drink_state
        
        if food_drink_state == ALERT_WARNING:
            self.play_alert_sound('food_drink_warning')
        elif food_drink_state == ALERT_CRITICAL:
            self.play_alert_sound('food_drink_critical')
    
    def process_smoking_alert(self, smoking_state):
        """Process smoking alerts"""
        self.current_alerts['smoking'] = smoking_state
        
        if smoking_state == ALERT_WARNING:
            self.play_alert_sound('smoking_warning')
        elif smoking_state == ALERT_CRITICAL:
            self.play_alert_sound('smoking_critical')
    
    def process_seatbelt_alert(self, seatbelt_state):
        """Process seatbelt alerts"""
        self.current_alerts['seatbelt'] = seatbelt_state
        
        if seatbelt_state == ALERT_WARNING:
            self.play_alert_sound('seatbelt_warning')
        elif seatbelt_state == ALERT_CRITICAL:
            self.play_alert_sound('seatbelt_critical')
    
    def get_overall_alert_state(self):
        """Get overall alert state (highest priority)"""
        alert_states = list(self.current_alerts.values())
        
        if ALERT_CRITICAL in alert_states:
            return ALERT_CRITICAL
        elif ALERT_WARNING in alert_states:
            return ALERT_WARNING
        else:
            return ALERT_NORMAL
    
    def process_all_alerts(self, drowsiness_results, object_results):
        """Process all alerts from detection results"""
        if drowsiness_results:
            self.process_drowsiness_alert(
                drowsiness_results['alert_state'],
                drowsiness_results['drowsiness_factors']
            )
        
        if object_results:
            self.process_device_alert(object_results['device_alert_state'])
            self.process_food_drink_alert(object_results['food_drink_alert_state'])
            self.process_smoking_alert(object_results['smoking_alert_state'])
            self.process_seatbelt_alert(object_results['seatbelt_alert_state'])
    
    def get_alert_summary(self):
        """Get summary of all current alerts"""
        return {
            'overall_state': self.get_overall_alert_state(),
            'individual_alerts': self.current_alerts.copy(),
            'alert_colors': {
                alert_type: self.get_alert_color(state)
                for alert_type, state in self.current_alerts.items()
            },
            'alert_texts': {
                alert_type: self.get_alert_text(alert_type, state)
                for alert_type, state in self.current_alerts.items()
            }
        }
    
    def cleanup(self):
        """Cleanup resources"""
        pygame.mixer.quit()
