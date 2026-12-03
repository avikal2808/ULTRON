@echo off
title Build Ultron Assistant Executable
color 0A

echo.
echo ========================================
echo    BUILDING ULTRON ASSISTANT EXE
echo ========================================
echo.
echo This will create a single executable file
echo that includes everything needed to run Ultron.
echo.
echo Building may take several minutes...
echo ========================================
echo.

REM Clean previous builds
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del "*.spec"

REM Build the executable
pyinstaller --onefile --console --icon=ult.ico --name=UltronAssistant --add-data "ultron_assistant_v2.py;." --add-data "ULTRON_en_windows_v3_0_0.ppn;." --add-data "ult.ico;." --add-data "ult.png;." --add-data "ultron.png;." --add-data "config.py;." --add-data "TF002.WAV;." --add-data "ultron_song_preview.mp3;." --hidden-import pvporcupine --hidden-import pyaudio --hidden-import speech_recognition --hidden-import pyttsx3 --hidden-import customtkinter --hidden-import PIL --hidden-import requests --hidden-import pygame --hidden-import vlc --hidden-import psutil --hidden-import playsound --hidden-import urllib3 --hidden-import python-dateutil --hidden-import typing_extensions ultron_launcher.py

echo.
echo ========================================
echo    BUILD COMPLETE!
echo ========================================
echo.
if exist "dist\UltronAssistant.exe" (
    echo ✅ Executable created successfully!
    echo 📁 Location: dist\UltronAssistant.exe
    echo.
    echo 🚀 You can now run UltronAssistant.exe directly!
    echo 💡 It includes both hotword detection and the main app.
    echo.
    echo Press any key to open the dist folder...
    pause >nul
    start dist
) else (
    echo ❌ Build failed! Check the error messages above.
    echo.
    echo Common issues:
    echo - Make sure all required files are present
    echo - Check that PyInstaller is installed: pip install pyinstaller
    echo - Ensure all dependencies are installed: pip install -r requirements_v2.txt
)

echo.
pause 