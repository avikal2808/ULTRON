# ULTRON - Advanced AI Assistant

![ULTRON Logo](ult.png)

**System Intelligence by Avikal Pandey and Vipanshu Mittal**

---

## 📖 Overview

ULTRON is a sophisticated, voice-activated AI assistant for your desktop. Inspired by the witty and powerful character from Marvel, this version of ULTRON is designed to be a helpful, friendly, and highly capable companion. It combines a sleek, modern graphical user interface with powerful backend AI to help you with a wide range of tasks, from opening applications and managing your schedule to general conversation.

ULTRON is activated by the hotword "Ultron" and can be interacted with via voice or text.

## ✨ Features

ULTRON comes packed with a variety of features to streamline your workflow and daily tasks:

- **🗣️ Voice and Text Interaction:**
  - **Hotword Detection:** Always listening for the "Ultron" wake word, powered by Picovoice Porcupine.
  - **Speech-to-Text:** High-quality speech recognition to accurately transcribe your commands.
  - **Text-to-Speech:** A natural-sounding voice for ULTRON's responses.
  - **Text Input:** A familiar chat interface for typed commands.

- **🧠 Intelligent Conversation:**
  - Powered by `openai/gpt-4o` through the OpenRouter API for witty, context-aware, and intelligent responses.
  - A unique personality modeled after a helpful, cheeky version of Marvel's Ultron.

- **🖥️ System & App Control:**
  - **Application Launcher:** Opens any application on your system with a simple command (e.g., "Open Chrome").
  - Supports standard executables (`.exe`), Windows apps (`microsoft.windows.camera:`), and command-line tools.
  - Easily configurable via the `apps.json` file.

- **📅 Productivity Tools:**
  - **Alarm Manager:** Set alarms with custom messages (e.g., "Set an alarm for 7 AM to wake up").
  - **Schedule Manager:** Schedule reminders and tasks, which are displayed in a dedicated popup.

- **🌦️ Real-time Information:**
  - **Weather Service:** Get current weather updates for any location.

- **🎵 Media Control:**
  - **Music Player:** Search for and play music tracks. Includes controls for play, pause, resume, and stop.

- ** sleek GUI:**
  - Built with `customtkinter` for a modern, dark-themed aesthetic.
  - Real-time chat interface with animated, typewriter-style responses.
  - Visual feedback for listening, thinking, and speaking states.

## 🚀 Upcoming Features

ULTRON is an ever-evolving project. Here are some features planned for the future:

- **Advanced File System Operations:** Create, delete, and search for files using voice commands.
- **Deeper Integrations:** Connect with services like Spotify, Google Calendar, and more.
- **GUI-based Configuration:** A settings panel to manage API keys and app paths without editing files directly.
- **Enhanced Customization:** More options to tweak ULTRON's voice, personality, and appearance.
- **Plugin System:** Allow developers to create and share their own feature extensions.

## 🛠️ Tech Stack

ULTRON is built with a powerful combination of Python libraries and external APIs:

-   **Core Language:** Python 3
-   **GUI:** `customtkinter`, `tkinter`, `Pillow`
-   **AI & Natural Language Processing:**
    -   **Hotword Engine:** `pvporcupine`
    -   **Speech Recognition:** `speechrecognition` (using Google Speech Recognition API)
    -   **Speech Synthesis:** `pyttsx3`
    -   **Language Model:** `openai/gpt-4o` via OpenRouter API
-   **Audio & Media:** `pyaudio`, `playsound`, `pygame`, `python-vlc`
-   **API & Web:** `requests`

## ⚙️ Setup and Installation

Follow these steps to get ULTRON running on your system.

**1. Clone the Repository**
```bash
git clone https://github.com/your-username/ultron-assistant.git
cd ultron-assistant
```

**2. Install Dependencies**
Ensure you have Python 3.8+ installed. Then, install all required packages using the `requirements_v2.txt` file.
```bash
pip install -r requirements_v2.txt
```

**3. Configure API Keys**
Open `ultron_assistant_v2.py` in a text editor and fill in your unique API keys:
-   `ACCESS_KEY`: Your Picovoice Porcupine access key for hotword detection.
-   `OPENROUTER_API_KEY`: Your OpenRouter API key for the conversational AI.

**4. Customize Applications**
Open `apps.json` to add, remove, or modify the applications ULTRON can open. Replace `"YourName"` with your actual Windows username for paths like VS Code and Spotify.
```json
{
  "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "vscode": "C:\\Users\\YourName\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"
}
```

**5. Run ULTRON**
Execute the main script to launch the assistant.
```bash
python ultron_assistant_v2.py
```

## 💬 Usage

-   **Activate:** Simply say the hotword **"Ultron"** out loud.
-   **Voice Command:** Once activated, the UI will indicate it's listening. State your command, such as "What's the weather like today?" or "Open Notepad".
-   **Text Command:** Type your message into the input box at the bottom and press Enter.

---

This project is a demonstration of **System Intelligence by Avikal Pandey and Vipanshu Mittal**. 
