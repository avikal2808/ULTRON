# ULTRON - Advanced AI Assistant v2.0

A sophisticated AI assistant with a modern, intuitive interface and powerful features, inspired by Marvel's Ultron but designed to be helpful and friendly.

## 🚀 Features

### Core Capabilities
- **Natural Language Processing**: Advanced AI-powered conversations
- **Voice Recognition**: Speech-to-text with hotword detection
- **Text-to-Speech**: Natural voice responses
- **Modern UI**: Sleek, dark-themed interface with custom styling

### Smart Features
- **Alarm & Reminder System**: Set alarms, timers, and scheduled reminders
- **Weather Integration**: Real-time weather data and forecasts
- **Music Player**: Search and control music playback
- **System Integration**: Get system info, open applications
- **File Operations**: Basic file management capabilities

### Advanced UI
- **Responsive Design**: Adapts to different screen sizes
- **Chat Interface**: Modern chat bubbles with timestamps
- **Quick Actions**: Sidebar with common functions
- **Status Indicators**: Real-time status updates
- **Voice Input**: One-click voice activation

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (primary support)
- Microphone and speakers

### Setup Instructions

1. **Clone or Download** the project files

2. **Install Dependencies**:
   ```bash
   pip install -r requirements_v2.txt
   ```

3. **Configure API Keys**:
   - Open `ultron_assistant_v2.py`
   - Replace `your_weather_api_key_here` with your OpenWeatherMap API key
   - Ensure your OpenRouter API key is valid

4. **Run the Assistant**:
   ```bash
   python ultron_assistant_v2.py
   ```

## 🎯 Usage

### Starting the Assistant
- Run the main script to launch the GUI
- The assistant will start listening for the "Ultron" wake word
- Use the voice button or type to interact

### Voice Commands
- **"Ultron"** - Wake word to activate voice input
- **"Set alarm for 7 AM"** - Create alarms
- **"What's the weather like?"** - Get weather information
- **"Play music"** - Control music playback
- **"What time is it?"** - Get system information

### Text Commands
- Type directly in the input field
- Press Enter to send messages
- Use Shift+Enter for multi-line input

### Quick Actions
Use the sidebar buttons for:
- ⏰ **Alarms**: Manage alarms and reminders
- 🌤️ **Weather**: Check weather conditions
- 🎵 **Music**: Control music playback
- ⚙️ **Settings**: Configure preferences
- ℹ️ **Help**: Get assistance

## 🏗️ Architecture

### Core Components

#### AudioManager
- Handles text-to-speech and speech recognition
- Manages audio input/output streams
- Provides async speech processing

#### AlarmManager
- Manages alarms and scheduled reminders
- Background thread for checking triggers
- Popup notifications for alerts

#### MusicPlayer
- Controls music playback
- Integrates with music services
- Manages playlists and queues

#### WeatherService
- Fetches weather data from APIs
- Provides current conditions and forecasts
- Location-based weather information

#### AIAssistant
- Main assistant logic
- Processes user messages
- Integrates with AI services
- Manages conversation history

#### AssistantGUI
- Modern GUI implementation
- Chat interface with bubbles
- Responsive design
- Voice input integration

### Design Patterns
- **Modular Architecture**: Each component is self-contained
- **Async Processing**: Non-blocking operations
- **Event-Driven**: Responsive to user interactions
- **Thread-Safe**: Proper threading for background tasks

## 🎨 UI Design

### Color Scheme
- **Primary**: Teal (#00FFD0) - For user interactions
- **Secondary**: Red (#FF003C) - For assistant responses
- **Background**: Dark (#101014) - Main background
- **Surface**: Darker (#18181c) - UI elements

### Typography
- **Font**: Consolas (monospace)
- **Sizes**: 13px base, 24px for titles
- **Weights**: Regular and bold

### Layout
- **Header**: Avatar, title, and status
- **Chat Area**: Scrollable message history
- **Input Area**: Text input and voice button
- **Sidebar**: Quick action buttons

## 🔧 Configuration

### API Keys
```python
# OpenRouter API for AI responses
OPENROUTER_API_KEY = "your_openrouter_key"

# Weather API for weather data
WEATHER_API_KEY = "your_weather_api_key"

# Porcupine for wake word detection
ACCESS_KEY = "your_porcupine_key"
```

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

### Voice Processing
- Google Speech Recognition
- Adjustable ambient noise handling
- Timeout and phrase length limits

### AI Integration
- OpenRouter API for advanced responses
- Conversation history management
- Context-aware responses

### Alarm System
- Absolute and relative time parsing
- Recurring alarms support
- Custom alarm sounds
- Popup notifications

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
- **No microphone input**: Check microphone permissions
- **No speech output**: Verify speakers and TTS engine
- **Poor recognition**: Adjust ambient noise settings

#### API Issues
- **AI not responding**: Check OpenRouter API key
- **Weather not working**: Verify weather API key
- **Wake word not working**: Check Porcupine access key

#### GUI Issues
- **Window not displaying**: Check CustomTkinter installation
- **Icons missing**: Ensure image files are present
- **Layout problems**: Verify screen resolution

### Performance Optimization
- Close unnecessary applications
- Ensure adequate RAM (4GB+ recommended)
- Use SSD for faster file operations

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

- **Marvel Comics** for the Ultron character inspiration
- **OpenRouter** for AI capabilities
- **CustomTkinter** for the modern UI framework
- **Porcupine** for wake word detection
- **Google Speech Recognition** for voice processing

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review the code comments
- Create an issue on the repository

---

**Made with ❤️ by AI enthusiasts for AI enthusiasts** 