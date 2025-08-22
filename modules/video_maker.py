import json
import glob
from natsort import natsorted  # type: ignore
from moviepy import *
# Load timestamps
with open("/Users/aaliyabanu/Desktop/hindi-story-bot/data/timestamps.json", "r", encoding="utf-8") as f:
    timestamps = json.load(f)

# Path to full audio
audio_path = "/Users/aaliyabanu/Desktop/hindi-story-bot/data/output.mp3"

# Get all images and sort naturally
image_files = natsorted(glob.glob("/Users/aaliyabanu/Desktop/ComfyUI/output/story_*.png"))
print("Images found:", image_files)

clips = []
crossfade_duration = 0.5  # seconds

for i, item in enumerate(timestamps):
    if i >= len(image_files):
        break  # safety check if fewer images than sentences

    img_path = image_files[i]
    start_time = item["start_time"]
    end_time = item["end_time"]
    duration = end_time - start_time

    # Load corresponding audio segment
    audio_clip = AudioFileClip(audio_path).subclipped(start_time, end_time)

    # Create ImageClip with duration and attach audio
    img_clip = ImageClip(img_path).with_duration(duration).with_audio(audio_clip)

    # Add zoom effect
    img_clip = img_clip.resized(lambda t: 1 + 0.08 * (t / duration))

    clips.append(img_clip)

# Concatenate clips with smooth crossfade using negative padding
final_clip = concatenate_videoclips(clips, method="compose", padding=-crossfade_duration)

# Export final video
final_clip.write_videofile(
    "final_short_video_with_transitions.mp4",
    fps=24,
    codec="libx264",
    audio_codec="aac",
    threads=4
)
