import os

def add_bgm_with_effects(input_video, music_path, output_video,
                         pitch_factor=1.05, bg_volume=0.5):
    """
    Add background music to a video, keeping video speed normal,
    adjusting main audio pitch, looping background music if needed,
    and mixing both.
    """

    cmd = (
        f'ffmpeg -y -i "{input_video}" -stream_loop -1 -i "{music_path}" '
        f'-filter_complex "'
        # Keep video as-is
        f'[0:v]copy[v];'
        # Main audio: adjust pitch (no speed change in video)
        f'[0:a]asetrate=44100*{pitch_factor},aresample=44100,atempo=1/{pitch_factor}[main_audio];'
        # Background music: adjust volume
        f'[1:a]volume={bg_volume}[bgm];'
        # Mix both audios (stop at video length)
        f'[main_audio][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]'
        f'" '
        f'-map "[v]" -map "[a]" '
        f'-c:v libx264 -preset veryfast -crf 18 '
        f'-c:a aac -b:a 192k -shortest "{output_video}"'
    )

    print("Running FFmpeg command:")
    print(cmd)
    os.system(cmd)


# Example usage:
add_bgm_with_effects(
    input_video="/Users/aaliyabanu/Desktop/hindi-story-bot/final_short_video_with_transitions.mp4",
    music_path="/Users/aaliyabanu/Desktop/hindi-story-bot/audio.mp3",
    output_video="output_with_bgm.mp4",
    pitch_factor=1.0,  # Slightly higher pitch
    bg_volume=0.3       # 50% volume
)
