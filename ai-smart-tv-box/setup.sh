#!/bin/bash
sudo apt update
sudo apt install python3-flask python3-opencv python3-pygame python3-picamera2 chromium xdotool -y

echo "Setup complete"
echo "Run AI: python3 ai_ui_v3.py"
echo "Run remote: python3 remote.py"
