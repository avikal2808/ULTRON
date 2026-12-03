# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['ultron_launcher_exe.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('ultron_assistant_v2.py', '.'),
        ('config.py', '.'),
        ('ult.ico', '.'),
        ('ult.png', '.'),
        ('ultron.png', '.'),
        ('TF002.WAV', '.'),
        ('ultron_song_preview.mp3', '.'),
        ('requirements_v2.txt', '.'),
        ('README_v2.md', '.'),
    ],
    hiddenimports=[
        'pvporcupine',
        'pyaudio',
        'psutil',
        'threading',
        'subprocess',
        'struct',
        'speechrecognition',
        'pyttsx3',
        'customtkinter',
        'Pillow',
        'requests',
        'vlc',
        'pygame',
        'playsound',
        'urllib3',
        'python-dateutil',
        'typing-extensions'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='UltronLauncher',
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
    icon='ult.ico'
) 