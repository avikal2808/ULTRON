# ULTRON - Advanced AI Assistant

<p align="center">
  <img src="ult.png" alt="ULTRON Logo" width="250">
</p>


> [!CAUTION]
> **Repository Disclaimer:** Not all project files are included in this repository due to privacy and security concerns. This project contains private API keys that could compromise security if exposed publicly. Please refer to the setup instructions to configure your own API keys for full functionality.

## 📖 Overview

ULTRON is a sophisticated, voice-activated AI assistant for your desktop. Inspired by the witty and powerful character from Marvel, this version of ULTRON is designed to be a helpful, friendly, and highly capable companion. It combines a sleek, modern graphical user interface with powerful backend AI to help you with a wide range of tasks, from opening applications and managing your schedule to general conversation.

ULTRON is activated by the hotword "Ultron" and can be interacted with via voice or text.

## ✨ Features

ULTRON comes packed with a variety of features to streamline your workflow and daily tasks:

### Core Capabilities
- **🗣️ Voice and Text Interaction:**
  - **Hotword Detection:** Always listening for the "Ultron" wake word, powered by Picovoice Porcupine.
  - **Speech-to-Text:** High-quality speech recognition to accurately transcribe your commands using Speech Recognition API.
  - **Text-to-Speech:** A natural-sounding voice for ULTRON's responses.
  - **Voice Input:** One-click voice activation for quick interactions.
  - **Text Input:** A familiar chat interface for typed commands with support for Shift+Enter for multi-line input.

- **🧠 Intelligent Conversation:**
  - Powered by `openai/gpt-4o` through the OpenRouter API for witty, context-aware, and intelligent responses.
  - A unique personality modeled after a helpful, cheeky version of Marvel's Ultron.
  - Advanced natural language processing with conversation history management.
  - Context-aware responses for more meaningful interactions.

- **🖥️ System & App Control:**
  - **Application Launcher:** Opens any application on your system with a simple command (e.g., "Open Chrome").
  - Supports standard executables (`.exe`), Windows apps (`microsoft.windows.camera:`), and command-line tools.
  - Easily configurable via the `apps.json` file.
  - Get system information and control various system functions.

### Smart Features
- **📅 Productivity Tools:**
  - **Alarm & Reminder System:** Set alarms with custom messages (e.g., "Set an alarm for 7 AM to wake up").
  - **Absolute and Relative Time Parsing:** Supports flexible time formats.
  - **Recurring Alarms Support:** Set repeating alarms for daily tasks.
  - **Schedule Manager:** Schedule reminders and tasks, which are displayed in a dedicated popup.
  - **Popup Notifications:** Visual alerts for alarms and reminders.

- **🌦️ Real-time Information:**
  - **Weather Service:** Get current weather updates and forecasts for any location.
  - **Weather Integration:** Real-time weather data powered by OpenWeatherMap API.

- **🎵 Media Control:**
  - **Music Player:** Search for and play music tracks.
  - **Playback Controls:** Play, pause, resume, and stop music.
  - **Playlist Management:** Manage playlists and queues.
  - **Service Integration:** Integrates with music services.

### Advanced UI
- **✨ Sleek GUI:**
  - Built with `customtkinter` for a modern, dark-themed aesthetic.
  - **Responsive Design:** Adapts to different screen sizes.
  - **Chat Interface:** Modern chat bubbles with timestamps and typewriter-style responses.
  - **Visual Feedback:** Real-time status updates for listening, thinking, and speaking states.
  - **Quick Actions:** Sidebar with common functions:
    - ⏰ **Alarms**: Manage alarms and reminders
    - 🌤️ **Weather**: Check weather conditions
    - 🎵 **Music**: Control music playback
    - ⚙️ **Settings**: Configure preferences
    - ℹ️ **Help**: Get assistance
  - **Status Indicators:** Real-time status updates throughout interactions.

- **🎨 UI Design:**
  - **Color Scheme:**
    - **Primary**: Teal (#00FFD0) - For user interactions
    - **Secondary**: Red (#FF003C) - For assistant responses
    - **Background**: Dark (#101014) - Main background
    - **Surface**: Darker (#18181c) - UI elements
  - **Typography:**
    - **Font**: Consolas (monospace)
    - **Sizes**: 13px base, 24px for titles
    - **Weights**: Regular and bold
  - **Layout:**
    - **Header**: Avatar, title, and status
    - **Chat Area**: Scrollable message history
    - **Input Area**: Text input and voice button
    - **Sidebar**: Quick action buttons

## 🏗️ Architecture

### Core Components

#### AudioManager
- Handles text-to-speech and speech recognition
- Provides async speech processing
- Timeout and phrase length limits

#### AlarmManager
- Manages alarms and scheduled reminders
- Background thread for checking triggers
- Popup notifications for alerts
- Supports custom alarm sounds
- Handles absolute and relative time parsing

#### MusicPlayer
- Controls music playback
- Integrates with music services
- Full playback controls (play, pause, resume, stop)

#### WeatherService
- Fetches weather data from APIs
- Provides current conditions and forecasts
- Location-based weather information
- Real-time data updates

#### AIAssistant
- Main assistant logic
- Processes user messages
- Integrates with AI services
- Manages conversation history
- Context-aware response generation

#### AssistantGUI
- Modern GUI implementation
- Chat interface with bubbles
- Responsive design
- Voice input integration
- Real-time status updates

### Design Patterns
- **Modular Architecture:** Each component is self-contained
- **Async Processing:** Non-blocking operations
- **Event-Driven:** Responsive to user interactions
- **Thread-Safe:** Proper threading for background tasks

## 🛠️ Tech Stack

ULTRON is built with a powerful combination of Python libraries and external APIs:

-   **Core Language:** Python 3.8+
-   **GUI:** `customtkinter`, `tkinter`, `Pillow`
-   **AI & Natural Language Processing:**
    -   **Hotword Engine:** `pvporcupine` (Picovoice Porcupine)
    -   **Speech Recognition:** `speechrecognition` (using Speech Recognition API)
    -   **Speech Synthesis:** `pyttsx3`
    -   **Language Model:** `openai/gpt-4o` via OpenRouter API
-   **Audio & Media:** `pyaudio`, `playsound`, `pygame`, `python-vlc`
-   **API & Web:** `requests`

## ⚙️ Setup and Installation

Follow these steps to get ULTRON running on your system.

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (primary support)
- Microphone and speakers

### Setup Instructions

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
```python
# Porcupine for wake word detection
ACCESS_KEY = "your_porcupine_key"

# OpenRouter API for AI responses
OPENROUTER_API_KEY = "your_openrouter_key"

# Weather API for weather data
WEATHER_API_KEY = "your_weather_api_key"
```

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

### Starting the Assistant
- Run the main script to launch the GUI
- The assistant will start listening for the "Ultron" wake word
- Use the voice button or type to interact

### Voice Commands
-   **Activate:** Simply say the hotword **"Ultron"** out loud.
-   **Voice Command:** Once activated, the UI will indicate it's listening. State your command, such as:
    - "What's the weather like today?" - Get weather information
    - "Open Notepad" - Launch applications
    - "Set alarm for 7 AM" - Create alarms
    - "Play music" - Control music playback
    - "What time is it?" - Get system information

### Text Commands
- Type your message into the input box at the bottom and press Enter
- Use Shift+Enter for multi-line input
- Direct text input for any command ULTRON supports

### Quick Actions
Use the sidebar buttons for:
- ⏰ **Alarms**: Manage alarms and reminders
- 🌤️ **Weather**: Check weather conditions
- 🎵 **Music**: Control music playback
- ⚙️ **Settings**: Configure preferences
- ℹ️ **Help**: Get assistance

## 🔧 Configuration

### UI Customization
```python
UI_CONFIG = {
    "theme": "dark",
    "primary_color": "#00FFD0",
    "secondary_color": "#FF003C",
    "background_color": "#101014",
    "surface_color": "#18181c",
    "text_color": "#FFFFFF",
    "font_family": "Consolas",
    "font_size": 13,
    "window_width": 800,
    "window_height": 700
}
```

## 🚀 Advanced Features

### Hotword Detection
- Uses Porcupine for wake word detection
- Customizable wake word ("Ultron")
- Background listening with low CPU usage
- Always-on listening mode

### Voice Processing
- Speech Recognition
- Timeout and phrase length limits

### AI Integration
- OpenRouter API for advanced responses
- Conversation history management (Not Yet)
- Context-aware responses
- Intelligent natural language understanding

## 🔒 Security & Privacy

### Data Handling
- No data is stored permanently
- Conversation history is session-only
- API keys are kept secure

### Privacy Features
- Local speech processing
- Optional cloud services
- User-controlled data sharing

## 🐛 Troubleshooting

### Common Issues

#### Audio Problems
- **No microphone input**: Check microphone permissions in Windows settings
- **No speech output**: Verify speakers are connected and TTS engine is working
- **Poor recognition**: Adjust ambient noise settings or move to a quieter environment

#### API Issues
- **AI not responding**: Check OpenRouter API key is valid and has credits
- **Weather not working**: Verify weather API key is correct
- **Wake word not working**: Check Porcupine access key is valid

#### GUI Issues
- **Window not displaying**: Check CustomTkinter installation is correct
- **Icons missing**: Ensure image files (like ult.png) are present in the directory
- **Layout problems**: Verify screen resolution meets minimum requirements

### Performance Optimization
- Close unnecessary applications to free up resources
- Ensure adequate RAM (4GB+ recommended)
- Use SSD for faster file operations
- Keep Python and dependencies updated

## 🚀 Upcoming Features

ULTRON is an ever-evolving project. Here are some features planned for the future:

- **Advanced File System Operations:** Create, delete, and search for files using voice commands.
- **Deeper Integrations:** Connect with services like Spotify, Google Calendar, and more.
- **GUI-based Configuration:** A settings panel to manage API keys and app paths without editing files directly.
- **Enhanced Customization:** More options to tweak ULTRON's voice, personality, and appearance.
- **Plugin System:** Allow developers to create and share their own feature extensions.

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Add docstrings for functions
- Keep functions focused and small

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Marvel** for the Ultron character inspiration
- **OpenRouter** for AI capabilities
- **CustomTkinter** for the modern UI framework
- **Porcupine** (Picovoice) for wake word detection
- **Speech Recognition** for voice processing

## 📞 Support

For issues and questions:
- Check the troubleshooting section above
- Review the code comments in the source files
- Create an issue on the repository

---

**System Intelligence by Vipanshu Mittal** | Made with ❤️ for AI enthusiasts 
