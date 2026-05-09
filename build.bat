@echo off
REM build.bat — one-click build script for Windows
REM Run from the repo root: .\build.bat

echo [1/3] Installing dependencies...
pip install -r requirements.txt

echo [2/3] Building Inverter.exe with PyInstaller...
pyinstaller build.spec --clean --noconfirm

echo [3/3] Done!
echo.
echo Output: dist\Inverter.exe
pause
