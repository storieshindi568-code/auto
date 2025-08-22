import os
import json
import pickle
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from google.auth.transport.requests import Request
from googleapiclient.http import MediaFileUpload
import cv2  # for checking video metadata

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def authenticate_youtube():
    """Authenticate and return a YouTube API client."""
    creds = None
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                "/Users/aaliyabanu/Desktop/hindi-story-bot/client.json",
                SCOPES
            )
            creds = flow.run_local_server(port=8081)


        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return googleapiclient.discovery.build("youtube", "v3", credentials=creds)


def validate_shorts(file_path):
    """Check if the video meets YouTube Shorts requirements."""
    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        raise ValueError("❌ Cannot open video file for validation.")

    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps if fps > 0 else 0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    cap.release()

    # Shorts requirements
    is_short = duration <= 180 and height > width

    print(f"🎥 Video details: {duration:.2f}s, {width}x{height}")
    if is_short:
        print("✅ This video qualifies as a YouTube Short.")
    else:
        print("⚠️ This video may NOT qualify as a Short (check duration/aspect ratio).")

    return is_short


def upload_video(file_path, title, description, tags, privacy_status="private"):
    """Upload video to YouTube as private (for testing)."""
    youtube = authenticate_youtube()

    # Validate if it qualifies as a Short
    validate_shorts(file_path)

    request_body = {
        "snippet": {
            "title": f"{title} #Shorts",
            "description": f"{description}\n\n#Shorts",
            "tags": tags,
            "categoryId": "22"
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False
        }
    }

    media_file = MediaFileUpload(file_path, chunksize=-1, resumable=True)

    request = youtube.videos().insert(
        part="snippet,status",
        body=request_body,
        media_body=media_file
    )

    response = request.execute()
    print(f"✅ Uploaded: https://youtu.be/{response['id']}")


if __name__ == "__main__":
    with open("/Users/aaliyabanu/Desktop/hindi-story-bot/data/story.json", "r", encoding="utf-8") as f:
        story_data = json.load(f)
    with open("/Users/aaliyabanu/Desktop/hindi-story-bot/data/prompts.json", "r", encoding="utf-8") as f:
        prompts = json.load(f)

    upload_video(
        file_path="/Users/aaliyabanu/Desktop/hindi-story-bot/output_with_bgm.mp4",
        title=prompts["youtube"]["title"],
        description=prompts["youtube"]["description"],
        tags=prompts["youtube"]["tags"],
        privacy_status="public"  # keep private for testing
    )
