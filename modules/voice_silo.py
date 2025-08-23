import requests
import json
import base64
import sys
import os
import re

# Setup path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ELEVENLABS_API_KEY

# --- Constants ---
DATA_DIR = "data"
AUDIO_FILE = os.path.join(DATA_DIR, "output.mp3")
TIMESTAMPS_FILE = os.path.join(DATA_DIR, "timestamps.json")

BASE_URL = "https://api.elevenlabs.io/v1"

# --- Load Story and Narrator ---
with open(os.path.join(DATA_DIR, "story.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

story_text = data["story"]["entire_story"]
print(story_text)
narrator = data["narrator"]

# --- Voice ID Selection ---
if narrator == "male":
    VOICE_ID = "FmBhnvP58BK0vz65OOj7"
elif narrator == "female":
    VOICE_ID = "KYiVPerWcenyBTIvWbfY"
else:
    raise ValueError("Narrator must be 'male' or 'female'.")

# --- Function to Call ElevenLabs API ---
def generate_voice_with_timestamps(text: str):
    url = f"{BASE_URL}/text-to-speech/{VOICE_ID}/with-timestamps"

    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.7,
            "similarity_boost": 0.8
        }
    }

    response = requests.post(url, headers=headers, json=payload)
    if not response.ok:
        raise Exception(f"Speech generation failed: {response.status_code} - {response.text}")

    result = response.json()

    # Save audio
    audio_base64 = result["audio_base64"]
    audio_bytes = base64.b64decode(audio_base64)

    with open(AUDIO_FILE, "wb") as f:
        f.write(audio_bytes)

    print(f"✅ Audio saved to {AUDIO_FILE}")
    return result["alignment"]

# --- Convert Character Timestamps to Sentence Timestamps ---
def get_sentence_timestamps(text, alignment):
    characters = alignment["characters"]
    start_times = alignment["character_start_times_seconds"]
    end_times = alignment["character_end_times_seconds"]

    # Find sentence boundaries (end punctuation)
    # sentence_endings = list(re.finditer(r'[।.!?]', text))
    """ something new lets see """
    # Split on danda, ., !, ?, OR on comma followed by conjunction (लेकिन, और, पर)
    sentence_endings = list(re.finditer(r'[।.!?]|,(?=\s*(लेकिन|और|पर))', text))

    sentence_boundaries = [match.end() for match in sentence_endings]

    # Split text into sentence chunks
    sentences = []
    start_idx = 0
    for boundary in sentence_boundaries:
        sentence = text[start_idx:boundary].strip()
        if sentence:
            sentences.append((sentence, start_idx, boundary))
        start_idx = boundary

    sentence_timestamps = []
    char_idx = 0
    char_pos = 0

    for sentence, sent_start, sent_end in sentences:
        # Find char index range matching this sentence
        start_char_idx = char_idx

        while char_idx < len(characters) and char_pos < sent_end:
            char_pos += len(characters[char_idx])
            char_idx += 1

        end_char_idx = char_idx - 1 if char_idx > 0 else 0

        start_time = start_times[start_char_idx]
        end_time = end_times[end_char_idx]

        sentence_timestamps.append({
            "sentence": sentence,
            "start_time": round(start_time, 2),
            "end_time": round(end_time, 2)
        })

    return sentence_timestamps

# --- Main Execution ---
if __name__ == "__main__":
    # Ensure output directory exists
    os.makedirs(DATA_DIR, exist_ok=True)

    # Generate audio + character alignment
    alignment = generate_voice_with_timestamps(story_text)

    # Convert to sentence-level timestamps
    sentence_timestamps = get_sentence_timestamps(story_text, alignment)

    # Save timestamps to JSON
    with open(TIMESTAMPS_FILE, "w", encoding="utf-8") as f:
        json.dump(sentence_timestamps, f, ensure_ascii=False, indent=2)

    print(f"🕒 Sentence-level timestamps saved to {TIMESTAMPS_FILE}")
