import os
import sys
import json
from openai import OpenAI

# Import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OPENAI_API_KEY, SYSTEM_PROMPT

print("1")
# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)
print("2")
OUTPUT_FILE = "data/story.json"

def generate_story():
    """Call OpenAI to generate a Hindi story + image prompts + YouTube metadata."""
    print("I-1")
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # cost-effective, fast; swap to gpt-4o for quality
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Generate a new story "}
        ],
        response_format={"type": "json_object"},
        temperature=0.7
    )
    print("I-2")
    # Extract model output
    content = response.choices[0].message.content.strip()

    # Parse JSON safely
    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response: {e}\n\nRaw output:\n{content}")

    # Save story JSON
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ Story generated and saved to {OUTPUT_FILE}")
    return data


if __name__ == "__main__":
    story_data = generate_story()
    print(json.dumps(story_data, ensure_ascii=False, indent=2))
