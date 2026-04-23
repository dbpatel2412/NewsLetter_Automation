"""
One-time Gmail OAuth2 setup script.

Before running:
1. Go to https://console.cloud.google.com/
2. Create a project (or use existing)
3. Enable the Gmail API
4. Go to Credentials -> Create Credentials -> OAuth 2.0 Client ID
5. Application type: Desktop app
6. Download JSON -> save as credentials.json in the project root

Then run: python tools/setup_gmail.py
A browser window will open asking you to authorize Gmail access.
token.json will be saved to the project root for future use.
"""

import os
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"


def main():
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"Error: {CREDENTIALS_FILE} not found in project root.")
        print(__doc__)
        raise SystemExit(1)

    print("Starting Gmail OAuth2 authorization flow...")
    print("A browser window will open. Sign in and grant Gmail send permissions.")

    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    creds = flow.run_local_server(port=0)

    with open(TOKEN_FILE, "w") as f:
        f.write(creds.to_json())

    print(f"\nAuthorization successful. Credentials saved to {TOKEN_FILE}")
    print("You can now run the newsletter pipeline.")


if __name__ == "__main__":
    main()
