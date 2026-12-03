#!/usr/bin/env python3
"""
Ultron Assistant - Complete Launcher
"""

import sys
import os
import threading
import subprocess
import time
import psutil

def is_ultron_running():
    """Check if Ultron Assistant is already running"""
    try:
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = proc.info['cmdline']
                if cmdline and len(cmdline) > 1:
                    if ('ultron_assistant_v2.py' in cmdline[1] or 
                        'ultron_assistant.py' in cmdline[1]):
                        return True
            except:
                continue
        return False
    except:
        return False

def launch_assistant():
    """Launch the Ultron Assistant"""
    try:
        if is_ultron_running():
            print("⚠️ I'm already up sir ! ⚠️")
            return False
        
        print("🚀 System Warming Up...")
        subprocess.Popen([sys.executable, "ultron_assistant_v2.py"])
        print("✅ ULTRON activated...")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def hotword_detection():
    """Hotword detection thread"""
    try:
        import pvporcupine
        import pyaudio
        import struct
        
        ACCESS_KEY = "your_porcupine_access_key_here"
        KEYWORD_PATH = "ULTRON_en_windows_v3_0_0.ppn"
        
        if not os.path.exists(KEYWORD_PATH):
            print(f"❌ {KEYWORD_PATH} not found!")
            return
        
        porcupine = pvporcupine.create(access_key=ACCESS_KEY, keyword_paths=[KEYWORD_PATH])
        pa = pyaudio.PyAudio()
        audio_stream = pa.open(rate=porcupine.sample_rate, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=porcupine.frame_length)
        
        print("Activate ULTRON by saying 'Hey Ultron'...")
        
        while True:
            try:
                pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
                pcm_unpacked = struct.unpack_from("h" * porcupine.frame_length, pcm)
                result = porcupine.process(pcm_unpacked)
                
                if result >= 0:
                    print("Hello Sir! I'm up...")
                    launch_assistant()
                    print("🎤 Resuming...")
                    
            except Exception as e:
                continue
                
    except ImportError:
        print("❌ Missing pvporcupine or pyaudio")
    except Exception as e:
        print(f"❌ Hotword error: {e}")

def main():
    print("🤖 ULTRON LAUNCHER")
    print("=" * 40)
    print("💡 Say 'Hey Ultron' or press Enter to launch")
    print()
    
    # Start hotword detection
    hotword_thread = threading.Thread(target=hotword_detection, daemon=True)
    hotword_thread.start()
    
    try:
        while True:
            user_input = input("Press Enter to launch (or 'abort'): ").strip().lower()
            if user_input in ['abort', 'exit', 'a']:
                break
            elif user_input == '':
                launch_assistant()
    except KeyboardInterrupt:
        pass
    
    print("👋 Goodbye!")

if __name__ == "__main__":
    main() 