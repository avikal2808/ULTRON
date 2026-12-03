# ============================================================================
# ULTRON Assistant v2.0 Configuration
# ============================================================================

# API Configuration
API_CONFIG = {
    # OpenRouter API for AI responses
    "openrouter_api_key": "your_openrouter_api_key_here",
    "openrouter_url": "https://openrouter.ai/api/v1/chat/completions",
    "model_id": "openai/gpt-4o",
    
    # Weather API (optional)
    "weather_api_key": "your_weather_api_key_here",  # Get from https://openweathermap.org/api
    "weather_base_url": "http://api.openweathermap.org/data/2.5",
    
    # Porcupine for wake word detection
    "porcupine_access_key": "your_porcupine_access_key_here",
    "keyword_path": "ULTRON_en_windows_v3_0_0.ppn"
}

# UI Configuration
UI_CONFIG = {
    # Theme and appearance
    "theme": "dark",  # "dark" or "light"
    "primary_color": "#00FFD0",  # Teal - for user interactions
    "secondary_color": "#FF003C",  # Red - for assistant responses
    "background_color": "#101014",  # Dark background
    "surface_color": "#18181c",  # Darker surface elements
    "text_color": "#FFFFFF",  # White text
    
    # Typography
    "font_family": "Consolas",  # Monospace font
    "font_size": 13,
    "title_font_size": 24,
    
    # Window settings
    "window_width": 800,
    "window_height": 700,
    "resizable": False,
    
    # Chat settings
    "max_message_length": 1000,
    "auto_scroll": True,
    "show_timestamps": True
}

# Audio Configuration
AUDIO_CONFIG = {
    # Text-to-Speech settings
    "tts_rate": 180,  # Speech rate (words per minute)
    "tts_volume": 0.8,  # Volume (0.0 to 1.0)
    "tts_voice": None,  # None for default voice
    
    # Speech Recognition settings
    "sr_timeout": 5,  # Seconds to wait for speech
    "sr_phrase_time_limit": 10,  # Maximum phrase length
    "sr_ambient_duration": 0.5,  # Ambient noise adjustment duration
    
    # Audio files
    "alarm_sound": "TF002.WAV",
    "wake_sound": None  # Optional wake sound
}

# Assistant Configuration
ASSISTANT_CONFIG = {
    # AI settings
    "max_tokens": 500,
    "temperature": 0.7,
    "conversation_history_limit": 10,  # Number of messages to keep in context
    
    # System prompt
    "system_prompt": """You are Ultron, the AI assistant from Marvel, but you're not a villain. 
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

Keep responses concise but informative. Never use emojis in your replies.""",
    
    # Features
    "enable_weather": True,
    "enable_music": True,
    "enable_alarms": True,
    "enable_hotword": True,
    "enable_voice_input": True,
    "enable_tts": True
}

# Alarm Configuration
ALARM_CONFIG = {
    "check_interval": 1,  # Seconds between alarm checks
    "max_alarms": 50,  # Maximum number of active alarms
    "default_alarm_duration": 30,  # Seconds for default alarm sound
    "enable_popup": True,  # Show popup notifications
    "enable_sound": True  # Play alarm sounds
}

# Weather Configuration
WEATHER_CONFIG = {
    "units": "metric",  # "metric" or "imperial"
    "default_location": None,  # Default city for weather queries
    "cache_duration": 300,  # Seconds to cache weather data
    "enable_forecast": True  # Enable weather forecasts
}

# Music Configuration
MUSIC_CONFIG = {
    "default_volume": 0.7,
    "enable_playlist": True,
    "max_playlist_size": 100,
    "supported_formats": [".mp3", ".wav", ".flac", ".m4a"]
}

# Development Configuration
DEV_CONFIG = {
    "debug_mode": False,  # Enable debug logging
    "log_level": "INFO",  # Logging level
    "save_logs": False,  # Save logs to file
    "log_file": "ultron_assistant.log"
}

# ============================================================================
# Feature Flags
# ============================================================================

# Enable/disable specific features
FEATURES = {
    "voice_commands": True,
    "text_commands": True,
    "hotword_detection": True,
    "text_to_speech": True,
    "speech_recognition": True,
    "alarm_system": True,
    "weather_integration": True,
    "music_player": True,
    "system_info": True,
    "file_operations": True,
    "web_search": True,
    "quick_actions": True
}

# ============================================================================
# Quick Actions Configuration
# ============================================================================

QUICK_ACTIONS = [
    {
        "name": "Alarms",
        "icon": "⏰",
        "description": "Manage alarms and reminders",
        "enabled": True
    },
    {
        "name": "Weather",
        "icon": "🌤️",
        "description": "Check weather conditions",
        "enabled": True
    },
    {
        "name": "Music",
        "icon": "🎵",
        "description": "Control music playback",
        "enabled": True
    },
    {
        "name": "Settings",
        "icon": "⚙️",
        "description": "Configure preferences",
        "enabled": True
    },
    {
        "name": "Help",
        "icon": "ℹ️",
        "description": "Get assistance",
        "enabled": True
    }
]

# ============================================================================
# Voice Commands
# ============================================================================

VOICE_COMMANDS = {
    "wake_word": "ultron",
    "alarm_phrases": [
        "set alarm",
        "remind me",
        "wake me up",
        "timer"
    ],
    "weather_phrases": [
        "weather",
        "temperature",
        "forecast",
        "climate"
    ],
    "music_phrases": [
        "play music",
        "play song",
        "pause music",
        "stop music",
        "next song",
        "previous song"
    ],
    "system_phrases": [
        "what time",
        "what date",
        "system info",
        "open application"
    ]
} 