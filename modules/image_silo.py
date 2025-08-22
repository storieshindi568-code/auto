import os
import json
import time
import uuid
import urllib.request
import sys

# ================== SETTINGS ==================
COMFYUI_SERVER = "http://127.0.0.1:8188"
OUTPUT_DIR = "outputs/story_images"
os.makedirs(OUTPUT_DIR, exist_ok=True)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DIRECTORY = "/Users/aaliyabanu/Desktop/ComfyUI/output"
# The file we want to keep
KEEP_FILE = "story_999.png"
# Supported image extensions (add more if needed)
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")

def delete_images_except_keep(directory, keep_file):
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)

        # Skip directories
        if os.path.isdir(file_path):
            continue

        # Check if it's an image and not the keep file
        if filename.endswith(IMAGE_EXTENSIONS) and filename != keep_file:
            try:
                os.remove(file_path)
                print(f"Deleted: {filename}")
            except Exception as e:
                print(f"Error deleting {filename}: {e}")

delete_images_except_keep(DIRECTORY, KEEP_FILE)


POSITIVE_SUFFIX = (
  " illustration, 3d, cartoon, high resolution, highly detailed, masterpiece, "
  "hdr, sharp, dynamic lighting, wide shot, cinematic composition, dramatic, "
  "beautiful, breathtaking, incredible atmosphere"
)


NEGATIVE_PROMPT = (
  "watermark, ugly, mutation, lowres, low quality, extra limbs, text, signature, "
  "artist name, bad anatomy, poorly drawn, malformed, deformed, blurry, "
  "out of focus, noise, dust, missing crowd, empty scene"
)

file_path = 'data/prompts.json'
with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Extract image prompts as a list
PROMPTS = list(data.get('images', {}).values())


# ================== HELPERS ==================
def queue_prompt(prompt_text: str, client_id: str, index: int):
    """Send prompt to ComfyUI queue"""
    full_prompt = f"{prompt_text}, {POSITIVE_SUFFIX}"

    # Workflow JSON
    prompt = {
        "3": {
            "inputs": {
                "seed": 885885667616932,
                "steps": 30,
                "cfg": 7,
                "sampler_name": "dpmpp_2m",
                "scheduler": "karras",
                "denoise": 1,
                "model": ["11", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["5", 0]
            },
            "class_type": "KSampler",
            "_meta": {"title": "KSampler"}
        },
        "4": {
            "inputs": {"ckpt_name": "ivisionIllustration_ivision10.safetensors"},
            "class_type": "CheckpointLoaderSimple",
            "_meta": {"title": "Load Checkpoint"}
        },
        "5": {
            "inputs": {"width": 1024, "height": 1536, "batch_size": 1},
            "class_type": "EmptyLatentImage",
            "_meta": {"title": "Empty Latent Image"}
        },
        "6": {
            "inputs": {"text": full_prompt, "clip": ["11", 1]},
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "CLIP Text Encode (Prompt)"}
        },
        "7": {
            "inputs": {"text": NEGATIVE_PROMPT, "clip": ["11", 1]},
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "CLIP Text Encode (Prompt)"}
        },
        "8": {
            "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
            "class_type": "VAEDecode",
            "_meta": {"title": "VAE Decode"}
        },
        "11": {
            "inputs": {
                "lora_name": "Cute_3d_Cartoon_Flux.safetensors",
                "strength_model": 0.75,
                "strength_clip": 1,
                "model": ["4", 0],
                "clip": ["4", 1]
            },
            "class_type": "LoraLoader",
            "_meta": {"title": "Load LoRA"}
        },
        "16": {
            "inputs": {
                "filename_prefix": f"story_{index:03d}",  # ✅ ensures story_001, story_002...
                "images": ["8", 0],
                "output_path": OUTPUT_DIR               # ✅ save inside OUTPUT_DIR
            },
            "class_type": "SaveImage",
            "_meta": {"title": "Save Image"}
        },
        "17": {
            "inputs": {"images": ["8", 0]},
            "class_type": "SaveImageWebsocket",
            "_meta": {"title": "SaveImageWebsocket"}
        }
    }

    p = {"prompt": prompt, "client_id": client_id}
    data = json.dumps(p).encode("utf-8")
    req = urllib.request.Request(COMFYUI_SERVER + "/prompt", data=data)
    return json.loads(urllib.request.urlopen(req).read())


def generate_images():
    """Generate all images sequentially with cooldown"""
    client_id = str(uuid.uuid4())

    for i, prompt in enumerate(PROMPTS, start=1):
        print(f"▶️ Generating image {i}: {prompt}")
        try:
            queue_prompt(prompt, client_id, i)   # ✅ pass index here
            print(f"✅ Queued image {i}")
        except Exception as e:
            print(f"❌ Error generating image {i}: {e}")

        time.sleep(3)  # cooldown


if __name__ == "__main__":
    generate_images()
