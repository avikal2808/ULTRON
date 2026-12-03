# Ultron Launcher Executable Builder

This guide will help you create an executable file from the Ultron Launcher that runs in the current folder.

## 📋 Prerequisites

1. Python 3.7+ installed on your system
2. All project dependencies installed (run `pip install -r requirements_v2.txt`)
3. The Porcupine hotword file: `ULTRON_en_windows_v3_0_0.ppn` (if you have it)

## 🚀 Building the Executable

### Option 1: Using the Batch File (Windows)
```bash
# Double-click or run in terminal:
build_ultron_exe.bat
```

### Option 2: Using the Python Script
```bash
python build_ultron_exe.py
```

### Option 3: Manual Build
```bash
# Install PyInstaller
pip install pyinstaller

# Build using the spec file
pyinstaller --clean ultron_launcher.spec
```

## 📁 Output

After building, you'll find:
- `dist/UltronLauncher.exe` - The main executable
- `build/` - Build cache (can be deleted)
- `UltronLauncher.spec` - PyInstaller specification file

## 🎯 How to Use

### Running the Executable
1. **Copy the executable** to any folder where you want to run Ultron
2. **Ensure `ultron_assistant_v2.py`** is in the same folder as the executable
3. **Double-click** `UltronLauncher.exe` or run from terminal:
   ```bash
   ./UltronLauncher.exe
   ```

### What the Executable Does
- ✅ Runs in the current folder (where the .exe is located)
- ✅ Looks for `ultron_assistant_v2.py` in the same directory
- ✅ Provides hotword detection ("Hey Ultron")
- ✅ Allows manual launch with Enter key
- ✅ Shows the current working directory
- ✅ Handles all dependencies automatically

## 🔧 Key Features

### Folder-Aware Execution
The executable uses `get_script_dir()` function to:
- Determine its own location
- Look for `ultron_assistant_v2.py` in the same folder
- Set the working directory correctly

### Hotword Detection
- Listens for "Hey Ultron" wake phrase
- Requires `ULTRON_en_windows_v3_0_0.ppn` file (if available)
- Falls back to manual launch if hotword detection fails

### Manual Launch
- Press Enter to launch Ultron Assistant
- Type 'quit' to exit
- Shows clear status messages

## 📦 Included Files

The executable includes these files from your project:
- `ultron_assistant_v2.py` - Main assistant script
- `config.py` - Configuration file
- `ult.ico`, `ult.png`, `ultron.png` - Icons and images
- `TF002.WAV`, `ultron_song_preview.mp3` - Audio files
- `requirements_v2.txt`, `README_v2.md` - Documentation

## 🐛 Troubleshooting

### Common Issues

1. **"ultron_assistant_v2.py not found"**
   - Make sure the assistant file is in the same folder as the executable

2. **Missing dependencies**
   - The executable should include all dependencies
   - If issues persist, try rebuilding with: `pyinstaller --clean --onefile ultron_launcher_exe.py`

3. **Hotword detection not working**
   - Ensure `ULTRON_en_windows_v3_0_0.ppn` is in the same folder
   - Check microphone permissions
   - Use manual launch (Enter key) as fallback

4. **Large executable size**
   - This is normal due to included dependencies
   - Consider using `--onefile` for single file distribution

## 🔄 Rebuilding

To rebuild the executable after changes:
```bash
# Clean previous build
rmdir /s build dist

# Rebuild
pyinstaller --clean ultron_launcher.spec
```

## 📝 Notes

- The executable is self-contained and includes all Python dependencies
- It will work on any Windows machine (no Python installation required)
- The executable size will be large (~100-200MB) due to included libraries
- For distribution, you only need the `UltronLauncher.exe` file and `ultron_assistant_v2.py` 