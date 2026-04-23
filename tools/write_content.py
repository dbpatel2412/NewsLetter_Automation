import sys
import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "openai/gpt-oss-120b:free"
INPUT_FILE = ".tmp/research.json"
OUTPUT_FILE = ".tmp/content.json"

SYSTEM_PROMPT = """You are a newsletter writer. Given research data about a topic, write engaging newsletter content as raw JSON only — no markdown, no explanation, no code fences.

The JSON must have exactly these keys:
- "headline": string — punchy, attention-grabbing title (max 10 words)
- "subheadline": string — supporting subtitle (max 20 words)
- "intro": string — 2-3 sentence engaging opening paragraph
- "sections": array of exactly 3 objects, each with:
    - "title": string — section heading (max 8 words)
    - "body": string — 2-3 paragraph section content, informative and conversational
- "key_stats": array of exactly 3 strings — each a short stat with context (e.g., "73% of urban dwellers want local food options")
- "cta": string — one compelling call-to-action sentence for the reader
- "image_prompt": string — a detailed, vivid description for generating a hero image (style, subject, lighting, mood — be specific)

Respond with raw JSON only."""


def write_content(topic: str, research: dict) -> dict:
    research_text = json.dumps(research, indent=2)

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Topic: {topic}\n\nResearch data:\n{research_text}\n\nWrite the newsletter content.",
                },
            ],
            "temperature": 0.7,
        },
        timeout=90,
    )
    response.raise_for_status()

    content = response.json()["choices"][0]["message"]["content"].strip()

    # Strip markdown code fences if model wrapped the JSON
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    return json.loads(content)


def main():
    if len(sys.argv) < 2:
        print("Usage: python tools/write_content.py <topic>")
        sys.exit(1)

    topic = " ".join(sys.argv[1:])

    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found. Run research_topic.py first.")
        sys.exit(1)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        research = json.load(f)

    print(f"Writing newsletter content for: {topic}")

    data = write_content(topic, research)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Content saved to {OUTPUT_FILE}")
    print(f"  Headline: {data.get('headline', '')}")
    print(f"  Sections: {len(data.get('sections', []))}")
    print(f"  Image prompt: {data.get('image_prompt', '')[:80]}...")


if __name__ == "__main__":
    main()
