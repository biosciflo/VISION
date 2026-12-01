@echo off
cd /d "%~dp0"
python VISION_V1.0.4.py
if errorlevel 1 pause
