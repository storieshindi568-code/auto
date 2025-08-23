import requests
import json
import math

# ----------------------
# CONFIG
# ----------------------
COMFYUI_API = "http://127.0.0.1:8188"   # local comfyui server
WORKFLOW_JSON_PATH = "workflow_video.json"  # your WAN/Video workflow json
FPS = 16   # you can change to 24 for smoother video

# ----------------------
# INPUTS
# ----------------------
images = {
    "sentence_1": "In a colorful, lush green village filled with colorful flowers ...",
    "sentence_2": "Minky, the charming cat, with a joyful expression ...",
    "sentence_3": "A serene scene where Minky sits alone on a moonlit rooftop ...",
    "sentence_4": "The village square is bustling with excitement ...",
    "sentence_5": "Minky stands backstage, a determined look in her eyes ...",
    "sentence_6": "In a cozy, well-lit room, Minky practices her singing ...",
    "sentence_7": "As Minky steps onto the stage, she dazzles the audience ...",
    "sentence_8": "The villagers are mesmerized, with wide eyes and smiles ...",
    "sentence_9": "Minky, now celebrated, stands proudly with her paws in the air ...",
    "sentence_10": "A vibrant, colorful scene of Minky sitting on a hilltop ...",
    "sentence_11": "Vibrant Pixar-style 3D cartoon text floating in the sky ..."
}

timestamps = [
    {"sentence": "एक छोटे से गांव में एक अनोखी बिल्ली रहती थी...", "start_time": 0.0, "end_time": 4.1},
    {"sentence": "मिंकी को गाना बहुत पसंद था,", "start_time": 4.1, "end_time": 5.9},
    {"sentence": "लेकिन कोई उसे कभी सुन नहीं पाता था।", "start_time": 5.9, "end_time": 7.87},
    {"sentence": "एक दिन, गांव में एक संगीत प्रतियोगिता हुई।", "start_time": 7.87, "end_time": 11.21},
    {"sentence": "मिंकी ने सोचा, 'मैं भी गाना गाऊँगी!", "start_time": 11.21, "end_time": 14.12},
    {"sentence": "' उसने रातभर अभ्यास किया।", "start_time": 14.12, "end_time": 17.21},
    {"sentence": "प्रतियोगिता के दिन, मिंकी ने अपनी प्यारी आवाज में गाना शुरू किया ...", "start_time": 17.21, "end_time": 22.3},
    {"sentence": "गांव के सभी लोग उसकी आवाज के दीवाने हो गए।", "start_time": 22.3, "end_time": 25.24},
    {"sentence": "मिंकी ने सिखाया कि कभी भी अपने सपनों को मत छोड़ो।", "start_time": 25.24, "end_time": 28.51},
    {"sentence": "अगर आपको ये कहानी पसंद आई हो...", "start_time": 28.51, "end_time": 33.25}
]

# ----------------------
# FUNCTIONS
# ----------------------

def load_workflow():
    """Load base workflow JSON."""
    with open(WORKFLOW_JSON_PATH, "r") as f:
        return json.load(f)

def send_to_comfy(workflow):
    """Send workflow to comfyui API."""
    payload = {"prompt": workflow}
    r = requests.post(f"{COMFYUI_API}/prompt", json=payload)
    if r.status_code == 200:
        print("✅ Sent to ComfyUI:", r.json())
    else:
        print("❌ Error:", r.text)

def generate_videos():
    for idx, ts in enumerate(timestamps, start=1):
        duration = ts["end_time"] - ts["start_time"]
        length = math.ceil(duration * FPS)

        # Load fresh workflow each time
        workflow = load_workflow()

        # ⚠️ Replace these with your actual node IDs in workflow.json
        TEXT_NODE_ID = "3"        # node where text prompt goes
        LENGTH_NODE_ID = "15"     # node for video length (frames)
        FPS_NODE_ID = "88"        # node for fps if exists

        # Inject prompt
        workflow[TEXT_NODE_ID]["inputs"]["text"] = images[f"sentence_{idx}"]

        # Inject length
        workflow[LENGTH_NODE_ID]["inputs"]["length"] = length

        # Inject fps (if your workflow has fps as input)
        if "fps" in workflow[FPS_NODE_ID]["inputs"]:
            workflow[FPS_NODE_ID]["inputs"]["fps"] = FPS

        print(f"▶️ Generating video {idx}: {duration:.2f}s ({length} frames)")

        send_to_comfy(workflow)

# ----------------------
# MAIN
# ----------------------
if __name__ == "__main__":
    generate_videos()
