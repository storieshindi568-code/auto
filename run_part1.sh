#!/bin/bash
# ========= HINDI STORY BOT - PART 1 =========

# Paths
HSB_PATH="/Users/aaliyabanu/Desktop/hindi-story-bot"
HSB_PYTHON="$HSB_PATH/venv/bin/python"

COMFY_PATH="/Users/aaliyabanu/Desktop/ComfyUI"
COMFY_PYTHON="$COMFY_PATH/venv/bin/python"

cd $HSB_PATH

# Step 1 - Generate GPT Story
$HSB_PYTHON modules/gpt_silo.py

# Step 2 - Generate Voice
$HSB_PYTHON modules/voice_silo.py

# Step 3 - Generate Image Prompts
$HSB_PYTHON modules/image_prompt.py

# ========= START COMFYUI SERVER =========
cd $COMFY_PATH
nohup $COMFY_PYTHON main.py > $HSB_PATH/comfy_server.log 2>&1 &
echo $! > $HSB_PATH/comfy_pid.txt   # save PID to file
echo "✅ ComfyUI started"
sleep 25   # wait for ComfyUI boot

# ========= BACK TO HINDI STORY BOT =========
cd $HSB_PATH
$HSB_PYTHON modules/image_silo.py
