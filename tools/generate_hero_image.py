import sys
import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "google/gemini-3.1-flash-image-preview"
OUTPUT_FILE = ".tmp/hero_image.png"

# Gemini image generation via OpenRouter uses the chat completions endpoint.
# The model returns image data as a base64-encoded inline data URI in the
# message content parts (multimodal response).

def generate_image(prompt: str) -> bytes:
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": f"Generate an image: {prompt}",
                }
            ],
            "max_tokens": 512,
        },
        timeout=120,
    )

    if response.status_code != 200:
        print(f"API error {response.status_code}: {response.text}")
        response.raise_for_status()

    result = response.json()
    print("Raw API response keys:", list(result.keys()))

    # Try to extract image data from the response
    # OpenRouter may return image as base64 in content or as a URL
    choices = result.get("choices", [])
    if not choices:
        raise ValueError(f"No choices in response: {result}")

    message = choices[0].get("message", {})
    content = message.get("content", "")

    # Gemini returns images in message['images'] with content=None
    images = message.get("images", [])
    if images:
        for img in images:
            if isinstance(img, dict) and img.get("type") == "image_url":
                image_url = img["image_url"]["url"]
                if image_url.startswith("data:image"):
                    b64_data = image_url.split(",", 1)[1]
                    return base64.b64decode(b64_data)
                else:
                    img_response = requests.get(image_url, timeout=30)
                    img_response.raise_for_status()
                    return img_response.content

    # Handle list content (multimodal response)
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict):
                if part.get("type") == "image_url":
                    image_url = part["image_url"]["url"]
                    if image_url.startswith("data:image"):
                        # Inline base64 data URI
                        b64_data = image_url.split(",", 1)[1]
                        return base64.b64decode(b64_data)
                    else:
                        # External URL — download it
                        img_response = requests.get(image_url, timeout=30)
                        img_response.raise_for_status()
                        return img_response.content
                elif part.get("type") == "text" and "base64" in str(part):
                    # Fallback: base64 string in text field
                    b64_data = part.get("text", "").strip()
                    return base64.b64decode(b64_data)

    # Handle string content with inline data URI
    if isinstance(content, str):
        if content.startswith("data:image"):
            b64_data = content.split(",", 1)[1]
            return base64.b64decode(b64_data)
        # Some models return raw base64
        try:
            return base64.b64decode(content)
        except Exception:
            pass

    # Check for image in response at top level (some APIs return differently)
    if "data" in result:
        for item in result["data"]:
            if "b64_json" in item:
                return base64.b64decode(item["b64_json"])
            if "url" in item:
                img_response = requests.get(item["url"], timeout=30)
                img_response.raise_for_status()
                return img_response.content

    raise ValueError(
        f"Could not extract image from response. Full response:\n{result}"
    )


def main():
    if len(sys.argv) < 2:
        print("Usage: python tools/generate_hero_image.py <image_prompt>")
        sys.exit(1)

    prompt = " ".join(sys.argv[1:])
    print(f"Generating hero image for prompt: {prompt[:80]}...")

    os.makedirs(".tmp", exist_ok=True)

    image_bytes = generate_image(prompt)

    with open(OUTPUT_FILE, "wb") as f:
        f.write(image_bytes)

    size_kb = len(image_bytes) / 1024
    print(f"Hero image saved to {OUTPUT_FILE} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
