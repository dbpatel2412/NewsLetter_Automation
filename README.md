
Setup Instructions
Prerequisites
Python 3.10 or higher
A free OpenRouter account
A Google account (for sending via Gmail)
Step 1 — Clone the repository

git clone https://github.com/YOUR-USERNAME/newsletter-demo.git
cd newsletter-demo
Step 2 — Install dependencies

pip install -r requirements.txt
Step 3 — Set up your OpenRouter API key
Go to openrouter.ai and sign up for a free account
Navigate to Keys in your dashboard and create a new API key
Create a file called .env in the project root:

OPENROUTER_API_KEY=your_key_here
GMAIL_SENDER_EMAIL=your_gmail@gmail.com
.env is gitignored — it will never be committed to GitHub.

Step 4 — Set up Gmail (one-time)
This pipeline sends emails through your Gmail account using Google's official API.

4a. Create a Google Cloud project

Go to console.cloud.google.com
Click Select a project → New Project, give it any name, and click Create
4b. Enable the Gmail API

In the left menu go to APIs & Services → Library
Search for Gmail API and click Enable
4c. Create OAuth credentials

Go to APIs & Services → Credentials
Click Create Credentials → OAuth 2.0 Client ID
If prompted to configure the consent screen:
Choose External, click Create
Fill in App name (anything) and your email, then save
On the Scopes step click Save and Continue
On the Test users step, add your own Gmail address, then save
Back on Create Credentials, set Application type to Desktop app
Click Create, then Download JSON
Rename the downloaded file to credentials.json and place it in the project root
credentials.json is gitignored — keep it private.

4d. Authorize the app

Run this once to open a browser authorization window:


python tools/setup_gmail.py
A browser tab will open. Sign in with your Gmail account and click Allow. This generates a token.json file in the project root — you won't need to do this again unless the token expires.

Step 5 — Run the newsletter pipeline

# 1. Research the topic
python tools/research_topic.py "Your topic here"

# 2. Write newsletter content
python tools/write_content.py "Your topic here"

# 3. Generate hero image (uses image_prompt from step 2)
python tools/generate_hero_image.py "Your image prompt here"

# 4. Format as HTML email
python tools/format_newsletter.py

# 5. Send it
python tools/send_email.py "recipient@example.com" "Your Email Subject"
To get the image prompt generated in step 2:


python -c "import json; d=json.load(open('.tmp/content.json')); print(d['image_prompt'])"
Troubleshooting
Problem	Fix
429 Too Many Requests on research or content steps	Wait 60 seconds and retry. Free model rate limits reset quickly.
402 Payment Required on image generation	Your OpenRouter account is out of free credits. Add a small credit balance at openrouter.ai/settings/credits — image generation costs fractions of a cent.
token.json missing or expired	Delete token.json and re-run python tools/setup_gmail.py
credentials.json missing	Repeat Step 4c above to download it again from Google Cloud Console
Email not received	Check spam. Gmail API sends are occasionally filtered.
Project structure

newsletter-demo/
├── tools/
│   ├── research_topic.py       # Step 1: research via OpenRouter
│   ├── write_content.py        # Step 2: write newsletter content
│   ├── generate_hero_image.py  # Step 3: generate hero image via Gemini
│   ├── format_newsletter.py    # Step 4: build HTML email
│   ├── send_email.py           # Step 5: send via Gmail API
│   └── setup_gmail.py          # One-time Gmail OAuth setup
├── workflows/
│   └── newsletter_automation.md  # Full pipeline SOP
├── .env                        # Your secrets (not in repo)
├── credentials.json            # Google OAuth (not in repo)
├── token.json                  # Gmail token (not in repo)
└── requirements.txt
