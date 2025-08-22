#!/bin/bash
# ========= HINDI STORY BOT - PART 2 =========

# Paths
HSB_PATH="/Users/aaliyabanu/Desktop/hindi-story-bot"
HSB_PYTHON="$HSB_PATH/venv/bin/python"

cd $HSB_PATH

# Step 5 - Make Video
$HSB_PYTHON modules/video_maker.py

# Step 6 - Process Video
$HSB_PYTHON modules/video_processor.py

# Step 7 - Upload to YouTube
$HSB_PYTHON modules/video_uploader.py

# ========= STOP COMFYUI SERVER =========
if [ -f comfy_pid.txt ]; then
    kill $(cat comfy_pid.txt) 2>/dev/null
    rm comfy_pid.txt
    echo "🛑 ComfyUI stopped"
else
    echo "⚠️ No comfy_pid.txt found — maybe ComfyUI wasn’t running?"
fi
