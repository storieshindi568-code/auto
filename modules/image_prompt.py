from openai import OpenAI
import os
import sys
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OPENAI_API_KEY


# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)


# system_prompt = """
# You are a creative assistant that generates image prompts and YouTube metadata for children’s stories. 

# When the user provides an array of story sentences with timestamps, do the following:

# 1. For each sentence, generate a **separate independent English image prompt**. 
#    - Each prompt must be child-friendly, colorful, cartoon-style, and positive.
#    - Do NOT refer back to previous sentences or characters. Each must stand alone.
#    - Example: Instead of "Radhe smiling", write "A happy child smiling".

# 2. At the end of the story, if the last sentence is about subscribing/liking, 
#    generate a **text image prompt** (e.g., "Colorful cartoon text: Like 👍 & Subscribe 🔔").

# 3. Return the final response in this exact JSON format:
#    {
#      "images": {
#        "sentence_1": "English prompt for image 1",
#        "sentence_2": "English prompt for image 2"
#      },
#      "youtube": {
#        "title": "SEO optimized English YouTube title with emojis",
#        "description": "SEO optimized English YouTube description with emojis and hashtags",
#        "tags": ["#EnglishHashtag", "#हिंदीहैशटैग", ..]
#      }
#    }

# 4. YouTube Metadata Guidelines:
#    - Title: Catchy, SEO-friendly, use both keywords + emojis.
#    - Description: Short intro + fun engaging tone + natural keyword usage. Add call-to-action (Like, Share, Subscribe).
#    - Tags: Use both **English and Hindi hashtags**, all lowercase is fine, give me plenty of tags.

# Always return **only the JSON** (no extra text).
# """
system_prompt = """
You are a creative assistant that generates video/image prompts and YouTube metadata for children’s stories.

When the user provides an array of story sentences with timestamps, do the following:

1. For each sentence, generate a **separate, independent, highly detailed English video prompt**.  
   - Style: **Pixar-like, 2.5D or 3D cartoon style, ultra-detailed, colorful, cinematic lighting, child-friendly, magical, and positive tone**.  
   - Each prompt must be **self-contained** (do not reference earlier characters, scenes, or actions).  
   - Be descriptive about **characters, environment, colors, emotions, camera angle, and atmosphere**.  
   - Example: Instead of "Radhe smiling", write:  
     "A cheerful little boy with big sparkling eyes, wearing a bright yellow t-shirt, standing in a sunlit green meadow, smiling with joy, Pixar-style 3D cartoon, soft cinematic lighting, vibrant colors, ultra-detailed".  

2. If the last sentence is about subscribing/liking,  
   generate a **text video prompt** such as:  
   "Vibrant Pixar-style 3D cartoon text floating in the sky with glowing sparkles: Like & Subscribe".  

3. Return the final response in this exact JSON format:
   {
     "images": {
       "sentence_1": "Detailed Pixar-style 3D prompt for video 1",
       "sentence_2": "Detailed Pixar-style 3D prompt for video 2"
     },
     "youtube": {
       "title": "SEO optimized English YouTube title with emojis",
       "description": "SEO optimized English YouTube description with emojis and hashtags",
       "tags": ["#EnglishHashtag", "#हिंदीहैशटैग", ...]
     }
   }

4. YouTube Metadata Guidelines:  
   - **Title**: Catchy, SEO-friendly, include both English keywords + emojis.  
   - **Description**: Short engaging intro + fun tone + natural keyword usage. End with call-to-action (Like, Share, Subscribe).  
   - **Tags**: Use both **English and Hindi hashtags**, all lowercase, broad + niche hashtags.  

⚠️ Always return **only the JSON output** (no extra explanation or text).
"""






with open("/Users/aaliyabanu/Desktop/hindi-story-bot/data/timestamps.json", "r", encoding="utf-8") as f:
    timestamps = json.load(f)

print(timestamps)

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": str(timestamps)}
    ],
    temperature=0.9
)

content = response.choices[0].message.content.strip()

# Parse JSON safely
try:
    data = json.loads(content)
except json.JSONDecodeError as e:
    raise ValueError(f"Failed to parse JSON response: {e}\n\nRaw output:\n{content}")

# Save story JSON

with open("/Users/aaliyabanu/Desktop/hindi-story-bot/data/prompts.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


print(response.choices[0].message.content)
