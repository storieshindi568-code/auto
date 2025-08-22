# main.py
import subprocess
import sys
import os

MODULES_DIR = os.path.join(os.path.dirname(__file__), "modules")

# Define the order in which scripts will run
SCRIPTS = [
    "gpt_silo.py",      # Step 1: Generate story
    "voice_silo.py",    # Step 2: Convert story to voice
    "image_silo.py",    # Step 3: Generate images
    "video_maker.py",   # Step 4: Combine into video
]

def run_script(script_name):
    script_path = os.path.join(MODULES_DIR, script_name)
    print(f"\n▶️ Running {script_name} ...")
    
    # This will block until the script finishes
    result = subprocess.run([sys.executable, script_path])
    
    if result.returncode != 0:
        print(f"❌ Error: {script_name} exited with code {result.returncode}. Stopping pipeline.")
        sys.exit(result.returncode)
    
    print(f"✅ Finished {script_name}")

def main():
    for script in SCRIPTS:
        run_script(script)

    print("\n🎬 All modules executed in order. Video pipeline complete!")

if __name__ == "__main__":
    main()
