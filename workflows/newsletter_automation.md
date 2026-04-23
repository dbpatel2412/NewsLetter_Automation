# Newsletter Automation Workflow

## Objective
Generate and send a fully formatted HTML newsletter on a given topic, including researched content and an AI-generated hero image, delivered via Gmail.

## Required Inputs
- **topic**: The newsletter subject (e.g., "The rise of urban farming")
- **recipient_email**: Who to send the newsletter to
- **subject_line**: Email subject (e.g., "Newsletter: The Rise of Urban Farming")

## Prerequisites
- `.env` populated with `OPENROUTER_API_KEY` and `GMAIL_SENDER_EMAIL`
- `credentials.json` in project root (Google OAuth2 Desktop credentials)
- `token.json` exists (run `tools/setup_gmail.py` once if not)
- Dependencies installed: `pip install -r requirements.txt`

## Pipeline Steps

### Step 1: Research the Topic
```bash
python tools/research_topic.py "<topic>"
```
**Output:** `.tmp/research.json`
**What to check:** File exists and contains `facts`, `statistics`, `trends`, `context` keys with non-empty content.

### Step 2: Write Newsletter Content
```bash
python tools/write_content.py "<topic>"
```
**Reads:** `.tmp/research.json`
**Output:** `.tmp/content.json`
**What to check:** File contains `headline`, `subheadline`, `intro`, `sections` (array of 3), `key_stats` (array of 3), `cta`, `image_prompt` fields. If any field is missing or empty, re-run this step.

### Step 3: Generate Hero Image
Use the `image_prompt` value from `.tmp/content.json` as the argument:
```bash
python tools/generate_hero_image.py "<image_prompt from content.json>"
```
**Output:** `.tmp/hero_image.png`
**What to check:** File is a valid PNG and visually relevant to the topic. If the image is blank or irrelevant, try re-running with a refined prompt.

**Known behavior:** `google/gemini-2.5-flash-image-preview` returns image data as base64 inside the chat completion response content. The tool extracts and decodes this automatically. If you get an unexpected response format, check the raw API response and update the parsing logic in `tools/generate_hero_image.py`.

### Step 4: Format the HTML Newsletter
```bash
python tools/format_newsletter.py
```
**Reads:** `.tmp/content.json`, `.tmp/hero_image.png`
**Output:** `.tmp/newsletter.html`
**What to check:** Open the file in a browser. Verify hero image displays, all sections appear, stats look like callouts, and the CTA button is present.
**Template:** Dark mode futuristic theme (confirmed canonical 2026-04-22). Background `#080c14`, cyan `#00ffe7` accents, violet `#7c3aed` section labels, monospace `// PREFIX` style headers, ghost CTA button. Do not change this template without user approval.

### Step 5: Send the Email
```bash
python tools/send_email.py "<recipient_email>" "<subject_line>"
```
**Reads:** `.tmp/newsletter.html`
**What to check:** Script prints a message ID. Check the recipient inbox. If not received within 2 minutes, check spam.

---

## Error Handling

### OpenRouter Rate Limits
Free models have rate limits. If you get a 429 error:
- Wait 60 seconds and retry
- Check OpenRouter dashboard for quota status
- As a fallback, switch to another free model in the relevant tool (e.g., `meta-llama/llama-3.3-70b-instruct:free`)

### Image Generation Fails or Returns No Image
- The Gemini image model may occasionally return text instead of an image
- Re-run `tools/generate_hero_image.py` with a simpler, more descriptive prompt
- Avoid abstract or ambiguous prompts — be specific about subject, style, and lighting

### Gmail Auth Errors
- If `token.json` is missing: run `python tools/setup_gmail.py`
- If token is expired: delete `token.json` and re-run `tools/setup_gmail.py`
- If `credentials.json` is missing: download from Google Cloud Console (see setup instructions)

### JSON Parsing Errors in write_content.py
The model occasionally wraps JSON in markdown code fences. The tool strips these automatically. If parsing still fails, re-run — the free model output is non-deterministic.

---

## Full Example Run

```bash
# Set your topic
TOPIC="The rise of urban farming"
RECIPIENT="you@example.com"
SUBJECT="Newsletter: The Rise of Urban Farming"

python tools/research_topic.py "$TOPIC"
python tools/write_content.py "$TOPIC"

# Read image_prompt from content.json, then:
python tools/generate_hero_image.py "Lush vertical garden inside a modern city apartment building, warm golden lighting, photorealistic, editorial style"

python tools/format_newsletter.py
python tools/send_email.py "$RECIPIENT" "$SUBJECT"
```

---

## Notes & Learnings

- **Working free model (as of 2026-04-22):** `openai/gpt-oss-120b:free` — `google/gemma-4-31b-it:free` and `meta-llama/llama-3.3-70b-instruct:free` were rate-limited upstream via Venice. If this one stops working, test others from the `/api/v1/models` list.
- **Gemini image response format:** Image data lives in `message['images']` (not `message['content']`, which is `None`). Each entry is `{"type": "image_url", "image_url": {"url": "data:image/png;base64,..."}}`. The tool handles this correctly.
- **Correct image model ID:** `google/gemini-3.1-flash-image-preview` — `google/gemini-2.5-flash-image` hits rate limits. Always include `"max_tokens": 512` in the image API request or OpenRouter will pre-reserve too many tokens and return 402.
- Gmail API `send` requires the message to be base64url-encoded.
- Inline base64 images in HTML email are blocked by some email clients (Outlook). For maximum compatibility, consider hosting the image and using a URL instead. For personal/small-scale use, base64 is fine.
