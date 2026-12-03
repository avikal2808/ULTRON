# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['ultron_launcher.py'],
    pathex=[],
    binaries=[],
    datas=[('ultron_assistant_v2.py', '.'), ('ULTRON_en_windows_v3_0_0.ppn', '.'), ('ult.ico', '.'), ('ult.png', '.'), ('ultron.png', '.'), ('config.py', '.'), ('TF002.WAV', '.'), ('ultron_song_preview.mp3', '.')],
    hiddenimports=['pvporcupine', 'pyaudio', 'speech_recognition', 'pyttsx3', 'customtkinter', 'PIL', 'requests', 'pygame', 'vlc', 'psutil', 'playsound', 'urllib3', 'python-dateutil', 'typing_extensions'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='UltronAssistant',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['ult.ico'],
)
