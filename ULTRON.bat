@echo off
echo ========================================
echo    ULTRON ASSISTANT LAUNCHER (SMART)
echo ========================================
echo.

REM ========================================
REM SET YOUR PYTHON PATH HERE
REM ========================================
set "PYTHON_PATH=C:\Users\vishu\miniconda3\python.exe"

REM ========================================
REM DON'T EDIT BELOW THIS LINE
REM ========================================

echo Current location: %CD%
echo Batch file location: "%~dp0"
echo Python path: "%PYTHON_PATH%"
echo.

REM Try to find the project directory
set PROJECT_DIR=

REM Option 1: Check if we're already in the project directory
if exist "ultron_launcher.py" (
    set "PROJECT_DIR=%CD%"
    echo Found project in current directory
    goto :found_project
)

REM Option 2: Check if project is in the same folder as batch file
if exist "%~dp0ultron_launcher.py" (
    set "PROJECT_DIR=%~dp0"
    echo Found project in batch file directory
    goto :found_project
)

REM Option 3: Check common project locations
if exist "C:\Users\vishu\Downloads\ultron cursor - Copy (4)\ultron_launcher.py" (
    set "PROJECT_DIR=C:\Users\vishu\Downloads\ultron cursor - Copy (4)"
    echo Found project in Downloads folder
    goto :found_project
)

REM Option 4: Search in Downloads folder
for /d %%i in ("C:\Users\vishu\Downloads\*ultron*") do (
    if exist "%%i\ultron_launcher.py" (
        set "PROJECT_DIR=%%i"
        echo Found project in: "%%i"
        goto :found_project
    )
)

REM Option 5: Search in Desktop
for /d %%i in ("C:\Users\vishu\Desktop\*ultron*") do (
    if exist "%%i\ultron_launcher.py" (
        set "PROJECT_DIR=%%i"
        echo Found project in: "%%i"
        goto :found_project
    )
)

echo ERROR: Could not find ultron_launcher.py!
echo.
echo Searched in:
echo - Current directory: "%CD%"
echo - Batch file directory: "%~dp0"
echo - Downloads folder
echo - Desktop folder
echo.
echo Please place this batch file in the same folder as ultron_launcher.py
echo or update the search paths in this batch file.
pause
exit /b 1

:found_project
echo Project directory: "%PROJECT_DIR%"
echo.

REM Check if Python exists
if not exist "%PYTHON_PATH%" (
    echo ERROR: Python not found!
    echo "%PYTHON_PATH%"
    echo.
    echo Please update the PYTHON_PATH in this batch file.
    pause
    exit /b 1
)

echo Starting Ultron Assistant from project directory...
echo.

REM Change to project directory and run the script
cd /d "%PROJECT_DIR%"
echo Changed to directory: %CD%
echo Running: "%PYTHON_PATH%" ultron_launcher.py
echo.

"%PYTHON_PATH%" ultron_launcher.py

echo.
echo Ultron Assistant has exited.
pause 