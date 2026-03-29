"""Gmail OAuth 2.0 authentication helper."""

import json
import os
import sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow, Flow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
TOKEN_PATH = "token.json"
CREDENTIALS_PATH = "credentials.json"


def _detect_credential_type(path):
    """Detect whether credentials.json is a 'web' or 'installed' (desktop) app."""
    with open(path) as f:
        data = json.load(f)
    if "web" in data:
        return "web"
    return "installed"


def authenticate():
    """Authenticate with Gmail API and return the service object.

    Supports both 'web' and 'installed' (Desktop app) OAuth credentials.
    On first run, opens a browser for OAuth consent. Subsequent runs
    use the cached token.json file.
    """
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                print(
                    "ERROR: credentials.json not found.\n"
                    "Download your OAuth 2.0 credentials from Google Cloud Console\n"
                    "and save them as 'credentials.json' in this directory.\n"
                    "See README.md for setup instructions."
                )
                sys.exit(1)

            cred_type = _detect_credential_type(CREDENTIALS_PATH)

            if cred_type == "web":
                flow = Flow.from_client_secrets_file(
                    CREDENTIALS_PATH,
                    scopes=SCOPES,
                    redirect_uri="http://localhost:8080/",
                )
                auth_url, _ = flow.authorization_url(prompt="consent")
                print(f"\nOpen this URL in your browser to authorize:\n\n  {auth_url}\n")
                code = input("Enter the authorization code: ").strip()
                flow.fetch_token(code=code)
                creds = flow.credentials
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_PATH, SCOPES
                )
                creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)
