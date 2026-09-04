#!/usr/bin/env bash
# VideoCraft Studio — Startup script for Linux / macOS

echo "==================================================="
echo "    Launching VideoCraft Studio AI Engine...       "
echo "==================================================="

# Check FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️ Warning: ffmpeg is not installed or not in PATH."
    echo "Please install ffmpeg (e.g. brew install ffmpeg / sudo apt install ffmpeg)"
fi

# Install dependencies if needed
pip install -r requirements.txt --quiet

echo "Starting server on http://localhost:8000 ..."
python3 server.py &
SERVER_PID=$!

sleep 2

# Open browser
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:8000
elif command -v open &> /dev/null; then
    open http://localhost:8000
fi

wait $SERVER_PID
