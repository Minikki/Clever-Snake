@echo off
setlocal
cd /d "%~dp0"

python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name CleverSnake --add-data "language_data.json;." clever_snake.py
if errorlevel 1 (
    echo.
    echo Build failed. Install PyInstaller with: python -m pip install pyinstaller
    pause
    exit /b 1
)

echo.
echo Built: dist\CleverSnake.exe
pause
