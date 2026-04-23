import sys
import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "openai/gpt-oss-120b:free"
OUTPUT_FILE = ".tmp/research.json"

SYSTEM_PROMPT = """You are a research assistant. When given a topic, return structured research as raw JSON only — no markdown, no explanation, no code fences.

The JSON must have exactly these keys:
- "facts": array of 5-7 key factual statements about the topic
- "statistics": array of 3-5 specific numbers or data points with source context
- "trends": array of 3-4 current trends or developments
- "context": string of 2-3 sentences giving background/history

Respond with raw JSON only."""

def research_topic(topic: str) -> dict:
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
                {"role": "user", "content": f"Research this topic thoroughly: {topic}"},
            ],
            "temperature": 0.3,
        },
        timeout=60,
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
        print("Usage: python tools/research_topic.py <topic>")
        sys.exit(1)

    topic = " ".join(sys.argv[1:])
    print(f"Researching: {topic}")

    os.makedirs(".tmp", exist_ok=True)

    data = research_topic(topic)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Research saved to {OUTPUT_FILE}")
    print(f"  Facts: {len(data.get('facts', []))} items")
    print(f"  Statistics: {len(data.get('statistics', []))} items")
    print(f"  Trends: {len(data.get('trends', []))} items")


if __name__ == "__main__":
    main()
