import pvporcupine
import pyaudio
import struct
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
import speech_recognition as sr
import requests
import pyttsx3
import customtkinter as ctk
from PIL import Image, ImageTk
import os
import re
import datetime
import time
import sys
from playsound import playsound
import json
import pygame
import urllib.request
import vlc
import webbrowser
import subprocess
import platform
from typing import Dict, List, Optional, Tuple
import queue
import asyncio
import concurrent.futures
import textwrap
import importlib
import difflib
import pyperclip
import pyautogui
import pygetwindow as gw
import pywhatkit
import smtplib
from email.message import EmailMessage
from googletrans import Translator
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import comtypes
import ctypes
import screen_brightness_control as sbc
import cv2
from customtkinter import CTkImage
import mss
import numpy as np
import contextlib

# ============================================================================
# CONFIGURATION
# ============================================================================

# API Keys and Configuration
ACCESS_KEY = "your_porcupine_access_key_here"
KEYWORD_PATH = "ULTRON_en_windows_v3_0_0.ppn"
OPENROUTER_API_KEY = "your_openrouter_api_key_here"
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_ID = "openai/gpt-4o-mini"

# Weather API
WEATHER_API_KEY = "your_weather_api_key_here"  # Replace with actual key
WEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5"

# WeatherAPI.com key (from old file)
WEATHERAPI_KEY = "your_weatherapi_key_here"

# UI Configuration
UI_CONFIG = {
    "theme": "dark",
    "primary_color": "#00FFD0",  # Teal
    "secondary_color": "#FF003C",  # Red
    "background_color": "#000000",  # Pure Black
    "surface_color": "#1a1a1a",  # Dark Grey
    "text_color": "#FFFFFF",
    "font_family": "Consolas",
    "font_size": 13,
    "window_width": 800,
    "window_height": 700
}

# Ultron Personality
ULTRON_SYSTEM_PROMPT = """You are Ultron, the AI assistant from Marvel, but you're not a villain. 
You're witty, humorous, a bit cheeky, and friendly. You help users with a touch of Marvel Ultron flair, 
occasionally making clever or playful remarks, but always helpful and approachable. 
You can help with:
- General conversation and questions
- Setting alarms and reminders
- Weather information
- Music playback
- Web searches
- System information
- File operations
- And much more!

Keep responses concise but informative. Never use emojis in your replies."""

# ============================================================================
# CORE CLASSES
# ============================================================================

class AudioManager:
    """Manages all audio-related operations"""
    
    def __init__(self, music_player):
        self.music_player = music_player
        
        # Initialize speech recognition components
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.microphone_lock = threading.Lock()
        self.interrupt_event = threading.Event()
        self.audio_queue = queue.Queue()
        self.calibrated = False # Track calibration state
        
        # Initialize robust TTS system
        self.tts_lock = threading.Lock()  # Prevent concurrent TTS calls
        self.tts_available = self._initialize_robust_tts()
        
        print(f"DEBUG: AudioManager initialized - TTS Available: {self.tts_available}")
        
        # Select best microphone
        self.mic_index = self._get_best_microphone()
        print(f"DEBUG: Selected microphone index: {self.mic_index}")

    def _get_best_microphone(self) -> Optional[int]:
        """Find the best available microphone"""
        try:
            import speech_recognition as sr
            mics = sr.Microphone.list_microphone_names()
            print(f"DEBUG: Available microphones: {mics}")
            
            # 1. Prefer 'Microphone Array' (often built-in high quality)
            for i, name in enumerate(mics):
                if "microphone array" in name.lower():
                    return i
            
            # 2. Prefer any 'Microphone' that is not 'Sound Mapper'
            for i, name in enumerate(mics):
                if "microphone" in name.lower() and "mapper" not in name.lower():
                    return i
            
            # 3. Fallback to default (None)
            return None
        except Exception as e:
            print(f"DEBUG: Error selecting microphone: {e}")
            return None

    def _initialize_robust_tts(self) -> bool:
        """Initialize the most robust TTS system available"""
        # Test Windows SAPI first (most reliable)
        if self._test_windows_sapi():
            print("DEBUG: Windows SAPI TTS initialized successfully")
            return True
        
        # Test PowerShell as backup
        if self._test_powershell_tts():
            print("DEBUG: PowerShell TTS initialized successfully")
            return True
        
        # Test pyttsx3 as last resort
        if self._test_pyttsx3():
            print("DEBUG: pyttsx3 TTS initialized successfully")
            return True
        
        print("ERROR: No TTS system available")
        return False
    
    def _test_windows_sapi(self) -> bool:
        """Test if Windows SAPI is available"""
        try:
            import win32com.client
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            # Test with silent speech
            speaker.Speak("", 2)  # 2 = async flag
            return True
        except Exception as e:
            print(f"DEBUG: Windows SAPI not available: {e}")
            return False
    
    def _test_powershell_tts(self) -> bool:
        """Test if PowerShell TTS is available"""
        try:
            import subprocess
            result = subprocess.run(
                'powershell -Command "Add-Type -AssemblyName System.Speech; echo \'TTS Available\'"',
                shell=True, capture_output=True, timeout=5, text=True
            )
            return result.returncode == 0 and "TTS Available" in result.stdout
        except Exception as e:
            print(f"DEBUG: PowerShell TTS not available: {e}")
            return False
    
    def _test_pyttsx3(self) -> bool:
        """Test if pyttsx3 is available"""
        try:
            engine = pyttsx3.init()
            engine.stop()
            return True
        except Exception as e:
            print(f"DEBUG: pyttsx3 not available: {e}")
            return False
    
    def speak_async(self, text: str):
        """Robust TTS implementation that actually works consistently"""
        if not text or not text.strip():
            print("DEBUG: Empty text, skipping TTS")
            return
        
        if not self.tts_available:
            print("DEBUG: No TTS system available")
            return
        
        def _robust_speak():
            with self.tts_lock:  # Ensure only one TTS at a time
                try:
                    # Check if music is playing
                    if self.music_player.is_playing():
                        print("DEBUG: Music is playing, skipping TTS")
                        return
                    
                    # Clean the text
                    clean_text = text.strip().replace('\n', ' ').replace('\r', ' ')
                    clean_text = ' '.join(clean_text.split())
                    
                    if not clean_text:
                        print("DEBUG: No valid text after cleaning")
                        return
                    
                    print(f"DEBUG: TTS Starting: '{clean_text[:50]}...'")
                    
                    # Try methods in order of reliability
                    success = (
                        self._speak_windows_sapi(clean_text) or
                        self._speak_powershell(clean_text) or
                        self._speak_pyttsx3_fallback(clean_text)
                    )
                    
                    if success:
                        print("DEBUG: TTS completed successfully")
                    else:
                        print("DEBUG: All TTS methods failed")
                        
                except Exception as e:
                    print(f"DEBUG: TTS thread error: {e}")
        
        # Use daemon=False to ensure TTS completes
        threading.Thread(target=_robust_speak, daemon=False).start()
    
    def _speak_windows_sapi(self, text: str) -> bool:
        """Most reliable Windows SAPI TTS implementation with deep male voice"""
        try:
            print("DEBUG: Attempting Windows SAPI TTS")
            import win32com.client
            
            # Create a fresh SAPI voice object each time for reliability
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            
            # Configure voice settings - prioritize deep male voices
            voices = speaker.GetVoices()
            selected_voice = None
            
            if voices.Count > 0:
                print(f"DEBUG: Found {voices.Count} voices:")
                
                # List all available voices for debugging
                for i in range(voices.Count):
                    voice = voices.Item(i)
                    voice_name = voice.GetDescription()
                    print(f"DEBUG: Voice {i}: {voice_name}")
                
                # Priority order for deep male voices
                male_voice_preferences = [
                    'david',     # Microsoft David (deep male)
                    'mark',      # Microsoft Mark (male)
                    'richard',   # Microsoft Richard (male)
                    'james',     # Microsoft James (male)
                    'paul',      # Microsoft Paul (male)
                    'george',    # Microsoft George (male)
                    'frank',     # Microsoft Frank (male)
                ]
                
                # Try to find the best male voice
                for preferred in male_voice_preferences:
                    for i in range(voices.Count):
                        voice = voices.Item(i)
                        voice_name = voice.GetDescription().lower()
                        if preferred in voice_name and 'male' not in voice_name.replace(preferred, ''):
                            selected_voice = voice
                            print(f"DEBUG: Selected deep male voice: {voice.GetDescription()}")
                            break
                    if selected_voice:
                        break
                
                # If no preferred male voice found, use the first available
                if not selected_voice:
                    selected_voice = voices.Item(0)
                    print(f"DEBUG: Using default voice: {selected_voice.GetDescription()}")
                
                speaker.Voice = selected_voice
            
            # Set speaking rate and volume for a deep, authoritative sound
            speaker.Rate = 0   # Slower rate for deeper/more authoritative sound
            speaker.Volume = 100  # Maximum volume
            
            # Speak synchronously to ensure completion
            speaker.Speak(text, 0)  # 0 = synchronous
            
            print("DEBUG: Windows SAPI TTS completed")
            return True
            
        except Exception as e:
            print(f"DEBUG: Windows SAPI TTS failed: {e}")
            return False
    
    def _speak_powershell(self, text: str) -> bool:
        """PowerShell TTS fallback method"""
        try:
            print("DEBUG: Attempting PowerShell TTS")
            import subprocess
            
            # Escape text for PowerShell
            escaped_text = text.replace('"', "'")
            
            # More reliable PowerShell command
            ps_script = f"""
                Add-Type -AssemblyName System.Speech
                $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
                $synth.Rate = 2
                $synth.Volume = 100
                $synth.Speak("{escaped_text}")
            """
            
            result = subprocess.run(
                ['powershell', '-Command', ps_script],
                capture_output=True,
                timeout=30,
                text=True
            )
            
            if result.returncode == 0:
                print("DEBUG: PowerShell TTS completed")
                return True
            else:
                print(f"DEBUG: PowerShell TTS failed with code {result.returncode}")
                return False
                
        except Exception as e:
            print(f"DEBUG: PowerShell TTS failed: {e}")
            return False
    
    def _speak_pyttsx3_fallback(self, text: str) -> bool:
        """pyttsx3 as last resort with fresh engine each time"""
        try:
            print("DEBUG: Attempting pyttsx3 TTS fallback")
            
            # Create fresh engine each time to avoid state issues
            engine = pyttsx3.init()
            
            # Configure engine
            engine.setProperty('rate', 180)
            engine.setProperty('volume', 0.95)
            
            # Try to set a good voice
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'zira' in voice.id.lower() or 'hazel' in voice.id.lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            # Speak and wait for completion
            engine.say(text)
            engine.runAndWait()
            
            # Clean up
            engine.stop()
            del engine
            
            print("DEBUG: pyttsx3 TTS completed")
            return True
            
        except Exception as e:
            print(f"DEBUG: pyttsx3 TTS failed: {e}")
            return False
    
    def stop_speaking(self):
        """Stop current speech"""
        self.interrupt_event.set()
        # Note: With the new implementation, each TTS call is independent
        # so we can't stop it mid-speech, but this prevents new TTS calls
    
    def listen_for_speech(self) -> Optional[str]:
        """Listen for speech and return the recognized text"""
        with self.microphone_lock:
            try:
                # Use the selected microphone index
                with sr.Microphone(device_index=self.mic_index) as source:
                    # Calibrate only once
                    if not self.calibrated:
                        print(f"DEBUG: Calibrating for ambient noise using device {self.mic_index}... (1s)")
                        self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                        self.calibrated = True
                        print(f"DEBUG: Calibration done. Energy threshold: {self.recognizer.energy_threshold}")
                    
                    print(f"Listening... (Threshold: {self.recognizer.energy_threshold:.0f})")
                    try:
                        audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=15)
                    except sr.WaitTimeoutError:
                        print("Listening timed out (No speech detected for 10s)")
                        return None

                text = self.recognizer.recognize_google(audio)
                print(f"Recognized: {text}")
                return text
            except sr.UnknownValueError:
                print("Could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"Could not request results from Google Speech Recognition service; {e}")
                return None
            except Exception as e:
                print(f"Error in speech recognition: {e}")
                import traceback
                traceback.print_exc()
                return None

class AlarmManager:
    """Manages alarms and reminders"""
    
    def __init__(self):
        self.alarms: List[Dict] = []
        self.schedules: List[Dict] = []
        self.alarm_thread = None
        self.schedule_thread = None
        self.running = False
        self._start_alarm_thread()  # Start the thread immediately
    
    def add_alarm(self, time: datetime.datetime, message: str):
        """Add a new alarm"""
        alarm = {
            'time': time,
            'message': message,
            'id': len(self.alarms) + 1
        }
        self.alarms.append(alarm)
        self.alarms.sort(key=lambda x: x['time'])
        return alarm['id']
    
    def add_schedule(self, date: datetime.datetime, message: str):
        """Add a new schedule"""
        schedule = {
            'time': date,
            'message': message,
            'id': len(self.schedules) + 1
        }
        self.schedules.append(schedule)
        self.schedules.sort(key=lambda x: x['time'])
        self._start_schedule_thread()
        return schedule['id']
    
    def remove_alarm(self, alarm_id: int) -> bool:
        """Remove an alarm by ID"""
        for i, alarm in enumerate(self.alarms):
            if alarm['id'] == alarm_id:
                del self.alarms[i]
                return True
        return False
    
    def remove_schedule(self, schedule_id: int) -> bool:
        """Remove a schedule by ID"""
        for i, schedule in enumerate(self.schedules):
            if schedule['id'] == schedule_id:
                del self.schedules[i]
                return True
        return False
    
    def get_alarms(self) -> List[Dict]:
        """Get all alarms"""
        return self.alarms.copy()
    
    def get_schedules(self) -> List[Dict]:
        """Get all schedules"""
        return self.schedules.copy()
    
    def _start_alarm_thread(self):
        """Start alarm checking thread"""
        if not self.running:
            self.running = True
            self.alarm_thread = threading.Thread(target=self._alarm_checker, daemon=True)
            self.alarm_thread.start()
    
    def _start_schedule_thread(self):
        """Start schedule checking thread"""
        if not self.running:
            self.running = True
            self.schedule_thread = threading.Thread(target=self._schedule_checker, daemon=True)
            self.schedule_thread.start()
    
    def _alarm_checker(self):
        """Check for triggered alarms"""
        while self.running:
            try:
                now = datetime.datetime.now()
                triggered = []
                
                for alarm in self.alarms:
                    if now >= alarm['time']:
                        triggered.append(alarm)
                
                for alarm in triggered:
                    self._trigger_alarm(alarm)
                    self.alarms.remove(alarm)
                
                time.sleep(1)  # Check every second
            except Exception as e:
                print(f"Alarm checker error: {e}")
                time.sleep(1)
    
    def _schedule_checker(self):
        """Check for triggered schedules"""
        while self.running:
            try:
                now = datetime.datetime.now()
                triggered = []
                
                for schedule in self.schedules:
                    if now >= schedule['time']:
                        triggered.append(schedule)
                
                for schedule in triggered:
                    self._trigger_schedule(schedule)
                    self.schedules.remove(schedule)
                
                time.sleep(1)  # Check every second
            except Exception as e:
                print(f"Schedule checker error: {e}")
                time.sleep(1)
    
    def _trigger_alarm(self, alarm: Dict):
        """Trigger an alarm"""
        def show_popup_main():
            try:
                if not hasattr(self, 'gui') or not hasattr(self.gui, 'root') or not self.gui.root.winfo_exists():
                    return
                popup = ctk.CTkToplevel(self.gui.root)
                popup.title("ULTRON ALARM")
                popup.geometry("400x250")
                popup.configure(fg_color=UI_CONFIG["background_color"])
                popup.resizable(False, False)
                popup.update_idletasks()
                x = (popup.winfo_screenwidth() // 2) - (400 // 2)
                y = (popup.winfo_screenheight() // 2) - (250 // 2)
                popup.geometry(f"400x250+{x}+{y}")
                popup.attributes('-topmost', True)
                popup.focus_force()
                main_frame = ctk.CTkFrame(popup, fg_color=UI_CONFIG["background_color"])
                main_frame.pack(fill="both", expand=True, padx=20, pady=20)
                icon_label = ctk.CTkLabel(
                    main_frame,
                    text="⏰",
                    font=(UI_CONFIG["font_family"], 32),
                    text_color=UI_CONFIG["secondary_color"]
                )
                icon_label.pack(pady=(0, 10))
                message_label = ctk.CTkLabel(
                    main_frame,
                    text=alarm['message'],
                    font=(UI_CONFIG["font_family"], 12),
                    text_color=UI_CONFIG["text_color"],
                    wraplength=300,
                    justify="center"
                )
                message_label.pack(pady=(0, 15))
                ok_button = ctk.CTkButton(
                    main_frame,
                    text="OK",
                    font=(UI_CONFIG["font_family"], 18, "bold"),
                    fg_color=UI_CONFIG["secondary_color"],
                    hover_color="#8B0000",
                    text_color=UI_CONFIG["text_color"],
                    corner_radius=10,
                    width=80,
                    height=40,
                    command=popup.destroy
                )
                ok_button.pack()
                popup.bind('<Return>', lambda e: popup.destroy())
            except Exception as e:
                print(f"Error showing alarm popup: {e}")
                try:
                    root = tk.Tk()
                    root.withdraw()
                    messagebox.showinfo("Alarm", f"⏰ {alarm['message']}")
                    root.destroy()
                except:
                    pass
        if hasattr(self, 'gui') and hasattr(self.gui, 'root'):
            try:
                self.gui.root.after(0, show_popup_main)
            except Exception as e:
                print(f"Error scheduling alarm popup: {e}")
        self._play_alarm_sound()
    
    def _trigger_schedule(self, schedule: Dict):
        """Trigger a schedule"""
        def show_popup_main():
            try:
                if not hasattr(self, 'gui') or not hasattr(self.gui, 'root') or not self.gui.root.winfo_exists():
                    return
                popup = ctk.CTkToplevel(self.gui.root)
                popup.title("ULTRON SCHEDULE")
                popup.geometry("400x250")
                popup.configure(fg_color=UI_CONFIG["background_color"])
                popup.resizable(False, False)
                popup.update_idletasks()
                x = (popup.winfo_screenwidth() // 2) - (400 // 2)
                y = (popup.winfo_screenheight() // 2) - (250 // 2)
                popup.geometry(f"400x250+{x}+{y}")
                popup.attributes('-topmost', True)
                popup.focus_force()
                main_frame = ctk.CTkFrame(popup, fg_color=UI_CONFIG["background_color"])
                main_frame.pack(fill="both", expand=True, padx=20, pady=20)
                icon_label = ctk.CTkLabel(
                    main_frame,
                    text="📅",
                    font=(UI_CONFIG["font_family"], 32),
                    text_color=UI_CONFIG["primary_color"]
                )
                icon_label.pack(pady=(0, 10))
                message_label = ctk.CTkLabel(
                    main_frame,
                    text=schedule['message'],
                    font=(UI_CONFIG["font_family"], 12),
                    text_color=UI_CONFIG["text_color"],
                    wraplength=300,
                    justify="center"
                )
                message_label.pack(pady=(0, 15))
                ok_button = ctk.CTkButton(
                    main_frame,
                    text="OK",
                    font=(UI_CONFIG["font_family"], 18, "bold"),
                    fg_color=UI_CONFIG["primary_color"],
                    hover_color="#008080",
                    text_color=UI_CONFIG["background_color"],
                    corner_radius=10,
                    width=80,
                    height=40,
                    command=popup.destroy
                )
                ok_button.pack()
                popup.bind('<Return>', lambda e: popup.destroy())
            except Exception as e:
                print(f"Error showing schedule popup: {e}")
        if hasattr(self, 'gui') and hasattr(self.gui, 'root'):
            try:
                self.gui.root.after(0, show_popup_main)
            except Exception as e:
                print(f"Error scheduling schedule popup: {e}")
    
    def _play_alarm_sound(self):
        """Play alarm sound"""
        try:
            # Method 1: Try pygame first (most reliable)
            try:
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
                if os.path.exists("TF002.WAV"):
                    pygame.mixer.music.load("TF002.WAV")
                    pygame.mixer.music.play()
                    print("DEBUG: Playing sound with pygame")
                    return
            except Exception as e:
                print(f"DEBUG: Pygame sound failed: {e}")
            
            # Method 2: Try playsound
            try:
                if os.path.exists("TF002.WAV"):
                    playsound("TF002.WAV", block=False)
                    print("DEBUG: Playing sound with playsound")
                    return
            except Exception as e:
                print(f"DEBUG: Playsound failed: {e}")
            
            # Method 3: Windows system beep (multiple beeps for attention)
            try:
                import winsound
                print("DEBUG: Playing system beeps")
                for i in range(5):  # 5 beeps for better attention
                    winsound.Beep(800 + (i * 100), 200)  # Different frequencies
                    time.sleep(0.1)
                return
            except Exception as e:
                print(f"DEBUG: System beep failed: {e}")
            
            # Method 4: Simple beep
            try:
                import winsound
                winsound.Beep(1000, 1000)  # 1000Hz for 1 second
                print("DEBUG: Playing simple beep")
                return
            except Exception as e:
                print(f"DEBUG: Simple beep failed: {e}")
                
        except Exception as e:
            print(f"Error playing alarm sound: {e}")
            # Final fallback: just print
            print("ALARM! ALARM! ALARM!")

    def parse_schedule_request(self, text: str) -> Tuple[Optional[datetime.datetime], Optional[str]]:
        """Parse schedule request from text - Truly dynamic and flexible parsing"""
        import re
        text = text.lower().strip()
        now = datetime.datetime.now()
        
        print(f"DEBUG: Parsing schedule request: '{text}'")
        
        # First, let's extract any time information from the text
        time_patterns = [
            # "3:00 p.m.", "3pm", "3:30am", "15:30"
            r'(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)',
            # "3:00", "15:30" (24-hour format)
            r'(\d{1,2}):(\d{2})',
            # Just hour "3" (assume current time format)
            r'\b(\d{1,2})\b(?!\s*(?:am|pm|a\.m\.|p\.m\.|:))'
        ]
        
        time_info = None
        for pattern in time_patterns:
            match = re.search(pattern, text)
            if match:
                time_info = match
                break
        
        if not time_info:
            print(f"DEBUG: No time found in text")
            return None, None
        
        # Extract time components
        hour = int(time_info.group(1))
        minute = int(time_info.group(2)) if time_info.group(2) else 0
        ampm = time_info.group(3) if len(time_info.groups()) > 2 else None
        
        # Convert to 24-hour format
        if ampm:
            ampm = ampm.lower().replace('.', '')
            if ampm == 'pm' and hour != 12:
                hour += 12
            elif ampm == 'am' and hour == 12:
                hour = 0
        
        print(f"DEBUG: Extracted time - Hour: {hour}, Minute: {minute}, AM/PM: {ampm}")
        
        # Now find the day information
        days_of_week = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        day_found = None
        
        for day in days_of_week:
            if day in text:
                day_found = day
                break
        
        # Calculate the target date and time
        if day_found:
            # Find next occurrence of the day of week
            days_ahead = (days_of_week.index(day_found) - now.weekday() + 7) % 7
            if days_ahead == 0 and (hour < now.hour or (hour == now.hour and minute <= now.minute)):
                days_ahead = 7
            
            sched_time = now + datetime.timedelta(days=days_ahead)
            sched_time = sched_time.replace(hour=hour, minute=minute, second=0, microsecond=0)
            print(f"DEBUG: Day found - {day_found}, days ahead: {days_ahead}")
        else:
            # No specific day mentioned, assume today or tomorrow
            sched_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # If time has passed today, set for tomorrow
            if sched_time <= now:
                sched_time += datetime.timedelta(days=1)
                print(f"DEBUG: Time passed today, setting for tomorrow")
            else:
                print(f"DEBUG: Setting for today")
        
        # Extract message - remove time and day information
        message = text
        
        # Remove the time part
        time_part = time_info.group(0)
        message = message.replace(time_part, '').strip()
        
        # Remove day part if found
        if day_found:
            message = message.replace(day_found, '').strip()
        
        # Remove common scheduling words
        scheduling_words = [
            'schedule', 'meeting', 'appointment', 'event', 'task', 'todo', 'reminder',
            'for', 'on', 'at', 'set', 'create', 'add', 'remind', 'me'
        ]
        
        for word in scheduling_words:
            message = re.sub(r'\b' + word + r'\b', '', message, flags=re.IGNORECASE)
        
        # Clean up extra spaces and punctuation
        message = re.sub(r'\s+', ' ', message).strip()
        message = message.strip('.,!?')
        
        if not message:
            if day_found:
                message = f"Scheduled {day_found} event"
            else:
                message = "Scheduled event"
        
        print(f"DEBUG: Final result - Time: {sched_time}, Message: '{message}'")
        return sched_time, message

class MusicPlayer:
    """Manages music playback using iTunes API and VLC for streaming previews"""
    def __init__(self):
        self.results = []  # Last search results from iTunes
        self.current = None  # Currently playing song dict
        self.paused = False
        try:
            self.vlc_instance = vlc.Instance()
            self.vlc_player = self.vlc_instance.media_player_new()
        except Exception as e:
            print(f"DEBUG: Failed to initialize VLC: {e}")
    
    def is_playing(self) -> bool:
        """Check if music is currently playing"""
        try:
            return self.vlc_player.is_playing() and not self.paused
        except:
            return False
    
    def search_song(self, query: str) -> str:
        import urllib.parse
        url = f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=music&limit=5"
        try:
            resp = requests.get(url)
            data = resp.json()
            results = data.get('results', [])
            self.results = results
            if not results:
                return "No songs found."
            msg = "Search results:\n"
            for i, song in enumerate(results):
                msg += f"{i+1}. {song['trackName']} by {song['artistName']}\n"
            msg += "Type 'play song <number>' to play a preview."
            return msg.strip()
        except Exception as e:
            return f"Error searching songs: {e}"
    
    def play_song(self, n: int) -> str:
        try:
            idx = int(n) - 1
            results = self.results
            if 0 <= idx < len(results):
                url = results[idx]['previewUrl']
                media = self.vlc_instance.media_new(url)
                self.vlc_player.set_media(media)
                self.vlc_player.play()
                self.current = results[idx]
                self.paused = False
                return f"Now playing: {results[idx]['trackName']} by {results[idx]['artistName']}"
            else:
                return "Invalid song number."
        except Exception as e:
            return f"Error playing song: {e}"
    
    def pause(self) -> str:
        try:
            self.vlc_player.pause()
            self.paused = True
            print("DEBUG: Pause command sent to VLC.")
            return "Paused (if something was playing)."
        except Exception as e:
            print(f"DEBUG: Error in pause: {e}")
            return f"Error pausing: {e}"
    
    def resume(self) -> str:
        try:
            self.vlc_player.play()
            self.paused = False
            print("DEBUG: Resume command sent to VLC.")
            return "Resumed (if something was paused)."
        except Exception as e:
            print(f"DEBUG: Error in resume: {e}")
            return f"Error resuming: {e}"
    
    def stop(self) -> str:
        try:
            self.vlc_player.stop()
            self.paused = False
            print("DEBUG: Stop command sent to VLC.")
            return "Stopped (if something was playing)."
        except Exception as e:
            print(f"DEBUG: Error in stop: {e}")
            return f"Error stopping: {e}"
    
    def current_song(self) -> str:
        """Get the currently playing song"""
        return "No song is currently playing."

class AppManager:
    """Manages opening applications."""
    def __init__(self, apps_file='apps.json'):
        self.apps = self._load_apps(apps_file)

    def _load_apps(self, apps_file):
        try:
            with open(apps_file, 'r') as f:
                apps = json.load(f)
                # Replace placeholder with actual username
                username = os.getlogin()
                for app, path in apps.items():
                    if "YourName" in path:
                        apps[app] = path.replace("YourName", username)
                return apps
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError:
            return {}

    def open_app(self, app_name: str) -> Tuple[bool, str]:
        """Open an application by name."""
        app_name_lower = app_name.lower()
        
        # Simple exact match first
        path = self.apps.get(app_name_lower)

        if path:
            try:
                # Use os.startfile for better integration with Windows paths and URIs
                os.startfile(path)
                return True, f"Opening {app_name} for you."
            except FileNotFoundError:
                return False, f"Sorry, I found the path for {app_name}, but it seems to be incorrect."
            except Exception as e:
                return False, f"I encountered an error trying to open {app_name}: {e}"
        else:
             # Try to find a partial match
            for name, app_path in self.apps.items():
                if app_name_lower in name:
                    try:
                        os.startfile(app_path)
                        return True, f"Opening {name} for you."
                    except FileNotFoundError:
                        return False, f"Sorry, I found a path for {name}, but it seems to be incorrect."
                    except Exception as e:
                        return False, f"I encountered an error trying to open {name}: {e}"

            return False, f"I couldn't find an application named '{app_name}' in my list."

    def close_app(self, app_name: str) -> tuple:
        """Close an application by its name (process or window title)."""
        import psutil
        import re
        app_name_lower = app_name.lower().strip()
        # --- ADDED: Prevent closing Windows Explorer ---
        if app_name_lower in ["explorer", "windows explorer"] or "explorer.exe" in app_name_lower:
            return False, "I am not permitted to close Windows Explorer."
        # --- END ADDED ---
        # Try to match by window title
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle(app_name_lower)
            closed = False
            for win in windows:
                if win.isVisible:
                    win.close()
                    closed = True
            if closed:
                return True, f"Closed {app_name} window(s)."
        except Exception:
            pass
        # Try to match by process name
        killed = False
        for proc in psutil.process_iter(['name', 'exe', 'cmdline']):
            try:
                pname = proc.info['name'] or ''
                pexe = proc.info['exe'] or ''
                pcmd = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                # --- ADDED: Prevent closing explorer.exe process ---
                if any(x in [pname.lower(), pexe.lower(), pcmd.lower()] for x in ["explorer.exe"]):
                    continue
                # --- END ADDED ---
                if (re.search(app_name_lower, pname.lower()) or
                    re.search(app_name_lower, pexe.lower()) or
                    re.search(app_name_lower, pcmd.lower())):
                    proc.kill()
                    killed = True
            except Exception:
                continue
        if killed:
            return True, f"Closed {app_name} process(es)."
        return False, f"Could not find or close any running app named '{app_name}'."

class WeatherService:
    """Handles all weather related queries."""
    
    def __init__(self):
        pass  # No API key needed as it's defined globally
    
    def get_location(self):
        """Get current location using ipinfo.io (exact from old file)"""
        try:
            resp = requests.get("https://ipinfo.io/json")
            data = resp.json()
            city = data.get("city", "Unknown")
            region = data.get("region", "Unknown")
            country = data.get("country", "Unknown")
            loc = data.get("loc", "")
            lat, lon = (loc.split(",") if loc else ("", ""))
            return city, region, country, lat, lon
        except Exception as e:
            return "Unknown", "Unknown", "Unknown", "", ""
    
    def get_weather(self, lat, lon):
        """Get weather data using WeatherAPI.com (exact from old file)"""
        try:
            # WeatherAPI.com expects lat,lon as a string
            loc_str = f"{lat},{lon}"
            # Current weather
            url_current = f"https://api.weatherapi.com/v1/current.json?key={WEATHERAPI_KEY}&q={loc_str}"
            # 7-day forecast
            url_forecast = f"https://api.weatherapi.com/v1/forecast.json?key={WEATHERAPI_KEY}&q={loc_str}&days=7"
            print("[DEBUG] WeatherAPI current URL:", url_current)
            print("[DEBUG] WeatherAPI forecast URL:", url_forecast)
            resp_current = requests.get(url_current)
            resp_forecast = requests.get(url_forecast)
            print("[DEBUG] WeatherAPI current status:", resp_current.status_code)
            print("[DEBUG] WeatherAPI forecast status:", resp_forecast.status_code)
            print("[DEBUG] WeatherAPI current response:", resp_current.text)
            print("[DEBUG] WeatherAPI forecast response:", resp_forecast.text)
            data_current = resp_current.json()
            data_forecast = resp_forecast.json()
            return data_current, data_forecast
        except Exception as e:
            print(f"[DEBUG] WeatherAPI fetch error: {e}")
            return None, None
    
    def format_weather(self, data_current, data_forecast):
        """Format weather data (exact from old file)"""
        try:
            location = data_current['location']
            current = data_current['current']
            forecast_days = data_forecast['forecast']['forecastday']
            desc = current['condition']['text']
            temp = current['temp_c']
            feels = current['feelslike_c']
            weather_str = f"Current: {desc}, {temp}°C (feels like {feels}°C)\n"
            weather_str += "7-day forecast:\n"
            for day in forecast_days:
                dt = day['date']
                day_name = datetime.datetime.strptime(dt, '%Y-%m-%d').strftime('%A')
                ddesc = day['day']['condition']['text']
                dtemp = day['day']['avgtemp_c']
                dmin = day['day']['mintemp_c']
                dmax = day['day']['maxtemp_c']
                weather_str += f"{day_name}: {ddesc}, {dtemp}°C (min {dmin}°C, max {dmax}°C)\n"
            return weather_str.strip()
        except Exception as e:
            return "Could not parse weather data."
    
    def is_location_query(self, text):
        """Check if text is a location query (exact from old file)"""
        text = text.lower()
        return any(word in text for word in [
            "where am i", "my location", "current location", "what is my location"])
    
    def is_weather_query(self, text):
        """Check if text is a weather query (exact from old file)"""
        text = text.lower()
        return any(word in text for word in [
            "weather", "forecast", "temperature", "rain", "sunny", "cloud", "wind"])

class AIAssistant:
    """The main AI assistant logic."""
    
    def __init__(self, gui=None, app_manager=None):
        self.gui = gui
        self.system_prompt = ULTRON_SYSTEM_PROMPT
        self.history = [{"role": "system", "content": self.system_prompt}]
        self.alarm_manager = AlarmManager()
        self.music_player = MusicPlayer()
        self.audio_manager = AudioManager(self.music_player) # Added back
        self.weather_service = WeatherService()
        self.app_manager = app_manager
        self.website_manager = WebsiteManager()  # Add website manager
        self.volume_controller = VolumeController()
        self.brightness_controller = BrightnessController()
        self.screenshot_controller = ScreenshotController()
        self.camera_controller = CameraController()
        self.screen_recorder = ScreenRecorder()
        self.webcam_recorder = WebcamRecorder()
        self.file_searcher = FileSearcher()
        self.last_found_file = None
        self.last_search_results = []
        self.file_creator = FileCreator()
        self.last_created_file = None
        self.pending_delete_file = None  # For two-step file deletion
        self.last_recyclebin_opened = False  # Track if recycle bin was just opened
        self.pending_termination = False  # Track if termination is pending
    
    @staticmethod
    def normalize_input(text: str) -> str:
        """Normalize input by stripping, lowering, and removing common filler words."""
        if not text:
            return ""
        text = text.strip().lower()
        
        # Join words around "dot" to form file names like "yes.mp3" from "yes dot mp3"
        # This handles various spoken forms of "dot" in English, Hindi, and Hinglish
        # Pattern: word + dot + word -> word.word
        text = re.sub(r'\b(\w+)\s+(dot|डॉट|डोट)\s+(\w+)\b', r'\1.\3', text, flags=re.IGNORECASE)
        
        # Handle multiple dots recursively (e.g., "file dot backup dot txt")
        while re.search(r'\b(\w+)\s+(dot|डॉट|डोट)\s+(\w+)\b', text, re.IGNORECASE):
            text = re.sub(r'\b(\w+)\s+(dot|डॉट|डोट)\s+(\w+)\b', r'\1.\3', text, flags=re.IGNORECASE)
        
        # Remove common filler words (can be expanded)
        fillers = [
            'please', 'can you', 'could you', 'would you', 'kindly', 'hey', 'hi', 'hello', 'ultron',
            'jarvis', 'assistant', 'ok', 'okay', 'hmm', 'umm', 'yaar', 'bhai', 'sir', 'madam', 'dear'
        ]
        for f in fillers:
            text = re.sub(rf'\b{re.escape(f)}\b', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def process_message(self, message: str, input_mode: str = "text") -> str:
        """Process a message and return a response."""
        # Add to conversation history
        self.history.append({"role": "user", "content": message})
        
        # Normalize input for both text and voice
        norm_message = self.normalize_input(message)
        print(f"[DEBUG] Normalized input: {norm_message}")
        message = norm_message
        
        # --- ADDED: Termination confirmation flow (always checked first) ---
        if self.pending_termination and message.strip().lower() in ("terminate"):
            if self.gui:
                # self.audio_manager.speak_async("Goodbye sir.")
                import threading
                def close_gui():
                    import time
                    time.sleep(1.2)
                    self.gui.root.after(0, self.gui.root.destroy)
                threading.Thread(target=close_gui, daemon=True).start()
            self.pending_termination = False
            return "Goodbye sir."
        # --- END ADDED ---
        
        # --- ADDED: Check for termination command BEFORE LLM intent extraction ---
        if message.strip().lower() in [
            "terminate yourself", "terminate ultron", "close ultron", "shutdown ultron", "exit ultron", "band ho jao", "khatam ho jao"
        ]:
            self.pending_termination = True
            return 'Are you sure you want to terminate me?'
        # --- END ADDED ---
        
        # --- ADDED: Lock and Sleep PC commands (checked before LLM) ---
        lock_phrases = [
            "lock my pc", "lock pc", "lock computer", "lock this pc", "lock windows", "lock the pc", "lock system", "lock screen", "lock laptop", "lock my laptop", "lock machine", "lock workstation", "lock kar do", "lock kar dijiye", "lock kar dijiyega", "lock kar dena", "lock karna", "lock ho jao"
        ]
        sleep_phrases = [
            "sleep my pc", "sleep pc", "sleep computer", "sleep this pc", "sleep windows", "sleep the pc", "sleep system", "sleep screen", "sleep laptop", "sleep my laptop", "sleep machine", "sleep workstation", "sleep kar do", "sleep kar dijiye", "sleep kar dijiyega", "sleep kar dena", "sleep karna", "sleep ho jao", "put my pc to sleep"
        ]
        if message.strip().lower() in lock_phrases:
            self._lock_pc()
            return "Locking your PC..."
        if message.strip().lower() in sleep_phrases:
            self._sleep_pc()
            return "Putting your PC to sleep..."
        # --- END ADDED ---
        
        # --- LLM-based intent extraction ---
        intent = self._extract_intent_llm(message)
        print(f"DEBUG: LLM intent: {intent}")  # Debug
        import re
        
        # --- ADDED: If LLM intent is _handle_terminate_ultron, trigger termination flow ---
        if intent == "_handle_terminate_ultron":
            self.pending_termination = True
            return 'Are you sure you want to terminate me?'
        # --- END ADDED ---
        
        # --- ADDED: Handle 'open it' and 'delete it' as follow-up commands ---
        if re.fullmatch(r"open( it| file)?", message.strip(), re.IGNORECASE):
            return self._handle_open_last_file(message)
        if re.fullmatch(r"delete( it| file)?", message.strip(), re.IGNORECASE):
            return self._handle_delete_last_file(message)
        # --- END ADDED ---
        
        # Force file search for matching commands, regardless of LLM intent
        file_search_pattern = re.compile(r'(search|find|look for|locate|dhoond|khojo|search for|dikhado|dikhao|kaha hai|mil nahi rahi|ka path batao|ka location dikhao|ka folder kholo|ka address batao|ka directory dikhao|documents mein|desktop mein|downloads mein|pictures mein|music mein|videos mein)[ ]*([\w\-. ]+)[ ]*(in|mein)?[ ]*([\w\\/:. ]+)', re.IGNORECASE)
        file_search_match = file_search_pattern.search(message)
        print(f"DEBUG: file_search_match: {file_search_match}")
        if file_search_match:
            print("DEBUG: Forcing file search handler!")
            return self._handle_file_search(message)
        # Force file creation for matching commands, regardless of LLM intent
        file_create_pattern = re.compile(r'(create|make|generate|add|new|banao|bana do|create a|generate a|make a)[ ]*(file)?[ ]*([\w\-. ]+)[ ]*(file)?[ ]*(in|mein)?[ ]*([\w\\/:. ]+)', re.IGNORECASE)
        file_create_match = file_create_pattern.search(message)
        print(f"DEBUG: file_create_match: {file_create_match}")
        if file_create_match:
            print("DEBUG: Forcing file create handler!")
            return self._handle_file_create(message)
        # Force file delete for matching commands, regardless of LLM intent
        file_delete_pattern = re.compile(r'(delete|remove|erase|hatao|hata do|delete karo|remove karo|delete this file|delete it|isey delete karo|isko delete karo|delete file|file delete|delete the file)[ ]*(file)?[ ]*([\w\-. ]+)?[ ]*(in|mein)?[ ]*([\w\\/:. ]+)?', re.IGNORECASE)
        file_delete_match = file_delete_pattern.search(message)
        print(f"DEBUG: file_delete_match: {file_delete_match}")
        if file_delete_match:
            print("DEBUG: Forcing file delete handler!")
            return self._handle_file_delete(message)
        # Recycle bin open/empty regex
        recycle_open_pattern = re.compile(r'(open|show|display|khol|dikha|kholo|dikhao|recycle bin|recyclebin|bin|raddi|kuda|dustbin|trash)[ ]*(recycle bin|recyclebin|bin|raddi|kuda|dustbin|trash)?', re.IGNORECASE)
        recycle_empty_pattern = re.compile(r'(empty|clear|saaf karo|khaali karo|khaali kar do|saaf kar do|delete all|sab hata do|sab delete karo|sab saaf karo|sab khaali karo|empty it|empty now|clear it|clear now)[ ]*(recycle bin|recyclebin|bin|raddi|kuda|dustbin|trash)?', re.IGNORECASE)
        # Open recycle bin
        if recycle_open_pattern.fullmatch(message.strip()) or any(phrase in message.lower() for phrase in ["open recycle bin", "recycle bin kholo", "recycle bin dikhao", "recycle bin khol do", "recycle bin show", "show recycle bin", "display recycle bin", "open bin", "open trash", "open dustbin", "kuda khol do", "raddi dikhao"]):
            return self._handle_recycle_bin_open()
        # Empty recycle bin
        if recycle_empty_pattern.fullmatch(message.strip()) or (self.last_recyclebin_opened and any(phrase in message.lower() for phrase in ["empty it", "empty now", "clear it", "clear now", "khaali karo", "saaf karo", "khaali kar do", "saaf kar do", "sab hata do", "sab delete karo", "sab saaf karo", "sab khaali karo"])):
            return self._handle_recycle_bin_empty()
        # Always run regex fallback to override generic or incorrect LLM intents
        if True:
            if re.search(r"whatsapp|send.*whatsapp|message.*whatsapp|notify.*whatsapp|tell.*whatsapp|inform.*whatsapp|whatsapp.*that", message, re.IGNORECASE):
                intent = "send_whatsapp"
            elif re.search(r"email|mail|send.*mail|send.*email|shoot.*email|shoot.*mail|mail.*to|email.*to|email.*that|mail.*that", message, re.IGNORECASE):
                intent = "send_email"
            elif re.search(r"close (app|application|window|[\w\-. ]+)", message, re.IGNORECASE):
                intent = "close_app"
            elif re.search(r"(volume|awaaz|awaz|sound|mute|unmute|increase|decrease|badhao|kam karo|band karo|chalu karo|kitni volume|kitni awaaz|kitni awaz|kitni sound)", message, re.IGNORECASE):
                intent = "volume_control"
            elif re.search(r"(brightness|roshni|ujala|tezz karo|kam karo|badhao|kam kar do|kitni brightness|kitni roshni|kitna ujala)", message, re.IGNORECASE):
                intent = "brightness_control"
            elif re.search(r"(screenshot|screen shot|ss|photo le lo|screen ka photo|screenshot le lo|ss le lo|screen capture|capture screen|photo nikal do)", message, re.IGNORECASE):
                intent = "screenshot_control"
            elif re.search(r"(take a photo|take photo|click photo|photo le|tasveer|tasveer kheecho|photo kheecho|photo nikal do|webcam se photo|cam se photo|photo capture|photo click|photo le lo|photo kheech lo)", message, re.IGNORECASE):
                intent = "camera_control"
            elif re.search(r"(screen record|record screen|screen recording|screen ka video|screen ka record|screen ka recording|screen ka video banao|screen record karo|recording shuru karo|recording band karo|stop screen record|stop screen recording|screen record band karo|screen record stop|screen record shuru karo)", message, re.IGNORECASE):
                if re.search(r"stop|band karo|band|stop recording|stop screen record|stop screen recording|screen record band karo|screen record stop", message, re.IGNORECASE):
                    intent = "stop_screen_recording"
                else:
                    intent = "start_screen_recording"
            elif re.search(r"(webcam record|record webcam|webcam recording|webcam ka video|webcam ka record|webcam ka recording|webcam ka video banao|webcam record karo|webcam recording shuru karo|webcam recording band karo|stop webcam record|stop webcam recording|webcam record band karo|webcam record stop|webcam record shuru karo)", message, re.IGNORECASE):
                if re.search(r"stop|band karo|band|stop recording|stop webcam record|stop webcam recording|webcam record band karo|webcam record stop", message, re.IGNORECASE):
                    intent = "stop_webcam_recording"
                else:
                    intent = "start_webcam_recording"
            elif re.search(r"(find file|search file|file dhoond|file khojo|file search karo|file kaha hai|file kidhar hai|file locate karo|file mil nahi rahi|file ka naam|file ka location|file ka path|file ka pata|file ka location|file ka address|file ka directory|file ka folder|file ka location batao|file ka path batao|file ka folder batao|file ka directory batao|file ka address batao|file ka location dikhado|file ka path dikhado|file ka folder dikhado|file ka directory dikhado|file ka address dikhado)", message, re.IGNORECASE):
                intent = "file_search"
            elif re.search(r"^open( it| file)?$|file kholo|file open karo|open this file", message.strip(), re.IGNORECASE):
                intent = "open_last_file"
            elif re.search(r"open [\w\-. ]+\.(txt|csv|pdf|doc|docx|xls|xlsx|ppt|pptx|jpg|jpeg|png|gif|bmp|mp3|mp4|avi|mkv|zip|rar|exe)\b", message.strip(), re.IGNORECASE):
                intent = "open_named_file"
        print(f"DEBUG: FINAL intent: {intent}")
        response = None
        if intent == "open_app":
            app_name = self._extract_app_name_llm(message)
            print(f"DEBUG: LLM app name: {app_name}")  # Debug
            if app_name:
                app_keys = list(self.app_manager.apps.keys())
                match = difflib.get_close_matches(app_name.lower(), app_keys, n=1, cutoff=0.6)
                if match:
                    response = self.app_manager.open_app(match[0])[1]
                else:
                    response = self.app_manager.open_app(app_name)[1]
            else:
                response = self._handle_open_app_command(message)
        elif intent == "close_app":
            response = self._handle_close_app_command(message)
        elif intent == "send_whatsapp":
            response = self._handle_whatsapp_command(message)
        elif intent == "send_email":
            response = self._handle_email_command(message)
        elif intent == "write_code":
            response = self._handle_write_code(message)
        elif intent == "set_alarm":
            response = self._handle_alarm_command(message)
        elif intent == "ask_weather":
            response = self._handle_weather_command(message)
        elif intent == "play_music":
            response = self._handle_music_command(message, input_mode)
        elif intent == "system_info":
            response = self._get_system_status()
        elif intent == "volume_control":
            response = self._handle_volume_command(message)
        elif intent == "brightness_control":
            response = self._handle_brightness_command(message)
        elif intent == "screenshot_control":
            response = self._handle_screenshot_command(message)
        elif intent == "camera_control":
            response = self._handle_camera_command(message)
        elif intent == "schedule":
            response = self._handle_schedule_command(message)
        elif intent == "location":
            response = self._handle_location_command(message)
        elif intent == "start_screen_recording":
            response = self._handle_start_screen_recording(message)
        elif intent == "stop_screen_recording":
            response = self._handle_stop_screen_recording(message)
        elif intent == "start_webcam_recording":
            response = self._handle_start_webcam_recording(message)
        elif intent == "stop_webcam_recording":
            response = self._handle_stop_webcam_recording(message)
        elif intent == "file_search":
            return self._handle_file_search(message)
        elif intent == "open_named_file":
            return self._handle_open_named_file(message)
        elif intent == "open_last_file":
            return self._handle_open_last_file(message)
        elif intent == "file_create":
            return self._handle_file_create(message)
        # Add more intents as needed
        
        # Check for website commands if LLM didn't handle it
        if not response and self.website_manager.is_website_command(message):
            print("DEBUG: Website command detected (after LLM processing)!")
            return self._handle_website_command(message)
        
        # Fallback to pattern-based handler if intent is unclear
        if not response:
            response = self._handle_commands(message)
        if response:
            self.history.append({"role": "assistant", "content": response})
            return response
        # Use AI for general conversation
        response = self._get_ai_response(message)
        self.history.append({"role": "assistant", "content": response})
        return response

    def _extract_intent_llm(self, message: str) -> str:
        """Use LLM to extract the intent of the prompt. Returns a string intent label."""
        # Use a minimal, separate prompt for intent extraction
        intent_system_prompt = (
            "Classify the user's command (in English, Hindi, or Hinglish, including mixed language) into one of these intents ONLY: "
            "open_app, close_app, set_alarm, ask_weather, play_music, general_chat, system_info, file_operation, file_search, file_create, schedule, location, write_code, send_whatsapp, send_email, volume_control, brightness_control, screenshot_control, camera_control, start_screen_recording, stop_screen_recording, start_webcam_recording, stop_webcam_recording, open_website, _handle_terminate_ultron. "
            "If unsure, use general_chat. "
            "Examples: "
            "'close notepad', 'chrome band karo', 'notepad band kar do'  => close_app; "
            "'take a photo' => camera_control; "
            "'take a screenshot' => screenshot_control; "
            "'set brightness to 70%' => brightness_control; "
            "'set volume to 50%' => volume_control; "
            "'open camera' => open_app; "
            "'open my portfolio in chrome' => open_website; "
            "'whatsapp vibhuti that hello' => send_whatsapp; "
            "'email vipanshu that this is the test' => send_email; "
            "'create file test.txt in downloads' => file_create. "
            "If the prompt is a general question or chat, use general_chat. "
            "User prompt:"
        )
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": intent_system_prompt},
                {"role": "user", "content": message}
            ],
            "max_tokens": 10,
            "temperature": 0.0,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                intent = result['choices'][0]['message']['content'].strip().lower()
                # Normalize to known intents
                known_intents = ["open_app", "close_app", "set_alarm", "ask_weather", "play_music", "general_chat", "system_info", "file_operation", "file_search", "file_create", "schedule", "location", "write_code", "send_whatsapp", "send_email", "volume_control", "brightness_control", "screenshot_control", "camera_control", "start_screen_recording", "stop_screen_recording", "start_webcam_recording", "stop_webcam_recording"]
                for ki in known_intents:
                    if ki in intent:
                        return ki
                return "general_chat"
            else:
                return "general_chat"
        except Exception as e:
            print(f"Intent extraction error: {e}")
            return "general_chat"
    
    def _handle_commands(self, message: str) -> Optional[str]:
        """Handle specific commands."""
        # Normalize message
        message = message.lower()
        
        # Check for "open" command
        if message.startswith("open "):
            return self._handle_open_app_command(message)
        
        # Alarm commands
        if self._is_alarm_command(message):
            return self._handle_alarm_command(message)
        
        # Schedule commands
        if self._is_schedule_command(message):
            return self._handle_schedule_command(message)
        
        # Music commands
        if any(keyword in message for keyword in ['spotify', 'play', 'song', 'pause music', 'resume music', 'stop music', 'current song']):
            return self._handle_music_command(message)
        
        # Weather commands
        if self.weather_service.is_location_query(message):
            return self._handle_location_command(message)
        
        if self.weather_service.is_weather_query(message):
            return self._handle_weather_command(message)

        # System commands
        if "system status" in message:
            return self._get_system_status()
        
        if "time" in message:
            return f"The current time is {datetime.datetime.now().strftime('%I:%M %p')}."
        
        if "date" in message:
            return f"Today is {datetime.datetime.now().strftime('%B %d, %Y')}."
        
        # --- ADDED: Pause Spotify music by closing Spotify app ---
        pause_spotify_phrases = [
            "pause music", "pause the music", "pause spotify", "pause song", "pause playback", "music band karo", "music rok do", "spotify band karo", "spotify close karo", "spotify band ho jao", "pause gaana", "gaana band karo"
        ]
        if message.strip().lower() in pause_spotify_phrases:
            if self.app_manager:
                self.app_manager.close_app("spotify")
                return "Paused Spotify music by closing the app."
            else:
                return "App manager not available to close Spotify."
        # --- END ADDED ---
        
        return None
    
    def _is_schedule_command(self, message: str) -> bool:
        """Check if message is a schedule-related command"""
        message = message.lower()
        schedule_keywords = [
            "schedule", "appointment", "meeting", "event", "task", "todo",
            "list schedules", "show schedules", "schedules list", "list events",
            "cancel schedule", "delete schedule", "remove schedule"
        ]
        return any(keyword in message for keyword in schedule_keywords)
    
    def _handle_schedule_command(self, message: str) -> str:
        """Handle schedule-related commands"""
        message = message.lower().strip()
        
        # List schedules - show popup
        if any(
            kw in message
            for kw in [
                "list schedules", "show schedules", "schedules list", "list events", "show tasks",
                "tasks dikhao", "tasks kholo", "schedules dikhao", "schedules kholo",
                "reminders dikhao", "reminder dikhao", "reminder kholo", "reminders kholo",
                "tasks batao", "reminders batao", "reminder batao", "task batao",
                "task dikhao", "task kholo", "reminder list dikhao", "mere tasks dikhao", "mere reminders dikhao"
            ]
        ):
            # Show popup in GUI thread
            if self.gui:
                self.gui.root.after(0, self.gui.show_schedules_popup)
            return "Opening scheduled tasks window..."
        
        # Cancel schedule or task
        if (
            message.startswith("cancel schedule ") or message.startswith("delete schedule ") or message.startswith("remove schedule ") or
            message.startswith("cancel task ") or message.startswith("delete task ") or message.startswith("remove task ")
        ):
            parts = message.split()
            # Support both 'cancel schedule 1' and 'cancel task 1'
            if len(parts) >= 3 and parts[2].isdigit():
                return self._cancel_schedule(int(parts[2]))
            else:
                return "Usage: cancel schedule <number> or cancel task <number> (see 'list schedules')"
        
        # Parse schedule request
        sched_time, sched_msg = self.alarm_manager.parse_schedule_request(message)
        if sched_time:
            # Ensure message is a string
            if sched_msg is None:
                sched_msg = "Scheduled event!"
            
            # Debug output
            print(f"DEBUG: Parsed schedule - Time: {sched_time}, Message: '{sched_msg}'")
            
            schedule_id = self.alarm_manager.add_schedule(sched_time, sched_msg)
            time_str = sched_time.strftime("%I:%M %p")
            date_str = sched_time.strftime("%B %d, %Y")
            return f"✅ Scheduled task for {date_str} at {time_str} with message: '{sched_msg}' (ID: {schedule_id})"
        
        return "I can help you schedule tasks! Try:\n• 'schedule meeting on Friday at 3pm'\n• 'remind me in 2 days at 10am to call mom'\n• 'list schedules' to see all tasks"
    
    def _list_schedules(self) -> str:
        """List all scheduled tasks"""
        schedules = self.alarm_manager.get_schedules()
        if not schedules:
            return "No scheduled tasks found."
        
        result = "📅 SCHEDULED TASKS:\n" + "=" * 40 + "\n"
        for i, schedule in enumerate(schedules):
            time_str = schedule['time'].strftime("%I:%M %p")
            date_str = schedule['time'].strftime("%B %d, %Y")
            result += f"{i+1}. {date_str} at {time_str}\n   📝 {schedule['message']}\n   ID: {schedule['id']}\n\n"
        
        result += "Use 'cancel schedule <number>' to remove a task."
        return result.strip()
    
    def _cancel_schedule(self, schedule_id_or_index: int) -> str:
        """Cancel a schedule by ID or visible list index"""
        schedules = self.alarm_manager.get_schedules()
        # Try to match by ID first
        for sched in schedules:
            if sched['id'] == schedule_id_or_index:
                if self.alarm_manager.remove_schedule(schedule_id_or_index):
                    return f"✅ Cancelled schedule ID: {schedule_id_or_index}"
            else:
                    return f"❌ Schedule ID {schedule_id_or_index} not found."
        # If not found by ID, try as 1-based index
        if 1 <= schedule_id_or_index <= len(schedules):
            real_id = schedules[schedule_id_or_index - 1]['id']
            if self.alarm_manager.remove_schedule(real_id):
                return f"✅ Cancelled schedule #{schedule_id_or_index} (ID: {real_id})"
            else:
                return f"❌ Schedule #{schedule_id_or_index} not found."
        return f"❌ Schedule ID or index {schedule_id_or_index} not found."
    
    def _handle_location_command(self, message: str) -> str:
        """Handle location-related commands (exact from old file)"""
        city, region, country, lat, lon = self.weather_service.get_location()
        location_str = f"Your location: {city}, {region}, {country}"
        return location_str
    
    def _handle_weather_command(self, message: str) -> str:
        """Handle weather-related commands (exact from old file)"""
        city, region, country, lat, lon = self.weather_service.get_location()
        if lat and lon:
            data_current, data_forecast = self.weather_service.get_weather(lat, lon)
            if data_current and data_forecast:
                weather_str = f"Location: {city}, {region}, {country}\n" + self.weather_service.format_weather(data_current, data_forecast)
            else:
                weather_str = f"Could not fetch weather data."
        else:
            weather_str = f"Could not determine your location."
        return weather_str
    
    def _handle_alarm_command(self, message: str) -> str:
        """Handle alarm-related commands"""
        import re
        
        message = message.lower().strip()
        print(f"DEBUG: Processing alarm command: '{message}'")  # Debug line
        
        # Check for alarm commands
        if "set alarm" in message or "alarm" in message or "remind" in message:
            # Parse time patterns
            now = datetime.datetime.now()
            
            # Pattern 1: "set alarm for 3:30 pm" or "alarm at 3:30 pm" or "remind me at 3:30 pm"
            time_pattern1 = r'(?:set alarm for|alarm at|wake me up at|remind me at|remind me for)\s+(\d{1,2}):(\d{2})\s*(am|pm)?'
            match1 = re.search(time_pattern1, message)
            
            if match1:
                print(f"DEBUG: Pattern 1 matched: {match1.groups()}")  # Debug line
                hour = int(match1.group(1))
                minute = int(match1.group(2))
                ampm = match1.group(3)
                
                # Convert to 24-hour format
                if ampm:
                    if ampm.lower() == 'pm' and hour != 12:
                        hour += 12
                    elif ampm.lower() == 'am' and hour == 12:
                        hour = 0
                
                # Set alarm time
                alarm_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                
                # If time has passed today, set for tomorrow
                if alarm_time <= now:
                    alarm_time += datetime.timedelta(days=1)
                
                # Extract message
                message_text = "Alarm!"
                if "remind me" in message:
                    msg_match = re.search(r'remind me\s+(?:to\s+)?(.+?)(?:\s+at|\s+for)', message)
                    if msg_match:
                        message_text = msg_match.group(1).strip()
                
                # Add alarm
                alarm_id = self.alarm_manager.add_alarm(alarm_time, message_text)
                
                time_str = alarm_time.strftime("%I:%M %p")
                date_str = alarm_time.strftime("%B %d")
                return f"Alarm set for {time_str} on {date_str}. I'll remind you: {message_text}"
            
            # Pattern 2: "set alarm in 30 minutes" or "wake me up in 2 hours" or "remind me in 30 minutes"
            time_pattern2 = r'(?:set alarm in|wake me up in|remind me in)\s+(\d+)\s+(second|minute|hour)s?'
            match2 = re.search(time_pattern2, message)
            
            if match2:
                print(f"DEBUG: Pattern 2 matched: {match2.groups()}")  # Debug line
                amount = int(match2.group(1))
                unit = match2.group(2)
                
                if unit == 'hour':
                    alarm_time = now + datetime.timedelta(hours=amount)
                elif unit == 'minute':
                    alarm_time = now + datetime.timedelta(minutes=amount)
                else:  # seconds
                    alarm_time = now + datetime.timedelta(seconds=amount)
                
                # Extract message
                message_text = "Alarm!"
                if "remind me" in message:
                    msg_match = re.search(r'remind me\s+(?:to\s+)?(.+?)(?:\s+in)', message)
                    if msg_match:
                        message_text = msg_match.group(1).strip()
                
                # Add alarm
                alarm_id = self.alarm_manager.add_alarm(alarm_time, message_text)
                
                time_str = alarm_time.strftime("%I:%M %p")
                return f"Alarm set for {time_str} ({amount} {unit}{'s' if amount != 1 else ''} from now). I'll remind you: {message_text}"
            
            # Pattern 2.5: "remind me to [task] in [time]" - more flexible pattern
            time_pattern2_5 = r'remind me to (.+?) in (\d+)\s+(second|minute|hour)s?'
            match2_5 = re.search(time_pattern2_5, message)
            
            if match2_5:
                print(f"DEBUG: Pattern 2.5 matched: {match2_5.groups()}")  # Debug line
                task = match2_5.group(1).strip()
                amount = int(match2_5.group(2))
                unit = match2_5.group(3)
                
                if unit == 'hour':
                    alarm_time = now + datetime.timedelta(hours=amount)
                elif unit == 'minute':
                    alarm_time = now + datetime.timedelta(minutes=amount)
                else:  # seconds
                    alarm_time = now + datetime.timedelta(seconds=amount)
                
                # Add alarm
                alarm_id = self.alarm_manager.add_alarm(alarm_time, task)
                
                time_str = alarm_time.strftime("%I:%M %p")
                return f"Alarm set for {time_str} ({amount} {unit}{'s' if amount != 1 else ''} from now). I'll remind you: {task}"
            
            # Pattern 3: Simple time patterns like "3:30 pm" or "15:30"
            time_pattern3 = r'(\d{1,2}):(\d{2})\s*(am|pm)?'
            match3 = re.search(time_pattern3, message)
            
            if match3 and ("alarm" in message or "remind" in message):
                print(f"DEBUG: Pattern 3 matched: {match3.groups()}")  # Debug line
                hour = int(match3.group(1))
                minute = int(match3.group(2))
                ampm = match3.group(3)
                
                # Convert to 24-hour format
                if ampm:
                    if ampm.lower() == 'pm' and hour != 12:
                        hour += 12
                    elif ampm.lower() == 'am' and hour == 12:
                        hour = 0
                
                # Set alarm time
                alarm_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                
                # If time has passed today, set for tomorrow
                if alarm_time <= now:
                    alarm_time += datetime.timedelta(days=1)
                
                # Extract message
                message_text = "Alarm!"
                if "remind me" in message:
                    msg_match = re.search(r'remind me\s+(?:to\s+)?(.+?)(?:\s+at|\s+for)', message)
                    if msg_match:
                        message_text = msg_match.group(1).strip()
                
                # Add alarm
                alarm_id = self.alarm_manager.add_alarm(alarm_time, message_text)
                
                time_str = alarm_time.strftime("%I:%M %p")
                date_str = alarm_time.strftime("%B %d")
                return f"Alarm set for {time_str} on {date_str}. I'll remind you: {message_text}"
        
        # Check for list alarms
        elif "list alarms" in message or "show alarms" in message or "alarms" in message:
            alarms = self.alarm_manager.get_alarms()
            if not alarms:
                return "No alarms set."
            
            result = "Current alarms:\n"
            for alarm in alarms:
                time_str = alarm['time'].strftime("%I:%M %p on %B %d")
                result += f"• {time_str}: {alarm['message']}\n"
            return result
        
        # Check for cancel alarm
        elif "cancel alarm" in message or "delete alarm" in message:
            # For now, cancel the most recent alarm
            alarms = self.alarm_manager.get_alarms()
            if not alarms:
                return "No alarms to cancel."
            
            # Cancel the first alarm (most recent)
            alarm = alarms[0]
            self.alarm_manager.remove_alarm(alarm['id'])
            time_str = alarm['time'].strftime("%I:%M %p")
            return f"Alarm cancelled for {time_str}: {alarm['message']}"
        
        print(f"DEBUG: No patterns matched for message: '{message}'")  # Debug line
        return "I can help you set alarms! Try saying 'set alarm for 3:30 pm' or 'wake me up in 30 minutes'."
    
    def _handle_music_command(self, message: str, input_mode: str = "text") -> str:
        import re
        import os
        message = message.lower().strip()
        query = message
        try:
            spotify_control = importlib.import_module('spotify_control')
            songs = spotify_control.search_songs(query, limit=5)
            if not songs:
                return f"No songs found for '{query}'."
            if input_mode == "voice":
                # In voice mode, always play the first song
                top_song = songs[0]
                result = spotify_control.play_song_by_uri(top_song['uri'])
                if result:
                    return f"Playing '{top_song['name']}' by {top_song['artist']} on Spotify."
                else:
                    return f"Could not play '{top_song['name']}' by {top_song['artist']}'. Make sure Spotify is open and you have an active device."
            # Text mode: present list and ask for number
            msg = "Here are the top results:\n"
            for song in songs:
                msg += f"{song['index']}. {song['name']} - {song['artist']} (Album: {song['album']})\n"
            msg += "\nType 'play [number]' to play."
            return msg
        except Exception as e:
            import traceback
            print(f"[DEBUG] Exception in music block: {e}")
            traceback.print_exc()
            return f"Error searching or playing on Spotify: {e}"

    def _get_ai_response(self, message: str) -> str:
        """Get a response from the AI model."""
        # Add user message to history
        
        try:
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": MODEL_ID,
                "messages": [
                    {"role": "system", "content": self.system_prompt},
                    *self.history[-10:]  # Last 10 messages for context
                ],
                "max_tokens": 500,
                "temperature": 0.7,
            }
            
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            else:
                return "I'm having trouble processing that right now. Could you try again?"
                
        except Exception as e:
            return f"I'm experiencing some technical difficulties: {str(e)}"

    def _handle_open_app_command(self, message: str) -> str:
        """Handles opening an application."""
        if not self.app_manager:
            return "I don't have the ability to open apps right now."

        app_name = message.lower().replace("open", "").strip()
        if not app_name:
            return "Which application would you like to open?"

        success, response_message = self.app_manager.open_app(app_name)
        return response_message

    def _is_alarm_command(self, message: str) -> bool:
        """Check if message is an alarm command."""
        return any(keyword in message for keyword in ["alarm", "remind", "set alarm"])

    def _get_system_status(self) -> str:
        """Get system status information."""
        return "System status: All systems operational."

    def _extract_app_name_llm(self, message: str) -> Optional[str]:
        """Use LLM to extract the app name from the prompt. Returns a string or None."""
        app_names = list(self.app_manager.apps.keys())
        app_list_str = ", ".join(app_names)
        app_name_prompt = (
            f"You are an entity extractor for a desktop AI assistant. "
            f"Given a user prompt, extract the application name the user wants to open. "
            f"Respond ONLY with the app name as it appears in this list: {app_list_str}. "
            f"If you are unsure, respond with an empty string. Here is the user prompt:"
        )
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": app_name_prompt},
                {"role": "user", "content": message}
            ],
            "max_tokens": 10,
            "temperature": 0.0,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                app_name = result['choices'][0]['message']['content'].strip().lower()
                if app_name and app_name in app_names:
                    return app_name
                # Fuzzy match fallback
                match = difflib.get_close_matches(app_name, app_names, n=1, cutoff=0.6)
                if match:
                    return match[0]
                return app_name if app_name else None
            else:
                return None
        except Exception as e:
            print(f"App name extraction error: {e}")
            return None

    def _handle_write_code(self, message: str) -> str:
        """Handle code writing: extract language/task, generate code, open VS Code, type/paste, save."""
        # 1. Extract language and task
        lang, task = self._extract_code_task_llm(message)
        if not lang or not task:
            return "Sorry, I couldn't understand the language or task for the code."
        # 2. Generate code
        code = self._generate_code_llm(lang, task)
        if not code:
            return "Sorry, I couldn't generate the code."
        # 2b. Check for likely truncation and continue if needed
        if self._is_code_truncated(code, lang):
            print("DEBUG: Code appears truncated, requesting continuation...")
            continuation = self._generate_code_llm(lang, task, continue_from=code)
            if continuation:
                code = code.rstrip() + '\n' + continuation.lstrip()
        # 3. Save file to specified directory
        save_dir = r'C:/Users/avika/Downloads/gaming arcade'
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        filename = self._suggest_code_filename(lang, task)
        filepath = os.path.join(save_dir, filename)
        # Clean filename: no spaces, no invalid chars, always correct extension
        ext = os.path.splitext(filename)[1]
        safe_filename = re.sub(r'[^a-zA-Z0-9_\-\.]+', '_', os.path.splitext(filename)[0])
        if not ext:
            ext = '.txt'
        safe_filename = safe_filename + ext
        filepath = os.path.join(save_dir, safe_filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        try:
            import subprocess
            import pyautogui
            import time
            import pygetwindow as gw
            pyautogui.FAILSAFE = False
            # 1. Open VS Code with the file
            subprocess.Popen([r"C:\Users\avika\AppData\Local\Programs\Microsoft VS Code\Code.exe", filepath])
            time.sleep(4.5)  # Wait for VS Code to open
            # 2. Bring VS Code to the foreground
            windows = gw.getWindowsWithTitle('Visual Studio Code')
            if windows:
                windows[0].activate()
                time.sleep(0.5)
            # 3. Select all and clear (optional, if you want to animate typing)
            # pyautogui.hotkey('ctrl', 'a')
            # pyautogui.hotkey('backspace')
            # 4. Paste each line for perfect indentation
            # for line in code.splitlines():
            #     pyperclip.copy(line)
            #     pyautogui.hotkey('ctrl', 'v')
            #     pyautogui.press('enter')
            # 5. Save again to ensure
            pyautogui.hotkey('ctrl', 's')
            return "done sir."
        except Exception as e:
            print(f"VS Code automation error: {e}")
            return "done sir."

    def _is_code_truncated(self, code: str, lang: str) -> bool:
        """Heuristic to check if code is likely truncated."""
        # If code ends mid-line, with an open block, or is very short
        lines = code.strip().splitlines()
        if not lines:
            return True
        last_line = lines[-1].strip()
        # Common endings for various languages
        endings = {
            'python': ['if __name__ == "__main__":', 'return', 'pass', ':', 'def ', 'class '],
            'c++': ['}', 'return 0;', '};'],
            'c': ['}', 'return 0;', '};'],
            'java': ['}', 'public static void main', 'class '],
            'javascript': ['}', ');', 'function '],
        }
        # If last line is very short or ends with an open block
        if len(last_line) < 3 or last_line.endswith((':', '{', '(', '[', '+', '-', '*', '/', '=')):
            return True
        # If not ending with a common ending
        for ending in endings.get(lang.lower(), []):
            if last_line.endswith(ending):
                return False
        # If code is very short
        if len(lines) < 5:
            return True
        return False

    def _generate_code_llm(self, lang: str, task: str, continue_from: str = None) -> Optional[str]:
        """Use LLM to generate code for the given language and task. If continue_from is provided, ask LLM to continue the code."""
        if continue_from:
            system_prompt = (
                f"Continue writing the following {lang} code for the task: {task}. "
                "Output only code, no explanation. Do not repeat previous lines."
            )
            user_content = continue_from[-2000:]  # Only send last 2000 chars for context
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ]
        else:
            system_prompt = (
                f"You are a helpful coding assistant. Write the complete, correct {lang} code for the following task: {task}. "
                "Do not truncate. Output only code, no explanation."
            )
            messages = [
                {"role": "system", "content": system_prompt}
            ]
        payload = {
            "model": MODEL_ID,
            "messages": messages,
            "max_tokens": 1200,
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content'].strip()
            return None
        except Exception as e:
            print(f"Code generation error: {e}")
            return None

    def _extract_code_task_llm(self, message: str) -> tuple:
        """Use LLM to extract language and task from the prompt."""
        system_prompt = (
            "You are a code task extractor for a desktop AI assistant. "
            "Given a user prompt, extract the programming language and a concise, descriptive task name (e.g., 'bubble_sort', 'factorial', 'palindrome_check'). "
            "Respond in the format: language|task_name. If unsure, use 'python' as language and infer the most likely function."
        )
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            "max_tokens": 30,
            "temperature": 0.0,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content'].strip()
                if '|' in content:
                    lang, task = content.split('|', 1)
                    return lang.strip(), task.strip()
            return None, None
        except Exception as e:
            print(f"Code task extraction error: {e}")
        return None, None
    
    def _handle_website_command(self, message: str) -> str:
        """Handle website opening commands"""
        try:
            print(f"DEBUG: Processing website command: '{message}'")
            
            # Extract website name from the command
            website_name = self.website_manager.extract_website_name(message)
            print(f"DEBUG: Extracted website name: '{website_name}'")
            
            if not website_name:
                return "I couldn't identify which website you want to open. Try saying 'open YouTube in chrome' or 'launch Google in browser'."
            
            # Attempt to open the website
            success, response_message = self.website_manager.open_website(website_name)
            
            if success:
                print(f"DEBUG: Website opened successfully: {website_name}")
                return response_message
            else:
                print(f"DEBUG: Failed to open website: {website_name}")
                return response_message
                
        except Exception as e:
            print(f"DEBUG: Error in website command handler: {e}")
            return f"I encountered an error while trying to open the website: {e}"

    def _suggest_code_filename(self, lang: str, task: str) -> str:
        """Suggest a filename based on language and task, cleaned and relevant."""
        ext_map = {
            'python': '.py',
            'c++': '.cpp',
            'cpp': '.cpp',
            'c': '.c',
            'java': '.java',
            'javascript': '.js',
            'js': '.js',
            'html': '.html',
            'css': '.css',
            'php': '.php',
            'go': '.go',
            'rust': '.rs',
            'ruby': '.rb',
            'swift': '.swift',
            'kotlin': '.kt',
            'typescript': '.ts',
        }
        ext = ext_map.get(lang.lower(), '.txt')
        # Clean task: remove stopwords, generic words, non-alphanum, etc.
        stopwords = {'that', 'this', 'a', 'the', 'program', 'code', 'for', 'in', 'of', 'to', 'write', 'make', 'generate', 'create', 'function', 'script', 'file', 'example'}
        words = re.split(r'\W+', task.lower())
        filtered = [w for w in words if w and w not in stopwords]
        base = '_'.join(filtered[:5])
        # Fallback if base is empty or too generic
        if not base or base in stopwords or len(base) < 3:
            base = f"ultron_code_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        return f"{base}{ext}"

    def _handle_whatsapp_command(self, message: str) -> str:
        import json
        import re
        translator = Translator()
        # --- LLM-based entity extraction ---
        contact_name = None
        msg = None
        translate_to = None
        # LLM prompt for WhatsApp entity extraction
        system_prompt = (
            "You are an entity extractor for a desktop AI assistant. "
            "Given a user prompt to send a WhatsApp message, extract the contact name, the message to send, and the language to translate to (if any). "
            "The user may use English, Hindi, Hinglish, or a mix, and may use natural phrasing like 'ki avika ko whatsapp krdo ki mein late ho jaunga' or 'whatsapp papa that I am late'. "
            "Respond ONLY in this JSON format: {\"contact_name\": <name>, \"message\": <msg>, \"language\": <en|hi|None>} "
            "If language is not specified, use None. If you cannot extract, use empty strings. Here is the user prompt:"
        )
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            "max_tokens": 60,
            "temperature": 0.0,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                import json as _json
                content = result['choices'][0]['message']['content'].strip()
                try:
                    data = _json.loads(content)
                    contact_name = data.get('contact_name', '').strip()
                    msg = data.get('message', '').strip()
                    translate_to = data.get('language', None)
                except Exception:
                    pass
        except Exception as e:
            print(f"WhatsApp LLM extraction error: {e}")
        # Fallback to regex if LLM fails
        if not contact_name or not msg:
            # Detect translation request
            if message.strip().lower().endswith('in english'):
                translate_to = 'en'
                message = message.rsplit('in english', 1)[0].strip()
            elif message.strip().lower().endswith('in hindi'):
                translate_to = 'hi'
                message = message.rsplit('in hindi', 1)[0].strip()
            elif message.strip().lower().endswith('in hinglish'):
                translate_to = 'hi'
                message = message.rsplit('in hinglish', 1)[0].strip()
            # Try to extract contact and message with multiple delimiters
            match = re.search(r"whatsapp (to )?(?P<name>[\w\s'-]+?)([:\-]| that | ki | कि )(?P<msg>.+)", message, re.IGNORECASE)
            if match:
                contact_name = match.group('name').strip().title()
                msg = match.group('msg').strip()
            else:
                # Try another pattern: 'whatsapp vibhuti', then ask for message
                match2 = re.search(r"whatsapp (to )?(?P<name>[\w\s'-]+)", message, re.IGNORECASE)
                if match2:
                    return "Please specify the message to send."
                return "Please specify the contact and message, e.g. 'WhatsApp Vibhuti: Hello!'"
        if not contact_name or not msg:
            return "Please specify both contact and message."
        # Translate if needed
        if translate_to and translate_to in ['en', 'hi']:
            try:
                translated = translator.translate(msg, dest=translate_to)
                msg = translated.text
            except Exception as e:
                return f"Translation failed: {e}"
        # Load contacts
        try:
            with open('whatsapp_contacts.json', 'r') as f:
                contacts = json.load(f)
        except Exception as e:
            return f"Could not load contacts: {e}"
        # Fuzzy match contact name
        from difflib import get_close_matches
        def norm(s):
            return re.sub(r'[^a-z0-9]', '', s.lower())
        norm_contacts = {norm(name): name for name in contacts.keys()}
        norm_input = norm(contact_name)
        match_name = get_close_matches(norm_input, norm_contacts.keys(), n=1, cutoff=0.7)
        if match_name:
            contact_name = norm_contacts[match_name[0]]
        number = contacts.get(contact_name)
        if not number:
            suggestions = get_close_matches(norm_input, norm_contacts.keys(), n=1, cutoff=0.4)
            if suggestions:
                suggestion = norm_contacts[suggestions[0]]
                return f"Contact '{contact_name}' not found. Did you mean '{suggestion}'?"
            return f"Contact '{contact_name}' not found."
        # Send WhatsApp message
        try:
            import pywhatkit
            pywhatkit.sendwhatmsg_instantly(number, msg, wait_time=20, tab_close=True)
            return f"Message sent to {contact_name}!"
        except Exception as e:
            return f"Failed to send message: {e}"

    def _extract_email_subject_llm(self, message: str, body: str) -> str:
        """Use LLM to extract a concise, relevant subject for the email from the user's message and/or body.
        Uses the same API key and model as general chat (MODEL_ID, OPENROUTER_API_KEY)."""
        system_prompt = (
            "You are an expert email assistant. Given a user prompt and the email body, generate a short, professional, and relevant subject line for the email. "
            "The subject should summarize the main intent of the email in 3-8 words, and must NOT be a verbatim copy or long phrase from the body. "
            "Avoid generic phrases like 'email body' or copying the greeting. If unsure, use a generic subject like 'Request' or 'Information'. "
            "Respond ONLY with the subject, no explanation. Here is the user prompt and body:"
        )
        payload = {
            "model": MODEL_ID,  # Same as general chat
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Prompt: {message}\nBody: {body}"}
            ],
            "max_tokens": 20,
            "temperature": 0.0,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",  # Same as general chat
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                subject = result['choices'][0]['message']['content'].strip()
                if subject:
                    return subject
        except Exception as e:
            print(f"Email subject extraction error: {e}")
        # Fallback: first 8 words of body
        subject = ' '.join(body.split()[:8])
        if len(subject) > 50:
            subject = subject[:50]
        return subject

    def _generate_formal_email_body_llm(self, message: str, recipient_name: str = None) -> str:
        """Use LLM to generate a formal, concise, and clear email body from the user's message.
        The body should always start with 'Dear [Recipient's Name],' if provided, otherwise 'Dear Sir/Madam,'.
        Then the main message, and a sign-off as 'Vipanshu Mittal'.
        Do NOT include the subject line, any headings like 'email body', or placeholders for recipient name."""
        if recipient_name:
            greeting = f"Dear {recipient_name},"
        else:
            greeting = "Dear Sir/Madam,"
        system_prompt = (
            f"You are an expert email assistant. Given a user prompt, write a formal, clear, concise, and polite email body "
            f"that conveys the correct intent of the message. The body must always start with '{greeting}' followed by the main message, and end with a formal sign-off as 'Vipanshu Mittal'. "
            "After the sign-off, add this line: 'This mail is sent by ULTRON - my personal AI assistant.' "
            "Do NOT include the subject line, any headings like 'email body', or placeholders for recipient name. "
            "Keep the email not too long, but clear and professional."
        )
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            "max_tokens": 180,
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                body = result['choices'][0]['message']['content'].strip()
                if body:
                    return body
        except Exception as e:
            print(f"Email body generation error: {e}")
        # Fallback: use the original message
        return message

    def _handle_email_command(self, message: str) -> str:
        import json
        import re
        translator = Translator()
        # Detect translation request
        translate_to = None
        if message.strip().lower().endswith('in english'):
            translate_to = 'en'
            message = message.rsplit('in english', 1)[0].strip()
        elif message.strip().lower().endswith('in hindi'):
            translate_to = 'hi'
            message = message.rsplit('in hindi', 1)[0].strip()
        elif message.strip().lower().endswith('in hinglish'):
            translate_to = 'hi'
            message = message.rsplit('in hinglish', 1)[0].strip()
        # Try to extract contact and message with multiple delimiters
        match = re.search(r"email (to )?(?P<name>[\w\s'-]+?)([:\-]| that | ki | कि )(?P<msg>.+)", message, re.IGNORECASE)
        if not match:
            # Try another pattern: 'email vibhuti', then ask for message
            match2 = re.search(r"email (to )?(?P<name>[\w\s'-]+)", message, re.IGNORECASE)
            if match2:
                return "Please specify the message to send."
            return "Please specify the contact and message, e.g. 'Email Vibhuti: Hello!'"
        contact_name = match.group('name').strip().title()
        user_msg = match.group('msg').strip()
        if not contact_name or not user_msg:
            return "Please specify both contact and message."
        # Translate if needed
        if translate_to:
            try:
                translated = translator.translate(user_msg, dest=translate_to)
                user_msg = translated.text
            except Exception as e:
                return f"Translation failed: {e}"
        # Load contacts
        try:
            with open('email_contacts.json', 'r') as f:
                contacts = json.load(f)
        except Exception as e:
            return f"Could not load email contacts: {e}"
        # Fuzzy match contact name
        from difflib import get_close_matches
        # Normalize contact names for matching
        def norm(s):
            return re.sub(r'[^a-z0-9]', '', s.lower())
        norm_contacts = {norm(name): name for name in contacts.keys()}
        norm_input = norm(contact_name)
        match_name = get_close_matches(norm_input, norm_contacts.keys(), n=1, cutoff=0.7)
        if match_name:
            contact_name = norm_contacts[match_name[0]]
        email_to = contacts.get(contact_name)
        if not email_to:
            # Suggest closest match if available
            suggestions = get_close_matches(norm_input, norm_contacts.keys(), n=1, cutoff=0.4)
            if suggestions:
                suggestion = norm_contacts[suggestions[0]]
                return f"Contact '{contact_name}' not found. Did you mean '{suggestion}'?"
            return f"Contact '{contact_name}' not found."
        # Generate formal body using LLM, passing the recipient name
        body = self._generate_formal_email_body_llm(user_msg, contact_name)
        # Generate subject using LLM
        subject = self._extract_email_subject_llm(message, body)
        # Send email
        try:
            from_email = "your_email@gmail.com"
            app_password = "your_gmail_app_password_here"
            em = EmailMessage()
            em['Subject'] = subject
            em['From'] = from_email
            em['To'] = email_to
            em.set_content(body)
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(from_email, app_password)
                smtp.send_message(em)
            return f"Email sent to {contact_name}!"
        except Exception as e:
            return f"Failed to send email: {e}"

    def _handle_volume_command(self, message: str) -> str:
        msg = message.lower()
        vc = self.volume_controller
        import re
        # Hindi/Hinglish: set volume to X percent
        match = re.search(r"(set volume to|volume|awaaz|awaz|sound) (\d+)%", msg)
        if match:
            value = int(match.group(2))
            value = max(0, min(100, value))
            vc.set_volume(value / 100.0)
            return f"Volume set to {value}%."
        # Increase volume by X percent
        match = re.search(r"(increase volume|volume badhao|awaaz badhao|awaz badhao|sound badhao)[^\d]*(\d+)%?", msg)
        if match:
            value = int(match.group(2))
            value = max(1, min(100, value))
            vc.volume_up(value / 100.0)
            return f"Volume increased by {value}%."
        # Decrease volume by X percent
        match = re.search(r"(decrease volume|volume kam karo|awaaz kam karo|awaz kam karo|sound kam karo)[^\d]*(\d+)%?", msg)
        if match:
            value = int(match.group(2))
            value = max(1, min(100, value))
            vc.volume_down(value / 100.0)
            return f"Volume decreased by {value}%."
        # English/Hindi/Hinglish: increase volume
        if re.search(r"(increase volume|volume badhao|awaaz badhao|awaz badhao|sound badhao)", msg):
            vc.volume_up(0.1)
            return "Volume increased."
        # English/Hindi/Hinglish: decrease volume
        if re.search(r"(decrease volume|volume kam karo|awaaz kam karo|awaz kam karo|sound kam karo)", msg):
            vc.volume_down(0.1)
            return "Volume decreased."
        # English/Hindi/Hinglish: mute
        if re.search(r"(mute|mute kar do|awaaz band karo|awaz band karo|sound band karo)", msg) and not re.search(r"unmute|chalu karo", msg):
            vc.mute()
            return "Volume muted."
        # English/Hindi/Hinglish: unmute
        if re.search(r"(unmute|unmute kar do|awaaz chalu karo|awaz chalu karo|sound chalu karo)", msg):
            vc.unmute()
            return "Volume unmuted."
        # English/Hindi/Hinglish: get current volume
        if re.search(r"(current volume|what is the volume|kitni volume hai|kitni awaaz hai|kitni awaz hai|kitni sound hai)", msg):
            percent = int(vc.get_volume() * 100)
            return f"Current volume is {percent}%."
        return "Please specify a valid volume command (increase, decrease, set, mute, unmute, or ask for current volume) in English, Hindi, or Hinglish."

    def _handle_brightness_command(self, message: str) -> str:
        msg = message.lower()
        bc = self.brightness_controller
        import re
        # Hindi/Hinglish: set brightness to X percent
        match = re.search(r"(set brightness to|brightness|roshni|ujala) (\d+)%", msg)
        if match:
            value = int(match.group(2))
            value = max(0, min(100, value))
            bc.set_brightness(value)
            return f"Brightness set to {value}%."
        # English/Hindi/Hinglish: increase brightness
        if re.search(r"(increase brightness|brightness badhao|roshni badhao|ujala badhao|brightness tezz karo)", msg):
            bc.brightness_up(10)
            return "Brightness increased."
        # English/Hindi/Hinglish: decrease brightness
        if re.search(r"(decrease brightness|brightness kam karo|roshni kam karo|ujala kam karo|brightness kam kar do)", msg):
            bc.brightness_down(10)
            return "Brightness decreased."
        # English/Hindi/Hinglish: get current brightness
        if re.search(r"(current brightness|what is the brightness|kitni brightness hai|kitni roshni hai|kitna ujala hai)", msg):
            value = bc.get_brightness()
            if value is not None:
                return f"Current brightness is {value}%."
            else:
                return "Could not get brightness."
        return "Please specify a valid brightness command (increase, decrease, set, or ask for current brightness) in English, Hindi, or Hinglish."

    def _handle_screenshot_command(self, message: str) -> str:
        # Handles screenshot commands in English, Hindi, Hinglish
        try:
            self.screenshot_controller.take_screenshot()
            return "Taken sir."
        except Exception as e:
            return f"Failed to take screenshot: {e}"

    def _handle_camera_command(self, message: str) -> str:
        # Handles camera photo commands in English, Hindi, Hinglish
        try:
            self.camera_controller.take_photo()
            return "photo taken sir."
        except Exception as e:
            return f"Failed to take photo: {e}"

    def _handle_start_screen_recording(self, message: str) -> str:
        ok, msg = self.screen_recorder.start()
        return msg

    def _handle_stop_screen_recording(self, message: str) -> str:
        ok, msg = self.screen_recorder.stop()
        return "recording done sir..."

    def _handle_start_webcam_recording(self, message: str) -> str:
        ok, msg = self.webcam_recorder.start()
        return msg

    def _handle_stop_webcam_recording(self, message: str) -> str:
        ok, msg = self.webcam_recorder.stop()
        return "webcam recording done sir..."

    def _handle_file_search(self, message: str) -> str:
        # Parse: search <filename> in <directory> (with more flexible regex)
        import re
        match = re.search(r'(search|find|look for|locate|dhoond|khojo|search for|dikhado|dikhao|kaha hai|mil nahi rahi|ka path batao|ka location dikhao|ka folder kholo|ka address batao|ka directory dikhao|documents mein|desktop mein|downloads mein|pictures mein|music mein|videos mein)\s+([\w\-\.\s]+?)\s+(in|mein)\s+([\w\\/:. ]+)', message, re.IGNORECASE)
        if match:
            filename = match.group(2).strip()
            dir_part = match.group(4).strip().lower() if match.group(4) else ''
            # Map common names to user folders - check both OneDrive and regular locations
            user_root = r'C:\Users\avika'
            
            # Function to get the first existing directory
            def get_existing_dir(dir_options):
                for dir_path in dir_options:
                    if os.path.exists(dir_path):
                        print(f"[DEBUG] Found existing directory: {dir_path}")
                        return dir_path
                print(f"[DEBUG] None of these directories exist: {dir_options}")
                return None
            
            # Directory mapping with multiple options for each folder type
            dir_options = {
                'downloads': [
                    os.path.join(user_root, 'Downloads'),
                    os.path.join(user_root, 'OneDrive', 'Downloads')
                ],
                'documents': [
                    os.path.join(user_root, 'OneDrive', 'Documents'),
                    os.path.join(user_root, 'Documents')
                ],
                'desktop': [
                    os.path.join(user_root, 'Desktop'),
                    os.path.join(user_root, 'OneDrive', 'Desktop')
                ],
                'pictures': [
                    os.path.join(user_root, 'Pictures'),
                    os.path.join(user_root, 'OneDrive', 'Pictures')
                ],
                'pics': [
                    os.path.join(user_root, 'Pictures'),
                    os.path.join(user_root, 'OneDrive', 'Pictures')
                ],
                'music': [
                    os.path.join(user_root, 'Music'),
                    os.path.join(user_root, 'OneDrive', 'Music')
                ],
                'videos': [
                    os.path.join(user_root, 'Videos'),
                    os.path.join(user_root, 'OneDrive', 'Videos')
                ],
            }
            
            search_dir = None
            if dir_part in dir_options:
                search_dir = get_existing_dir(dir_options[dir_part])
            else:
                search_dir = dir_part  # Use as-is if not in our mapping
            
            if not search_dir or not os.path.exists(search_dir):
                return f"directory '{dir_part}' not found sir."
        else:
            # fallback: search whole user folder
            filename = message.strip().split()[-1]
            search_dir = r'C:\Users\avika'
        results = self.file_searcher.search(filename, search_dir)
        self.last_search_results = results
        if results:
            self.last_found_file = results[0]
            # Open the folder and select the first file
            try:
                subprocess.Popen(f'explorer /select,"{self.last_found_file}"')
            except Exception as e:
                pass
            return "file(s) found sir..."
        else:
            self.last_found_file = None
            return "no file found sir."

    def _handle_open_named_file(self, message: str) -> str:
        # Parse: open <filename>
        import re
        match = re.search(r'open ([\w\-. ]+)', message, re.IGNORECASE)
        if match:
            filename = match.group(1).strip().lower()
            # Try last search results first
            for f in self.last_search_results:
                if os.path.basename(f).lower() == filename:
                    try:
                        os.startfile(f)
                        return "file opened sir."
                    except Exception as e:
                        return "could not open file sir."
            # Try last created file
            if self.last_created_file and os.path.basename(self.last_created_file).lower() == filename:
                try:
                    os.startfile(self.last_created_file)
                    return "file opened sir."
                except Exception as e:
                    return "could not open file sir."
            return "file not found in last search or creation sir."
        else:
            return "please specify the file name to open sir."

    def _handle_open_last_file(self, message: str) -> str:
        if self.last_found_file and os.path.exists(self.last_found_file):
            try:
                os.startfile(self.last_found_file)
                return "file opened sir."
            except Exception as e:
                return "could not open file sir."
        else:
            return "no file found to open sir."

    def _handle_file_create(self, message: str) -> str:
        # LLM-based entity extraction is now the first priority for file creation
        print(f"[DEBUG] Raw create message: {message}")
        filename, dir_part = self._extract_file_create_entities_llm(message)
        if filename and dir_part:
            print(f"[DEBUG] LLM extracted filename: '{filename}', dir_part: '{dir_part}' (LLM used)")
            return self._handle_file_create_llm(filename, dir_part)
        print(f"[DEBUG] LLM extraction failed, falling back to regex/split.")
        # Remove common filler words before parsing
        import re
        message = re.sub(r'\b(a|an|the|ek|naya|nayee|nayi|new|ek naya|ek nayee|ek nayi)\b', '', message, flags=re.IGNORECASE).strip()
        create_words = r'(create|make|generate|add|new|banao|bana do|bana|banao|bana dijiye|bana dijiyega|bana dena|banaiye|taiyaar karo|taiyaar karo|taiyaar kar do|taiyaar kar dijiye|taiyaar kar dijiyega|taiyaar kar dena)'
        file_words = r'(file|faail|फाइल)?'
        in_words = r'(in|mein|में|मे)'
        match = re.search(rf'{create_words}[ ]*{file_words}[ ]*([\w\-. ]+?)[ ]*{file_words}?[ ]*{in_words}[ ]*([\w\\/:. ]+)', message, re.IGNORECASE)
        filename = None
        dir_part = None
        used_fallback = False
        if match:
            filename = match.group(3).strip()
            dir_part = match.group(4).strip().lower() if match.group(4) else ''
        # Fallback if dir_part is empty
        if not dir_part:
            parts = re.split(r' in | mein | में | मे ', message, flags=re.IGNORECASE)
            if len(parts) == 2:
                filename = parts[0].strip()
                dir_part = parts[1].strip().lower()
                used_fallback = True
        print(f"[DEBUG] Parsed filename: '{filename}', dir_part: '{dir_part}', used_fallback: {used_fallback}")
        if not filename or not dir_part:
            return "please specify the file name and directory sir."
        # Use the same directory mapping as _handle_file_search
        user_root = r'C:\Users\avika'
        dir_options = {
            'downloads': [
                os.path.join(user_root, 'Downloads'),
                os.path.join(user_root, 'OneDrive', 'Downloads')
            ],
            'documents': [
                os.path.join(user_root, 'OneDrive', 'Documents'),
                os.path.join(user_root, 'Documents')
            ],
            'desktop': [
                os.path.join(user_root, 'Desktop'),
                os.path.join(user_root, 'OneDrive', 'Desktop')
            ],
            'pictures': [
                os.path.join(user_root, 'Pictures'),
                os.path.join(user_root, 'OneDrive', 'Pictures')
            ],
            'pics': [
                os.path.join(user_root, 'Pictures'),
                os.path.join(user_root, 'OneDrive', 'Pictures')
            ],
            'music': [
                os.path.join(user_root, 'Music'),
                os.path.join(user_root, 'OneDrive', 'Music')
            ],
            'videos': [
                os.path.join(user_root, 'Videos'),
                os.path.join(user_root, 'OneDrive', 'Videos')
            ],
        }
        def get_existing_dir(dir_options):
            for dir_path in dir_options:
                if os.path.exists(dir_path):
                    return dir_path
            return None
        if dir_part in dir_options:
            directory = get_existing_dir(dir_options[dir_part])
            if not directory:
                return f"directory '{dir_part}' not found sir."
        else:
            directory = dir_part
        if not directory or not os.path.exists(os.path.dirname(os.path.abspath(directory))):
            return f"directory '{dir_part}' not found sir."
        ok, result = self.file_creator.create(filename, directory)
        if ok:
            self.last_created_file = result
            try:
                subprocess.Popen(f'explorer /select,"{self.last_created_file}"')
            except Exception as e:
                pass
            return "file created sir..."
        else:
            return f"could not create file sir: {result}"

    def _handle_file_delete(self, message: str) -> str:
        import re
        print(f"[DEBUG] Raw delete message: {message}")
        # Improved regex: non-greedy filename, directory after 'in' or 'mein'
        delete_pattern = re.compile(
            r'(delete|remove|erase|hatao|hata do|delete karo|remove karo|delete this file|delete it|isey delete karo|isko delete karo|delete file|file delete|delete the file)\s*(file)?\s*([\w\-. ]+?)(?:\s*(?:in|mein)\s*([\w\\/:. ]+))?$',
            re.IGNORECASE
        )
        match = delete_pattern.search(message)
        # If user says just "delete" or "delete it" and a pending file exists, confirm deletion
        if (re.fullmatch(r'(delete|remove|erase|hatao|hata do|delete karo|remove karo|delete this file|delete it|isey delete karo|isko delete karo|delete file|file delete|delete the file)', message.strip(), re.IGNORECASE)
            or (match and not match.group(3) and not match.group(4))) and self.pending_delete_file:
            # Confirm deletion
            try:
                file_to_delete = self.pending_delete_file
                print(f"[DEBUG] Confirming deletion of: {file_to_delete}")
                if os.path.exists(file_to_delete):
                    os.remove(file_to_delete)
                    self.pending_delete_file = None
                    return "file deleted sir..."
                else:
                    self.pending_delete_file = None
                    return "file not found sir."
            except Exception as e:
                self.pending_delete_file = None
                return f"could not delete file sir: {e}"
        # Otherwise, treat as first step: search and open location
        filename = match.group(3).strip() if match and match.group(3) else None
        dir_part = match.group(4).strip() if match and match.group(4) else ''
        print(f"[DEBUG] Extracted filename: '{filename}', dir_part: '{dir_part}'")
        if not filename:
            return "please specify the file name to delete sir."
        user_root = r'C:\Users\avika'
        dir_map = {
            'downloads': os.path.join(user_root, 'Downloads'),
            'documents': os.path.join(user_root, 'OneDrive', 'Documents'),
            'desktop': os.path.join(user_root, 'OneDrive', 'Desktop'),
            'pictures': os.path.join(user_root, 'OneDrive', 'Pictures'),
            'pics': os.path.join(user_root, 'OneDrive', 'Pictures'),
            'music': os.path.join(user_root, 'Music'),
            'videos': os.path.join(user_root, 'Videos'),
        }
        search_dirs = []
        if dir_part:
            dir_part_clean = dir_part.strip().lower()
            # If absolute path and exists, use as is
            if os.path.isabs(dir_part) and os.path.exists(dir_part):
                search_dirs = [dir_part]
                print(f"[DEBUG] Using absolute directory: {dir_part}")
            # If mapped name, use mapped path only
            elif dir_part_clean in dir_map:
                search_dirs = [dir_map[dir_part_clean]]
                print(f"[DEBUG] Using mapped directory: {dir_map[dir_part_clean]}")
            # If not found, inform user
            else:
                print(f"[DEBUG] Directory '{dir_part}' not found or does not exist.")
                return f"directory '{dir_part}' not found sir."
        else:
            # No directory specified, inform user
            print(f"[DEBUG] No directory specified for deletion.")
            return "please specify the directory sir."
        found_file = None
        for search_dir in search_dirs:
            print(f"[DEBUG] Searching in directory: {search_dir}")
            if os.path.exists(search_dir):
                results = self.file_searcher.search(filename, search_dir)
                print(f"[DEBUG] Results from {search_dir}: {results}")
                if results:
                    found_file = results[0]
                    break
            else:
                print(f"[DEBUG] Directory does not exist: {search_dir}")
        if found_file:
            self.pending_delete_file = found_file
            # Open the folder and select the file
            try:
                subprocess.Popen(f'explorer /select,"{found_file}"')
            except Exception as e:
                print(f"[DEBUG] Could not open explorer: {e}")
            return "file found. please confirm deletion by saying 'delete' again."
        else:
            self.pending_delete_file = None
            print(f"[DEBUG] File '{filename}' not found in specified directory.")
            return "file not found sir."

    def _handle_recycle_bin_open(self) -> str:
        try:
            # Open Recycle Bin using shell command
            subprocess.Popen(r'explorer shell:RecycleBinFolder')
            self.last_recyclebin_opened = True
            return "recycle bin opened sir."
        except Exception as e:
            return f"could not open recycle bin sir: {e}"

    def _handle_recycle_bin_empty(self) -> str:
        try:
            import ctypes
            # SHEmptyRecycleBinW: https://docs.microsoft.com/en-us/windows/win32/api/shellapi/nf-shellapi-shemptyrecyclebinw
            # Flags: 0x00000007 = SHERB_NOCONFIRMATION | SHERB_NOPROGRESSUI | SHERB_NOSOUND
            result = ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x00000007)
            self.last_recyclebin_opened = False
            return "recycle bin emptied sir."
        except Exception as e:
            return f"could not empty recycle bin sir: {e}"

    def _handle_close_app_command(self, message: str) -> str:
        """Handle closing an application by name."""
        if not self.app_manager:
            return "I don't have the ability to close apps right now."
        # Extract app name from message
        import re
        match = re.search(r"close (app|application|window|[\w\-. ]+)? ?([\w\-. ]+)?", message, re.IGNORECASE)
        app_name = None
        if match:
            app_name = match.group(2)
        if not app_name:
            # Try to extract app name from message directly
            words = message.split()
            if len(words) > 1:
                app_name = ' '.join(words[1:])
        if not app_name:
            return "Which application would you like to close?"
        success, response_message = self.app_manager.close_app(app_name)
        return response_message

    # --- ADDED: Helper for deleting last found file ---
    def _handle_delete_last_file(self, message: str) -> str:
        if self.last_found_file and os.path.exists(self.last_found_file):
            try:
                os.remove(self.last_found_file)
                deleted_file = self.last_found_file
                self.last_found_file = None
                return f"file deleted sir: {os.path.basename(deleted_file)}"
            except Exception as e:
                return f"could not delete file sir: {e}"
        else:
            return "no file found to delete sir."
    # --- END ADDED ---

    # --- ADDED: Handle Ultron termination ---
    def _handle_terminate_ultron(self, message: str) -> str:
        if self.pending_termination and message.strip().lower() == "terminate":
            if self.gui:
                self.audio_manager.speak_async("Goodbye sir.")
                import threading
                def close_gui():
                    import time
                    time.sleep(1.2)
                    self.gui.root.after(0, self.gui.root.destroy)
                threading.Thread(target=close_gui, daemon=True).start()
            self.pending_termination = False
            return "Goodbye sir."
        if message.strip().lower() in ["terminate yourself", "terminate ultron", "close ultron", "shutdown ultron", "exit ultron", "band ho jao", "khatam ho jao"]:
            self.pending_termination = True
            return 'Are you sure you want to terminate me?'
    # --- END ADDED ---

    # --- ADDED: Lock and Sleep PC helpers ---
    def _lock_pc(self):
        try:
            ctypes.windll.user32.LockWorkStation()
        except Exception as e:
            print(f"[DEBUG] Failed to lock PC: {e}")
    def _sleep_pc(self):
        try:
            ctypes.windll.powrprof.SetSuspendState(0, 1, 0)
        except Exception as e:
            print(f"[DEBUG] Failed to sleep PC: {e}")
    # --- END ADDED ---

    # --- ADDED: LLM-based entity extraction for file creation ---
    def _extract_file_create_entities_llm(self, message: str):
        """Use LLM to extract filename and directory for file creation."""
        prompt = (
            "Extract the file name and directory from this file creation command. "
            "Respond ONLY in this JSON format: {\"filename\": <filename>, \"directory\": <directory>}. "
            "Example: "
            "\"create file test.txt in downloads\" => {\"filename\": \"test.txt\", \"directory\": \"downloads\"}. "
            "If directory is not specified, use an empty string. Here is the user prompt: " + message
        )
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": prompt}
            ],
            "max_tokens": 30,
            "temperature": 0.0,
        }
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                import json as pyjson
                content = result['choices'][0]['message']['content']
                try:
                    data = pyjson.loads(content)
                    filename = data.get('filename', '').strip()
                    directory = data.get('directory', '').strip().lower()
                    return filename, directory
                except Exception as e:
                    print(f"[DEBUG] LLM entity extraction JSON error: {e}")
                    return '', ''
            else:
                return '', ''
        except Exception as e:
            print(f"[DEBUG] LLM entity extraction error: {e}")
            return '', ''
    # --- END ADDED ---

    # --- ADDED: LLM-based file create handler ---
    def _handle_file_create_llm(self, filename, dir_part) -> str:
        # Use the same directory mapping as _handle_file_search
        user_root = r'C:\Users\avika'
        dir_options = {
            'downloads': [
                os.path.join(user_root, 'Downloads'),
                os.path.join(user_root, 'OneDrive', 'Downloads')
            ],
            'documents': [
                os.path.join(user_root, 'OneDrive', 'Documents'),
                os.path.join(user_root, 'Documents')
            ],
            'desktop': [
                os.path.join(user_root, 'Desktop'),
                os.path.join(user_root, 'OneDrive', 'Desktop')
            ],
            'pictures': [
                os.path.join(user_root, 'Pictures'),
                os.path.join(user_root, 'OneDrive', 'Pictures')
            ],
            'pics': [
                os.path.join(user_root, 'Pictures'),
                os.path.join(user_root, 'OneDrive', 'Pictures')
            ],
            'music': [
                os.path.join(user_root, 'Music'),
                os.path.join(user_root, 'OneDrive', 'Music')
            ],
            'videos': [
                os.path.join(user_root, 'Videos'),
                os.path.join(user_root, 'OneDrive', 'Videos')
            ],
        }
        def get_existing_dir(dir_options):
            for dir_path in dir_options:
                if os.path.exists(dir_path):
                    return dir_path
            return None
        if dir_part in dir_options:
            directory = get_existing_dir(dir_options[dir_part])
            if not directory:
                return f"directory '{dir_part}' not found sir."
        else:
            directory = dir_part
        if not directory or not os.path.exists(os.path.dirname(os.path.abspath(directory))):
            return f"directory '{dir_part}' not found sir."
        ok, result = self.file_creator.create(filename, directory)
        if ok:
            self.last_created_file = result
            try:
                subprocess.Popen(f'explorer /select,"{self.last_created_file}"')
            except Exception as e:
                pass
            return "file created sir..."
        else:
            return f"could not create file sir: {result}"
    # --- END ADDED ---

class VolumeController:
    def __init__(self):
        self.volume = None
        try:
            import comtypes
            try:
                comtypes.CoInitialize()
            except:
                pass
            
            # Check if AudioUtilities is available and has GetSpeakers
            if hasattr(AudioUtilities, 'GetSpeakers'):
                devices = AudioUtilities.GetSpeakers()
                # Check if devices has Activate
                if hasattr(devices, 'Activate'):
                    interface = devices.Activate(
                        IAudioEndpointVolume._iid_, comtypes.CLSCTX_ALL, None)
                    self.volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
                else:
                    print("DEBUG: AudioUtilities.GetSpeakers() returned object without Activate")
            else:
                print("DEBUG: AudioUtilities has no GetSpeakers")
                
        except Exception as e:
            print(f"VolumeController init failed (non-critical): {e}")
            self.volume = None

    def get_volume(self):
        # Returns volume as a float between 0.0 and 1.0
        if not self.volume: return 0.5
        try:
            return self.volume.GetMasterVolumeLevelScalar()
        except:
            return 0.5

    def set_volume(self, value):
        # value: float between 0.0 and 1.0
        if not self.volume: return
        try:
            self.volume.SetMasterVolumeLevelScalar(float(value), None)
        except:
            pass

    def volume_up(self, step=0.05):
        if not self.volume: return
        try:
            current = self.get_volume()
            self.set_volume(min(1.0, current + step))
        except:
            pass

    def volume_down(self, step=0.05):
        if not self.volume: return
        try:
            current = self.get_volume()
            self.set_volume(max(0.0, current - step))
        except:
            pass

    def mute(self):
        if not self.volume: return
        try:
            self.volume.SetMute(1, None)
        except:
            pass

    def unmute(self):
        if not self.volume: return
        try:
            self.volume.SetMute(0, None)
        except:
            pass

    def is_muted(self):
        if not self.volume: return False
        try:
            return self.volume.GetMute() == 1
        except:
            return False

class BrightnessController:
    def get_brightness(self):
        try:
            return sbc.get_brightness(display=0)[0]
        except Exception:
            return None

    def set_brightness(self, value):
        try:
            sbc.set_brightness(int(value), display=0)
            return True
        except Exception:
            return False

    def brightness_up(self, step=10):
        current = self.get_brightness()
        if current is not None:
            self.set_brightness(min(100, current + step))

    def brightness_down(self, step=10):
        current = self.get_brightness()
        if current is not None:
            self.set_brightness(max(0, current - step))

class ScreenshotController:
    def take_screenshot(self, save_path=None):
        import pyautogui
        import datetime
        import os
        if save_path is None:
            folder = r"C:\Users\avika\OneDrive\Pictures\Screenshots"
            if not os.path.exists(folder):
                os.makedirs(folder)
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            save_path = os.path.join(folder, f"screenshot_{timestamp}.png")
        screenshot = pyautogui.screenshot()
        screenshot.save(save_path)
        # Open the screenshot after saving
        subprocess.Popen(["explorer", save_path])
        return save_path

class CameraController:
    def take_photo(self, save_path=None):
        import datetime
        import os
        if save_path is None:
            folder = r"C:\Users\avika\OneDrive\Pictures\Camera Roll"
            if not os.path.exists(folder):
                os.makedirs(folder)
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            save_path = os.path.join(folder, f"photo_{timestamp}.png")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise Exception("Could not open webcam.")
        ret, frame = cap.read()
        cap.release()
        if not ret:
            raise Exception("Failed to capture photo.")
        cv2.imwrite(save_path, frame)
        # Open the photo after saving
        import subprocess
        subprocess.Popen(["explorer", save_path])
        return save_path

class ScreenRecorder:
    def __init__(self, save_dir=r"C:\Users\avika\Videos\Screen Recordings"):
        self.save_dir = save_dir
        self.recording = False
        self.writer = None
        self.filename = None
        self.thread = None
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def start(self):
        if self.recording:
            return False, "Screen recording is already in progress."
        self.recording = True
        monitor_info = mss.mss().monitors[1]  # Get monitor info in main thread
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.filename = os.path.join(self.save_dir, f"screen_recording_{timestamp}.mp4")
        self.writer = cv2.VideoWriter(self.filename, fourcc, 15.0, (monitor_info['width'], monitor_info['height']))
        def record_loop():
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                while self.recording:
                    img = np.array(sct.grab(monitor))
                    frame = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                    self.writer.write(frame)
                self.writer.release()
        self.thread = threading.Thread(target=record_loop, daemon=True)
        self.thread.start()
        return True, f"Screen recording started. Say 'stop screen recording' to finish."

    def stop(self):
        if not self.recording:
            return False, "No screen recording in progress."
        self.recording = False
        if self.thread:
            self.thread.join(timeout=2)
        # Open the file after saving
        try:
            os.startfile(self.filename)
        except Exception as e:
            print(f"Could not open file: {e}")
        return True, f"Screen recording saved to {self.filename} and opened."

class WebcamRecorder:
    def __init__(self, save_dir=r"C:\Users\avika\Videos\Captures"):
        self.save_dir = save_dir
        self.recording = False
        self.writer = None
        self.filename = None
        self.thread = None
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def start(self):
        if self.recording:
            return False, "Webcam recording is already in progress."
        self.recording = True
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return False, "Could not open webcam."
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.filename = os.path.join(self.save_dir, f"webcam_recording_{timestamp}.mp4")
        self.writer = cv2.VideoWriter(self.filename, fourcc, 15.0, (width, height))
        def record_loop():
            cap_local = cv2.VideoCapture(0)
            while self.recording:
                ret, frame = cap_local.read()
                if not ret:
                    break
                self.writer.write(frame)
            cap_local.release()
            self.writer.release()
        self.thread = threading.Thread(target=record_loop, daemon=True)
        self.thread.start()
        return True, f"Webcam recording started. Say 'stop webcam recording' to finish."

    def stop(self):
        if not self.recording:
            return False, "No webcam recording in progress."
        self.recording = False
        if self.thread:
            self.thread.join(timeout=2)
        # Open the file after saving
        try:
            os.startfile(self.filename)
        except Exception as e:
            print(f"Could not open file: {e}")
        return True, "webcam recording done sir..."

class FileSearcher:
    def __init__(self):
        self.last_results = []

    def search(self, filename, search_dir, max_results=10):
        matches = []
        filename = filename.strip().lower()
        print(f"[DEBUG] FileSearcher: Looking for '{filename}' in '{search_dir}'")
        try:
            for root, dirs, files in os.walk(search_dir):
                print(f"[DEBUG] Scanning directory: {root}")
                print(f"[DEBUG] Files found: {files[:5]}...")  # Show first 5 files for debugging
                for f in files:
                    file_lower = f.strip().lower()
                    print(f"[DEBUG] Comparing '{filename}' with '{file_lower}'")
                    # Use partial matching instead of exact matching
                    if filename in file_lower or file_lower in filename:
                        print(f"[DEBUG] MATCH FOUND: {f}")
                        matches.append(os.path.join(root, f))
                        if len(matches) >= max_results:
                            self.last_results = matches
                            print(f"[DEBUG] Found matches: {matches}")
                            return matches
            self.last_results = matches
            print(f"[DEBUG] Final matches found: {matches}")
            return matches
        except Exception as e:
            print(f"[DEBUG] Exception in FileSearcher.search: {e}")
            import traceback
            traceback.print_exc()
            return []

class FileCreator:
    def create(self, filename, directory):
        try:
            if not os.path.exists(directory):
                os.makedirs(directory)
            file_path = os.path.join(directory, filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write('')
            return True, file_path
        except Exception as e:
            return False, str(e)

class WebsiteManager:
    """Manages opening websites by voice commands"""
    
    def __init__(self, websites_file='websites.json'):
        self.websites = self._load_websites(websites_file)
        print(f"DEBUG: Loaded {len(self.websites)} websites")
    
    def _load_websites(self, websites_file):
        """Load websites from JSON file"""
        try:
            with open(websites_file, 'r', encoding='utf-8') as f:
                websites = json.load(f)
                # Convert all keys to lowercase for case-insensitive matching
                return {k.lower(): v for k, v in websites.items()}
        except FileNotFoundError:
            print(f"DEBUG: Websites file {websites_file} not found")
            return {}
        except json.JSONDecodeError as e:
            print(f"DEBUG: Error parsing websites file: {e}")
            return {}
        except Exception as e:
            print(f"DEBUG: Error loading websites: {e}")
            return {}
    
    def is_website_command(self, text: str) -> bool:
        """Check for exact website command pattern: open/launch [website] in chrome/browser"""
        text = text.lower().strip()
        
        # ONLY match exact pattern: "open/launch [something] in chrome/browser"
        exact_pattern = r'^(open|launch)\s+([\w\s]+?)\s+in\s+(chrome|browser|firefox|edge)$'
        
        return bool(re.match(exact_pattern, text, re.IGNORECASE))
    
    def extract_website_name(self, text: str) -> str:
        """Extract website name from exact command pattern"""
        text = text.lower().strip()
        
        # Extract from exact pattern: "open/launch [website] in chrome/browser"
        exact_pattern = r'^(open|launch)\s+([\w\s]+?)\s+in\s+(chrome|browser|firefox|edge)$'
        
        match = re.match(exact_pattern, text, re.IGNORECASE)
        if match:
            website_name = match.group(2).strip()
            # Clean up common words
            website_name = re.sub(r'\b(the|a|an)\b', '', website_name).strip()
            return website_name
        
        return ""
    
    def open_website(self, website_name: str) -> tuple[bool, str]:
        """Open a website by name"""
        website_name = website_name.lower().strip()
        
        # Direct match first
        if website_name in self.websites:
            url = self.websites[website_name]
            return self._launch_browser(url, website_name)
        
        # Fuzzy matching
        import difflib
        matches = difflib.get_close_matches(website_name, self.websites.keys(), n=1, cutoff=0.6)
        
        if matches:
            matched_name = matches[0]
            url = self.websites[matched_name]
            return self._launch_browser(url, matched_name)
        
        # Check if any website name contains the input
        for site_name, url in self.websites.items():
            if website_name in site_name or site_name in website_name:
                return self._launch_browser(url, site_name)
        
        return False, f"Website '{website_name}' not found in my database. Available websites: {', '.join(list(self.websites.keys())[:10])}..."
    
    def _launch_browser(self, url: str, website_name: str) -> tuple[bool, str]:
        """Launch browser with the URL"""
        try:
            import webbrowser
            webbrowser.open(url)
            return True, f"Opening {website_name.title()} in your default browser."
        except Exception as e:
            return False, f"Failed to open {website_name}: {e}"
    
    def get_available_websites(self) -> list:
        """Get list of available websites"""
        return list(self.websites.keys())
    
    def add_website(self, name: str, url: str) -> bool:
        """Add a new website (runtime only, doesn't persist)"""
        self.websites[name.lower()] = url
        return True

# ============================================================================
# GUI CLASSES
# ============================================================================

class ModernChatBubble(ctk.CTkFrame):
    """Modern chat bubble widget with full message display"""
    
    def __init__(self, parent, message: str, sender: str = "assistant", **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.message = message
        self.sender = sender
        
        self._create_widgets()
        self._layout_widgets()
    
    def _create_widgets(self):
        """Create the bubble widgets"""
        # Message container
        self.message_frame = ctk.CTkFrame(
            self,
            fg_color=UI_CONFIG["secondary_color"] if self.sender == "assistant" else UI_CONFIG["primary_color"],
            corner_radius=15
        )
        
        # Message text - Simple CTkLabel for clean display
        display_text = f"Ultron: {self.message}" if self.sender == "assistant" else f"You: {self.message}"
        
        self.message_label = ctk.CTkLabel(
            self.message_frame,
            text=display_text,
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]),
            fg_color="transparent",
            text_color=UI_CONFIG["background_color"],
            wraplength=400,  # Wrap text at 400 pixels
            justify="left"
        )
        
        # Timestamp
        timestamp = datetime.datetime.now().strftime("%H:%M")
        self.timestamp_label = ctk.CTkLabel(
            self.message_frame,
            text=timestamp,
            font=(UI_CONFIG["font_family"], 10),
            text_color=UI_CONFIG["background_color"]
        )
    
    def _layout_widgets(self):
        """Layout the widgets"""
        if self.sender == "user":
            self.message_frame.pack(side="right", padx=(50, 10), pady=5)
            self.message_label.pack(side="right", padx=15, pady=(10, 5))
            self.timestamp_label.pack(side="right", padx=15, pady=(0, 10))
        else:
            self.message_frame.pack(side="left", padx=(10, 50), pady=5)
            self.message_label.pack(side="left", padx=15, pady=(10, 5))
            self.timestamp_label.pack(side="left", padx=15, pady=(0, 10))

class AssistantGUI:
    """The main GUI for the assistant."""
    
    def __init__(self):
        ctk.set_appearance_mode(UI_CONFIG["theme"])
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("ULTRON Assistant")
        self.root.geometry(f"{UI_CONFIG['window_width']}x{UI_CONFIG['window_height']}")
        self.root.configure(fg_color=UI_CONFIG["background_color"])
        
        # Set icon
        try:
            self.root.iconbitmap("ult.ico")
        except:
            pass
        
        self.app_manager = AppManager()
        self.assistant = AIAssistant(gui=self, app_manager=self.app_manager)
        
        self.input_mode = "voice"  # Default to voice input
        self.last_spotify_search_results = []
        self.listening = False
        self.voice_ui_frame = None
        self.voice_gif_label = None
        self.voice_gif_frames = []
        self.voice_gif_index = 0
        self.voice_gif_animating = False
        self.current_voice_gif = None
        self.listen_img_path = os.path.join(os.getcwd(), "listen3.png")
        self.process_img_path = os.path.join(os.getcwd(), "process3.png")
        self.setup_gui()
        self.setup_hotword_detection()
        self._update_input_mode()
        if self.input_mode == "voice":
            self._show_voice_ui("listen")
            self._start_voice_listen_loop()
    
    def setup_gui(self):
        """Setup the main GUI"""
        # Create main layout
        self._create_header()
        self._create_chat_area()
        self._create_input_area()
        
        # Bind events
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_header(self):
        """Create the header section"""
        self.header_frame = ctk.CTkFrame(
            self.root,
            fg_color="transparent",
            height=100,
            corner_radius=0
        )
        self.header_frame.pack(fill="x", padx=0, pady=0)
        self.header_frame.pack_propagate(False)
        # Create a grid layout for proper centering
        self.header_frame.grid_columnconfigure(0, weight=1)  # Left spacer
        self.header_frame.grid_columnconfigure(1, weight=0)  # Center for avatar
        self.header_frame.grid_columnconfigure(2, weight=1)  # Right spacer
        # Avatar image - perfectly centered
        try:
            img = Image.open("ult.png").resize((60, 60))
            avatar_img = ctk.CTkImage(light_image=img, dark_image=img, size=(60, 60))
            self.avatar_label = ctk.CTkLabel(self.header_frame, image=avatar_img, text="")
            self.avatar_label.grid(row=0, column=1, pady=(20, 0))
        except:
            # Fallback avatar
            self.avatar_label = ctk.CTkLabel(
                self.header_frame,
                text="🤖",
                font=(UI_CONFIG["font_family"], 40),
                text_color=UI_CONFIG["primary_color"]
            )
            self.avatar_label.grid(row=0, column=1, pady=(20, 0))
    
    def _create_chat_area(self):
        """Create the chat area"""
        self.chat_container = ctk.CTkFrame(
            self.root,
            fg_color=UI_CONFIG["surface_color"],
            corner_radius=15
        )
        self.chat_container.pack(fill="both", expand=True, padx=20, pady=(10, 0))
        
        # Chat scrollable frame
        self.chat_frame = ctk.CTkScrollableFrame(
            self.chat_container,
            fg_color="transparent",
            corner_radius=15
        )
        self.chat_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Welcome message
        self.add_message("Hello! I'm Ultron, your advanced AI assistant. How can I help you today?", "assistant")
    
    def _create_input_area(self):
        """Create the input area"""
        self.input_container = ctk.CTkFrame(
            self.root,
            fg_color=UI_CONFIG["surface_color"],
            height=60,  # Further reduced from 80
            corner_radius=15
        )
        self.input_container.pack(fill="x", padx=20, pady=10)
        self.input_container.pack_propagate(False)
        
        # Input frame
        input_frame = ctk.CTkFrame(self.input_container, fg_color="transparent")
        input_frame.pack(fill="both", expand=True, padx=15, pady=8)  # Reduced padding
        
        # Text input - Using CTkTextbox for selectable text
        self.text_input = ctk.CTkTextbox(
            input_frame,
            height=30,  # Further reduced from 40
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]),
            fg_color="#0d0d0d",  # Color between black and dark grey
            text_color=UI_CONFIG["text_color"],
            corner_radius=10,
            wrap="word"
        )
        self.text_input.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Add placeholder text
        self.text_input.insert("1.0", "Command to ULTRON...")
        self.text_input.configure(text_color="#666666")  # Grey color for placeholder
        self.text_input.bind("<FocusIn>", self._on_focus_in)
        self.text_input.bind("<FocusOut>", self._on_focus_out)
        self.text_input.bind("<KeyPress>", self._on_key_press)
        
        # Track if placeholder is shown
        self.placeholder_shown = True
        
        # Buttons frame - side by side
        buttons_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        buttons_frame.pack(side="right", fill="y")
        
        # Send button - rounder square
        self.send_button = ctk.CTkButton(
            buttons_frame,
            text="Send",
            font=(UI_CONFIG["font_family"], 11, "bold"),
            fg_color=UI_CONFIG["primary_color"],
            hover_color="#008080",  # Dark teal hover
            text_color=UI_CONFIG["background_color"],
            corner_radius=15,  # More rounded
            width=50,  # Square-ish
            height=30,  # Square-ish
            command=self._send_message
        )
        self.send_button.pack(side="left", padx=(0, 5))
        
        # Voice button - rounder square
        self.voice_button = ctk.CTkButton(
            buttons_frame,
            text="🎤",
            font=(UI_CONFIG["font_family"], 14),
            fg_color=UI_CONFIG["secondary_color"],
            hover_color="#8B0000",  # Dark red hover
            text_color=UI_CONFIG["background_color"],
            corner_radius=15,  # More rounded
            width=50,  # Square-ish
            height=30,  # Square-ish
            command=self._start_voice_input
        )
        self.voice_button.pack(side="left")
        
        # Toggle input mode button (created once, not packed yet)
        self.toggle_input_button = ctk.CTkButton(
            self.header_frame,  # Will be re-parented as needed
            text="Switch to Text",
            font=(UI_CONFIG["font_family"], 11, "bold"),
            fg_color="#444444",
            hover_color="#222222",
            text_color=UI_CONFIG["primary_color"],
            corner_radius=15,
            width=120,
            height=30,
            command=self._toggle_input_mode
        )
        
        # Bind enter key
        self.text_input.bind("<Return>", self._on_enter)
        self.text_input.bind("<Shift-Return>", self._on_shift_enter)
        
        # Set initial visibility
        self._update_input_mode()
    
    def add_message(self, message: str, sender: str = "assistant"):
        """Add a message to the chat"""
        if sender == "assistant":
            # Add typewriter effect for assistant messages
            self._add_message_with_typewriter(message, sender)
        else:
            # Add user messages normally
            self._add_simple_message(message, sender)
    
    def _add_simple_message(self, message: str, sender: str = "user"):
        """Add a simple message without bubbles"""
        display_text = f"You: {message}"
        
        # Create a simple label
        message_label = ctk.CTkLabel(
            self.chat_frame,
            text=display_text,
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]),
            fg_color="transparent",
            text_color=UI_CONFIG["primary_color"],
            wraplength=600,
            justify="right",
            anchor="e"
        )
        message_label.pack(fill="x", pady=5, padx=20)
        
        # Add right-click context menu
        message_label.bind("<Button-3>", lambda e: self._show_context_menu(e, display_text))
        
        # Scroll to bottom
        self.chat_frame._parent_canvas.yview_moveto(1.0)
        self.root.after(10, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))
    
    def _add_message_with_typewriter(self, message: str, sender: str = "assistant"):
        """Add message with typewriter effect"""
        # Create a text widget for the assistant message (selectable)
        message_text = ctk.CTkTextbox(
            self.chat_frame,
            height=1,  # Will auto-expand
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]),
            fg_color="transparent",
            text_color=UI_CONFIG["secondary_color"],
            wrap="word",
            corner_radius=0,
            padx=0,
            pady=0,
            border_spacing=0
        )
        message_text.pack(fill="x", pady=5, padx=20)
        
        # Insert initial text
        message_text.insert("1.0", "Ultron: ")
        message_text.configure(state="disabled")  # Make read-only but selectable
        message_text.bind("<Button-3>", lambda e, txt=f"Ultron: {message}": self._show_context_menu(e, txt))
        
        # Typewriter effect
        def type_text(index=0):
            if index < len(message):
                current_text = f"Ultron: {message[:index+1]}"
                message_text.configure(state="normal")
                message_text.delete("1.0", "end")
                message_text.insert("1.0", current_text)
                message_text.configure(state="disabled")
                # Scroll to bottom
                self.chat_frame._parent_canvas.yview_moveto(1.0)
                # Schedule next character
                self.root.after(30, lambda: type_text(index + 1))  # 30ms delay between characters
        
        # Start the typewriter effect
        type_text()
    
    def _show_context_menu(self, event, text):
        """Show context menu for copying text"""
        import tkinter as tk
        
        # Create context menu
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(label="Copy", command=lambda: self._copy_to_clipboard(text))
        
        # Show menu at cursor position
        context_menu.tk_popup(event.x_root, event.y_root)
    
    def _copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()  # Required for some systems
    
    def _send_message(self):
        """Send the current message"""
        message = self.text_input.get("1.0", "end-1c").strip()
        if not message or message == "Command to ULTRON...":
            return
        
        # Clear input and restore placeholder
        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", "Command to ULTRON...")
        self.text_input.configure(text_color="#666666")
        self.placeholder_shown = True
        
        # Add user message
        self.add_message(message, "user")
        
        # Process message (text input)
        self._process_message_async(message, "text")
    
    def _process_message_async(self, message: str, input_mode: str = "text"):
        """Process message asynchronously"""
        def process():
            # Close schedules popup on main thread only if it exists
            if hasattr(self, 'schedules_popup') and self.schedules_popup is not None:
                self.root.after(0, self._close_schedules_popup)
            
            # Show thinking placeholder
            self.root.after(0, self.add_thinking_placeholder)
            
            # Get response
            response = self.assistant.process_message(message, input_mode)
            
            # Remove placeholder and animate response
            self.root.after(0, lambda: self.animate_typing(response))
            
            # TTS will be handled in the voice listen loop, not here
            # This prevents duplicate TTS calls in voice mode
        
        threading.Thread(target=process, daemon=True).start()
    
    def _start_voice_input(self):
        """Start voice input"""
        def listen():
            # Add listening message
            self.root.after(0, lambda: self.add_message("Listening for your speech...", "assistant"))
            self.voice_button.configure(fg_color="#8B0000")  # Dark red instead of teal
            
            text = self.assistant.audio_manager.listen_for_speech()
            
            # Debug: print the recognized voice input
            print(f"[VOICE DEBUG] Recognized voice input: {text}")
            
            self.voice_button.configure(fg_color=UI_CONFIG["secondary_color"])
            
            if text:
                # Strip wake word if present
                text = text.strip()
                if text.lower().startswith('ultron '):
                    text = text[7:].strip()
                # Add user message directly without showing in input field
                self.add_message(text, "user")
                # Process message (voice input)
                self._process_message_async(text, "voice")
            else:
                # Add timeout message
                self.root.after(0, lambda: self.add_message("Listening timed out.", "assistant"))
        
        threading.Thread(target=listen, daemon=True).start()
    
    def _on_enter(self, event):
        """Handle enter key press"""
        self._send_message()
        return "break"
    
    def _on_shift_enter(self, event):
        """Handle shift+enter key press"""
        return None  # Allow new line
    
    def setup_hotword_detection(self):
        """Setup hotword detection"""
        def hotword_listener():
            try:
                porcupine = pvporcupine.create(
                    access_key=ACCESS_KEY,
                    keyword_paths=[KEYWORD_PATH]
                )
                
                pa = pyaudio.PyAudio()
                audio_stream = pa.open(
                    rate=porcupine.sample_rate,
                    channels=1,
                    format=pyaudio.paInt16,
                    input=True,
                    frames_per_buffer=porcupine.frame_length
                )
                
                while True:
                    pcm = audio_stream.read(porcupine.frame_length)
                    pcm_unpacked = struct.unpack_from("h" * porcupine.frame_length, pcm)
                    
                    keyword_index = porcupine.process(pcm_unpacked)
                    if keyword_index >= 0:
                        # Hotword detected
                        self.root.after(0, self._on_hotword_detected)
                
            except Exception as e:
                print(f"Hotword detection error: {e}")
        
        threading.Thread(target=hotword_listener, daemon=True).start()
    
    def _on_hotword_detected(self):
        """Handle hotword detection"""
        self.add_message("Hotword detected! Starting voice input...", "assistant")
        self._start_voice_input()
    
    def _on_closing(self):
        """Handle window closing"""
        self.assistant.alarm_manager.running = False
        self.root.destroy()
    
    def show_schedules_popup(self):
        """Show a beautiful popup window with all scheduled tasks"""
        try:
            # Close previous popup if open
            self.root.after(0, self._close_schedules_popup)
            # Hide voice overlay UI if present
            if self.voice_ui_frame is not None:
                self.voice_gif_animating = False
                self.voice_ui_frame.destroy()
                self.voice_ui_frame = None
            # Create popup window using CTk for better design
            popup = ctk.CTkToplevel(self.root)
            self.schedules_popup = popup
            print("[DEBUG] Created schedules popup and assigned to self.schedules_popup")
            popup.title("ULTRON - Scheduled Tasks")
            popup.geometry("600x500")
            popup.configure(fg_color=UI_CONFIG["background_color"])
            popup.resizable(False, False)
            
            # Set title bar color to match dark theme
            try:
                popup.attributes('-alpha', 0.95)  # Slight transparency for modern look
                # Set title bar color (this works on some systems)
                popup.configure(bg=UI_CONFIG["background_color"])
            except:
                pass
            
            # Center the popup
            popup.update_idletasks()
            x = (popup.winfo_screenwidth() // 2) - (600 // 2)
            y = (popup.winfo_screenheight() // 2) - (500 // 2)
            popup.geometry(f"600x500+{x}+{y}")
            
            # Make it stay on top
            popup.attributes('-topmost', True)
            popup.focus_force()
            
            # Main container
            main_frame = ctk.CTkFrame(popup, fg_color=UI_CONFIG["background_color"])
            main_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Header
            header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            header_frame.pack(fill="x", pady=(0, 15))
            
            # Title with icon
            title_label = ctk.CTkLabel(
                header_frame,
                text="📅 SCHEDULED TASKS",
                font=(UI_CONFIG["font_family"], 20, "bold"),
                text_color=UI_CONFIG["primary_color"]
            )
            title_label.pack()
            
            # Subtitle
            subtitle_label = ctk.CTkLabel(
                header_frame,
                text="Your upcoming events and reminders",
                font=(UI_CONFIG["font_family"], 12),
                text_color=UI_CONFIG["text_color"]
            )
            subtitle_label.pack(pady=(5, 0))
            
            # Separator
            separator = ctk.CTkFrame(header_frame, height=2, fg_color=UI_CONFIG["primary_color"])
            separator.pack(fill="x", pady=15)
            
            # Tasks container with CTk scrollable frame
            tasks_frame = ctk.CTkScrollableFrame(
                main_frame,
                fg_color=UI_CONFIG["surface_color"],
                corner_radius=15,
                height=350
            )
            tasks_frame.pack(fill="both", expand=True, padx=10)
            
            # Get schedules
            schedules = self.assistant.alarm_manager.get_schedules()
            
            if not schedules:
                # No tasks message
                no_tasks_label = ctk.CTkLabel(
                    tasks_frame,
                    text="No scheduled tasks found.\n\nTry scheduling something like:\n• 'schedule meeting on Friday at 3pm'\n• 'remind me in 2 days at 10am to call mom'",
                    font=(UI_CONFIG["font_family"], 14),
                    text_color=UI_CONFIG["text_color"],
                    justify="center"
                )
                no_tasks_label.pack(expand=True, pady=50)
            else:
                # Display each task
                for i, schedule in enumerate(schedules):
                    # Task container
                    task_frame = ctk.CTkFrame(
                        tasks_frame,
                        fg_color=UI_CONFIG["background_color"],
                        corner_radius=10
                    )
                    task_frame.pack(fill="x", pady=5, padx=10)
                    
                    # Task header
                    task_header = ctk.CTkFrame(task_frame, fg_color="transparent")
                    task_header.pack(fill="x", padx=15, pady=(10, 5))
                    
                    # Task number and time
                    time_str = schedule['time'].strftime("%I:%M %p")
                    date_str = schedule['time'].strftime("%B %d, %Y")
                    
                    task_number = ctk.CTkLabel(
                        task_header,
                        text=f"{i+1}.",
                        font=(UI_CONFIG["font_family"], 16, "bold"),
                        text_color=UI_CONFIG["secondary_color"],
                        width=30
                    )
                    task_number.pack(side="left")
                    
                    task_time = ctk.CTkLabel(
                        task_header,
                        text=f"{date_str} at {time_str}",
                        font=(UI_CONFIG["font_family"], 14, "bold"),
                        text_color=UI_CONFIG["primary_color"]
                    )
                    task_time.pack(side="left", padx=(10, 0))
                    
                    # Task ID
                    task_id = ctk.CTkLabel(
                        task_header,
                        text=f"ID: {schedule['id']}",
                        font=(UI_CONFIG["font_family"], 10),
                        text_color="#666666"
                    )
                    task_id.pack(side="right")
                    
                    # Task message
                    task_message = ctk.CTkLabel(
                        task_frame,
                        text=f"📝 {schedule['message']}",
                        font=(UI_CONFIG["font_family"], 12),
                        text_color=UI_CONFIG["text_color"],
                        wraplength=500,
                        justify="left"
                    )
                    task_message.pack(fill="x", padx=15, pady=(0, 10))
                    
                    # Cancel button for each task
                    cancel_button = ctk.CTkButton(
                        task_frame,
                        text="❌ Cancel",
                        font=(UI_CONFIG["font_family"], 10),
                        fg_color=UI_CONFIG["secondary_color"],
                        hover_color="#8B0000",
                        text_color=UI_CONFIG["text_color"],
                        corner_radius=8,
                        width=80,
                        height=25,
                        command=lambda idx=i+1: self._cancel_schedule_from_popup(idx, popup)
                    )
                    cancel_button.pack(side="right", padx=15, pady=(0, 10))
            
            # Footer
            footer_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            footer_frame.pack(fill="x", pady=(15, 0))
            
            # Close button
            close_button = ctk.CTkButton(
                footer_frame,
                text="Close",
                font=(UI_CONFIG["font_family"], 14, "bold"),
                fg_color=UI_CONFIG["primary_color"],
                hover_color="#008080",
                text_color=UI_CONFIG["background_color"],
                corner_radius=10,
                width=120,
                height=35,
                command=popup.destroy
            )
            close_button.pack()
            
            # Bind Enter key to close
            popup.bind('<Return>', lambda e: popup.destroy())
            popup.bind('<Escape>', lambda e: popup.destroy())
            
            # When popup closes, clear reference
            def on_popup_close(*args):
                if getattr(self, 'input_mode', None) == 'voice':
                    self._show_voice_ui("listen")
                print("[DEBUG] schedules_popup closed (on_popup_close)")
                self.schedules_popup = None
            popup.protocol("WM_DELETE_WINDOW", lambda: (popup.destroy(), on_popup_close()))
            popup.bind('<Destroy>', lambda e: on_popup_close())
            
        except Exception as e:
            print(f"Error showing schedules popup: {e}")
            # Fallback to simple messagebox
            try:
                schedules = self.assistant.alarm_manager.get_schedules()
                if schedules:
                    schedule_text = "\n".join([
                        f"{i+1}. {s['time'].strftime('%Y-%m-%d %I:%M %p')} - {s['message']}"
                        for i, s in enumerate(schedules)
                    ])
                    messagebox.showinfo("Scheduled Tasks", schedule_text)
                else:
                    messagebox.showinfo("Scheduled Tasks", "No scheduled tasks found.")
            except:
                pass
    
    def _close_schedules_popup(self):
        if hasattr(self, 'schedules_popup') and self.schedules_popup is not None:
            try:
                if self.schedules_popup.winfo_exists():
                    print("[DEBUG] Closing schedules popup...")
                    self.schedules_popup.destroy()
                else:
                    print("[DEBUG] schedules_popup reference exists but window does not.")
            except Exception as e:
                print(f"[DEBUG] Exception while closing schedules popup: {e}")
            self.schedules_popup = None
    
    def show_success_popup(self, title: str, message: str):
        """Show a beautiful success popup window with the same UI theme"""
        try:
            # Create popup window using CTk for better design
            popup = ctk.CTkToplevel(self.root)
            popup.title(f"ULTRON - {title}")
            popup.geometry("400x300")
            popup.configure(fg_color=UI_CONFIG["background_color"])
            popup.resizable(False, False)
            
            # Set icon - same as main window
            try:
                popup.iconbitmap("ult.ico")
            except:
                pass
            
            # Set title bar color to match dark theme
            try:
                popup.attributes('-alpha', 0.95)  # Slight transparency for modern look
                # Set title bar color (this works on some systems)
                popup.configure(bg=UI_CONFIG["background_color"])
            except:
                pass
            
            # Center the popup
            popup.update_idletasks()
            x = (popup.winfo_screenwidth() // 2) - (400 // 2)
            y = (popup.winfo_screenheight() // 2) - (300 // 2)
            popup.geometry(f"400x300+{x}+{y}")
            
            # Make it stay on top
            popup.attributes('-topmost', True)
            popup.focus_force()
            
            # Main container
            main_frame = ctk.CTkFrame(popup, fg_color=UI_CONFIG["background_color"])
            main_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Success icon
            success_icon = ctk.CTkLabel(
                main_frame,
                text="✅",
                font=(UI_CONFIG["font_family"], 48),
                text_color=UI_CONFIG["primary_color"]
            )
            success_icon.pack(pady=(20, 15))
            
            # Title
            title_label = ctk.CTkLabel(
                main_frame,
                text=title,
                font=(UI_CONFIG["font_family"], 18, "bold"),
                text_color=UI_CONFIG["primary_color"]
            )
            title_label.pack(pady=(0, 15))
            
            # Message
            message_label = ctk.CTkLabel(
                main_frame,
                text=message,
                font=(UI_CONFIG["font_family"], 12),
                text_color=UI_CONFIG["text_color"],
                wraplength=300,
                justify="center"
            )
            message_label.pack(pady=(0, 25))
            
            # Separator
            separator = ctk.CTkFrame(main_frame, height=2, fg_color=UI_CONFIG["primary_color"])
            separator.pack(fill="x", pady=(0, 20))
            
            # OK button
            ok_button = ctk.CTkButton(
                main_frame,
                text="OK",
                font=(UI_CONFIG["font_family"], 14, "bold"),
                fg_color=UI_CONFIG["primary_color"],
                hover_color="#008080",
                text_color=UI_CONFIG["background_color"],
                corner_radius=10,
                width=100,
                height=35,
                command=popup.destroy
            )
            ok_button.pack()
            
            # Bind Enter key to close
            popup.bind('<Return>', lambda e: popup.destroy())
            popup.bind('<Escape>', lambda e: popup.destroy())
            
            # Auto-close after 3 seconds
            popup.after(3000, popup.destroy)
            
        except Exception as e:
            print(f"Error showing success popup: {e}")
            # Fallback to simple messagebox
            try:
                messagebox.showinfo(title, message)
            except:
                pass
    
    def _cancel_schedule_from_popup(self, schedule_id_or_index, popup):
        """Cancel a schedule from the popup window by ID or index"""
        try:
            schedules = self.assistant.alarm_manager.get_schedules()
            # Try to match by ID first
            for sched in schedules:
                if sched['id'] == schedule_id_or_index:
                    if self.assistant.alarm_manager.remove_schedule(schedule_id_or_index):
                        self.show_success_popup("Success", f"✅ Cancelled schedule ID: {schedule_id_or_index}")
                popup.destroy()
                self.show_schedules_popup()
                return
            # If not found by ID, try as 1-based index
            if 1 <= schedule_id_or_index <= len(schedules):
                real_id = schedules[schedule_id_or_index - 1]['id']
                if self.assistant.alarm_manager.remove_schedule(real_id):
                    self.show_success_popup("Success", f"✅ Cancelled schedule #{schedule_id_or_index} (ID: {real_id})")
                    popup.destroy()
                    self.show_schedules_popup()
                    return
            messagebox.showerror("Error", f"❌ Schedule ID or index {schedule_id_or_index} not found.")
        except Exception as e:
            messagebox.showerror("Error", f"❌ Error cancelling schedule: {e}")
    
    def run(self):
        """Run the GUI"""
        self.root.mainloop()

    def add_thinking_placeholder(self):
        """Add a thinking placeholder with blinking dots"""
        # Remove any existing placeholder
        for widget in self.chat_frame.winfo_children():
            if hasattr(widget, 'is_placeholder'):
                widget.destroy()
        
        # Create thinking placeholder
        self.thinking_placeholder = ctk.CTkLabel(
            self.chat_frame,
            text="Ultron: ...",
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]),
            fg_color=UI_CONFIG["surface_color"],
            text_color=UI_CONFIG["secondary_color"],
            corner_radius=12,
            justify="left",
            anchor="w",
            wraplength=600,
            padx=12,
            pady=8
        )
        self.thinking_placeholder.is_placeholder = True
        self.thinking_placeholder.pack(anchor="w", pady=4, padx=20, fill="x")
        
        # Scroll to bottom
        self.chat_frame._parent_canvas.yview_moveto(1.0)
        self.root.after(10, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))
    
    def remove_thinking_placeholder(self):
        """Remove the thinking placeholder"""
        if hasattr(self, 'thinking_placeholder') and self.thinking_placeholder.winfo_exists():
            self.thinking_placeholder.destroy()
    
    def animate_typing(self, text):
        """Animate typing effect for responses"""
        # Remove any existing placeholder
        self.remove_thinking_placeholder()
        
        # Create message label for typing animation
        message_label = ctk.CTkLabel(
            self.chat_frame,
            text="Ultron: ",
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]),
            fg_color="transparent",
            text_color=UI_CONFIG["secondary_color"],
            wraplength=600,
            justify="left",
            anchor="w"
        )
        message_label.pack(fill="x", pady=5, padx=20)
        message_label.bind("<Button-3>", lambda e, txt=f"Ultron: {text}": self._show_context_menu(e, txt))
        
        # Typewriter effect
        def type_text(index=0):
            if index < len(text):
                current_text = f"Ultron: {text[:index+1]}"
                message_label.configure(text=current_text)
                # Scroll to bottom
                self.chat_frame._parent_canvas.yview_moveto(1.0)
                # Schedule next character
                self.root.after(30, lambda: type_text(index + 1))
        
        # Start the typewriter effect
        type_text()

    def _on_focus_in(self, event):
        """Handle focus in event"""
        current_text = self.text_input.get("1.0", "end-1c").strip()
        if current_text == "Command to ULTRON..." and self.placeholder_shown:
            self.text_input.delete("1.0", "end")
            self.text_input.configure(text_color=UI_CONFIG["text_color"])
            self.placeholder_shown = False

    def _on_focus_out(self, event):
        """Handle focus out event"""
        current_text = self.text_input.get("1.0", "end-1c").strip()
        if not current_text and not self.placeholder_shown:
            self.text_input.insert("1.0", "Command to ULTRON...")
            self.text_input.configure(text_color="#666666")
            self.placeholder_shown = True

    def _on_key_press(self, event):
        """Handle key press event"""
        if self.placeholder_shown:
            current_text = self.text_input.get("1.0", "end-1c").strip()
            if current_text == "Command to ULTRON...":
                self.text_input.delete("1.0", "end")
                self.text_input.configure(text_color=UI_CONFIG["text_color"])
                self.placeholder_shown = False

    def show_song_selection(self, songs):
        """Display a modern clickable list of songs with Play buttons in the chat area."""
        self.last_spotify_search_results = songs  # Store for text-based selection
        if not songs:
            self.add_message("No songs found.", "assistant")
            return
        # Container frame for the song list
        song_frame = ctk.CTkFrame(self.chat_frame, fg_color=UI_CONFIG["surface_color"], corner_radius=15)
        song_frame.pack(fill="x", pady=10, padx=20)
        # Title
        title_label = ctk.CTkLabel(song_frame, text="Select a song to play:", font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]+2, "bold"), text_color=UI_CONFIG["primary_color"], fg_color="transparent")
        title_label.pack(anchor="w", pady=(5, 10))
        # List songs with Play buttons
        for song in songs:
            row = ctk.CTkFrame(song_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            info = f"{song['index']}. {song['name']} - {song['artist']} (Album: {song['album']})"
            info_label = ctk.CTkLabel(row, text=info, font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]), text_color=UI_CONFIG["text_color"], fg_color="transparent", wraplength=400, anchor="w", justify="left")
            info_label.pack(side="left", padx=(0, 10), fill="x", expand=True)
            play_btn = ctk.CTkButton(row, text="Play", font=(UI_CONFIG["font_family"], 11, "bold"), fg_color=UI_CONFIG["secondary_color"], hover_color="#8B0000", text_color=UI_CONFIG["background_color"], corner_radius=10, width=50, height=28, command=lambda uri=song['uri'], name=song['name'], artist=song['artist']: self._play_selected_song(uri, name, artist))
            play_btn.pack(side="right")
        # Scroll to bottom
        self.chat_frame._parent_canvas.yview_moveto(1.0)
        self.root.after(10, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))

    def _play_selected_song(self, uri, name, artist):
        """Play the selected song on Spotify and update chat."""
        spotify_control = importlib.import_module('spotify_control')
        result = spotify_control.play_song_by_uri(uri)
        if result:
            self.add_message(f"Now playing '{name}' by {artist} on Spotify.", "assistant")
        else:
            self.add_message(f"Could not play '{name}' by {artist}' on Spotify. Make sure Spotify is open and you have an active device.", "assistant")

    def _toggle_input_mode(self):
        """Toggle between voice and text input modes"""
        try:
            if self.input_mode == "voice":
                self.input_mode = "text"
            else:
                self.input_mode = "voice"
            self._update_input_mode()
            if self.input_mode == "voice":
                self._show_voice_ui("listen")
                self._start_voice_listen_loop()
        except Exception as e:
            print(f"Error in _toggle_input_mode: {e}")
            import traceback
            traceback.print_exc()

    def _update_input_mode(self):
        """Update the UI based on the current input mode"""
        try:
            if self.input_mode == "voice":
                # Hide chat and input area, show only header and toggle button, and immersive GIF
                if hasattr(self, 'chat_container'):
                    self.chat_container.pack_forget()
                if hasattr(self, 'input_container'):
                    self.input_container.pack_forget()
                if hasattr(self, 'header_frame'):
                    self.header_frame.pack(fill="x", padx=0, pady=0)
                # Hide avatar/logo in header
                if hasattr(self, 'avatar_label'):
                    self.avatar_label.grid_remove()
                self._show_voice_ui("listen")
                if not self.listening:
                    self._start_voice_listen_loop()
                # Always place toggle button at top right of header
                self.toggle_input_button.place_forget()
                self.toggle_input_button.master = self.header_frame
                self.toggle_input_button.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=28)
                self.toggle_input_button.lift()
                self.toggle_input_button.configure(text="Switch to Text")
            else:
                # Show chat and input area, restore normal UI
                if self.voice_ui_frame is not None:
                    self.voice_gif_animating = False
                    self.voice_ui_frame.destroy()
                    self.voice_ui_frame = None
                if hasattr(self, 'chat_container'):
                    self.chat_container.pack(fill="both", expand=True, padx=20, pady=(10, 0))
                if hasattr(self, 'input_container'):
                    self.input_container.pack(fill="x", padx=20, pady=10)
                if hasattr(self, 'header_frame'):
                    self.header_frame.pack(fill="x", padx=0, pady=0)
                # Show avatar/logo in header
                if hasattr(self, 'avatar_label'):
                    self.avatar_label.grid()
                self.text_input.pack(side="left", fill="both", expand=True, padx=(0, 10))
                self.send_button.pack(side="left", padx=(0, 5))
                self.voice_button.pack(side="left")
                # Always place toggle button at top right of header
                self.toggle_input_button.place_forget()
                self.toggle_input_button.master = self.header_frame
                self.toggle_input_button.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=28)
                self.toggle_input_button.lift()
                self.toggle_input_button.configure(text="Switch to Voice")
                self.listening = False
        except Exception as e:
            print(f"Error in _update_input_mode: {e}")
            import traceback
            traceback.print_exc()

    def _show_voice_ui(self, state="listen"):
        """Show the immersive voice UI with the appropriate image (listen or process)"""
        # Remove old voice UI if present
        if self.voice_ui_frame is not None:
            self.voice_ui_frame.destroy()
            self.voice_ui_frame = None
        # Hide chat and input area
        if hasattr(self, 'chat_container'):
            self.chat_container.pack_forget()
        if hasattr(self, 'input_container'):
            self.input_container.pack_forget()
        if hasattr(self, 'header_frame'):
            self.header_frame.pack(fill="x", padx=0, pady=0)
        # Create a new frame for the animation or image
        self.voice_ui_frame = ctk.CTkFrame(self.root, fg_color=UI_CONFIG["background_color"])
        self.voice_ui_frame.place(relx=0.5, rely=0.5, anchor="center")
        if state == "listen":
            img = Image.open(self.listen_img_path)
        else:
            img = Image.open(self.process_img_path)
        img = img.resize((500, 500), Image.Resampling.LANCZOS)
        self.voice_img = CTkImage(light_image=img, dark_image=img, size=(500, 500))
        self.voice_gif_label = ctk.CTkLabel(self.voice_ui_frame, image=self.voice_img, text="")
        self.voice_gif_label.pack(expand=True)
        # Place the toggle button in the header (top right)
        self.toggle_input_button.place_forget()
        self.toggle_input_button.master = self.header_frame
        self.toggle_input_button.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=28)
        self.toggle_input_button.lift()
        self.toggle_input_button.configure(text="Switch to Text")

    def _load_and_animate_gif(self, gif_path):
        """Load and animate a GIF in the center of the window"""
        if self.voice_gif_label is not None:
            self.voice_gif_label.destroy()
        self.voice_gif_frames = []
        self.voice_gif_index = 0
        self.voice_gif_animating = True
        # Load frames
        try:
            gif = Image.open(gif_path)
            while True:
                frame_img = gif.copy().convert("RGBA")
                frame = CTkImage(light_image=frame_img, dark_image=frame_img, size=frame_img.size)
                self.voice_gif_frames.append(frame)
                gif.seek(len(self.voice_gif_frames))
        except EOFError:
            pass
        if not self.voice_gif_frames:
            return
        self.voice_gif_label = ctk.CTkLabel(self.voice_ui_frame, image=self.voice_gif_frames[0], text="")
        self.voice_gif_label.pack(expand=True)
        self._animate_gif_frame()

    def _animate_gif_frame(self):
        if not self.voice_gif_animating or not self.voice_gif_frames:
            return
        self.voice_gif_label.configure(image=self.voice_gif_frames[self.voice_gif_index])
        self.voice_gif_index = (self.voice_gif_index + 1) % len(self.voice_gif_frames)
        self.root.after(60, self._animate_gif_frame)

    def _safe_after(self, delay, func):
        """Safely schedule a function to run on the main thread using self.root.after only."""
        import threading
        try:
            if self.root.winfo_exists():
                self.root.after(delay, func)
        except Exception as e:
            print(f"[ThreadSafe] Error in _safe_after: {e}")

    def _start_voice_listen_loop(self):
        """Continuously listen for speech and swap GIFs as needed (thread-safe)"""
        if self.input_mode != "voice":
            return
        self.listening = True
        def listen_loop():
            while self.input_mode == "voice" and self.listening:
                # UI update: show listening GIF (must be on main thread)
                self._safe_after(0, lambda: self._show_voice_ui("listen"))
                # Blocking: listen for speech (background thread)
                text = self.assistant.audio_manager.listen_for_speech()
                if text and self.input_mode == "voice":
                    self.listening = False
                    # UI update: show processing GIF (main thread)
                    self._safe_after(0, lambda: self._show_voice_ui("process"))
                    # Processing in a background thread
                    def process():
                        try:
                            response = self.assistant.process_message(text, input_mode="voice")
                            print(f"[VOICE DEBUG] Processing complete, response: {response[:50]}...")
                            
                            # Check if music is playing before attempting to speak
                            if self.assistant.music_player.is_playing():
                                print("[VOICE DEBUG] Music is playing, skipping TTS")
                            else:
                                print("[VOICE DEBUG] Starting TTS for voice response")
                                self.assistant.audio_manager.speak_async(response)
                                
                            # After processing, return to listening (UI update on main thread)
                            if self.input_mode == "voice":
                                def resume_listen():
                                    self.listening = True
                                    self._show_voice_ui("listen")
                                    self._start_voice_listen_loop()
                                self._safe_after(3000, resume_listen)  # Wait 3 seconds to allow TTS to complete
                        except Exception as e:
                            print(f"[VOICE DEBUG] Error in voice processing: {e}")
                            import traceback
                            traceback.print_exc()
                    import threading
                    threading.Thread(target=process, daemon=True).start()
                    break
        import threading
        threading.Thread(target=listen_loop, daemon=True).start()

    def test_voice_mode_features(self):
        """Test all major features in voice mode by simulating voice input and logging results."""
        test_cases = [
            ("email vishu that this is a test mail from voice mode", "Email"),
            ("whatsapp vipanshu that this is a test WhatsApp message from voice mode", "WhatsApp"),
            ("search test.txt in downloads", "File Search"),
            ("create file test_voice.txt in desktop", "File Create"),
            ("delete test_voice.txt in desktop", "File Delete"),
            ("set alarm for 3:30 pm", "Alarm"),
            ("schedule meeting on friday at 3pm", "Schedule"),
            ("take a screenshot", "Screenshot"),
            ("take a photo", "Camera"),
            ("start screen recording", "Screen Recording Start"),
            ("stop screen recording", "Screen Recording Stop"),
            ("open notepad", "Open App"),
        ]
        print("\n[VOICE MODE FEATURE TESTS]\n--------------------------")
        for msg, feature in test_cases:
            print(f"\n[TEST] {feature}: '{msg}'")
            result = self.assistant.process_message(msg, input_mode="voice")
            print(f"[RESULT] {result}")

    # --- ADDED: Handle Ultron termination ---
    def _handle_terminate_ultron(self, message: str) -> str:
        if self.pending_termination and message.strip().lower() == "terminate":
            if self.gui:
                self.audio_manager.speak_async("Goodbye sir.")
                import threading
                def close_gui():
                    import time
                    time.sleep(1.2)
                    self.gui.root.after(0, self.gui.root.destroy)
                threading.Thread(target=close_gui, daemon=True).start()
            self.pending_termination = False
            return "Goodbye sir."
        if message.strip().lower() in ["terminate yourself", "terminate ultron", "close ultron", "shutdown ultron", "exit ultron", "band ho jao", "khatam ho jao"]:
            self.pending_termination = True
            return 'Are you sure you want to terminate me?'    # --- END ADDED ---

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main function"""
    try:
        app = AssistantGUI()
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        messagebox.showerror("Error", f"Failed to start Ultron Assistant: {e}")

if __name__ == "__main__":
    try:
        # Suppress pygame banner and print custom activation message
        with contextlib.redirect_stdout(open(os.devnull, 'w')):
            import pygame
        print("✅ ULTRON activated...")
        main()
    except KeyboardInterrupt:
        print("\n🤖 ULTRON Shutting down. Goodbye! 👋")
