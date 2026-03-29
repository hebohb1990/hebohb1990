# Gmail Market Intelligence Agent

Connects to your Gmail account via the Gmail API, reads market intelligence reports from `@fundstratdirect.com`, and provides concise summaries.

## Setup

### 1. Google Cloud Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Enable the **Gmail API** (`APIs & Services > Enable APIs and Services`)
4. Create OAuth 2.0 credentials:
   - Go to `APIs & Services > Credentials`
   - Click `Create Credentials > OAuth client ID`
   - Choose **Desktop app**
   - Download the JSON file and save it as `credentials.json` in this project directory

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Agent

```bash
# First run will open a browser for Gmail authorization
python gmail_market_intel_agent.py

# Options
python gmail_market_intel_agent.py --days 7        # Reports from last 7 days (default)
python gmail_market_intel_agent.py --days 30       # Reports from last 30 days
python gmail_market_intel_agent.py --limit 10      # Limit to 10 emails
python gmail_market_intel_agent.py --output report.md  # Save summary to file
```

## How It Works

1. Authenticates with Gmail using OAuth 2.0
2. Searches for emails from `@fundstratdirect.com`
3. Extracts subject, date, and body content
4. Generates a structured summary of each report
5. Outputs the summaries to the console or a file

## Files

- `gmail_market_intel_agent.py` - Main agent script
- `gmail_auth.py` - Gmail OAuth authentication helper
- `email_parser.py` - Email content extraction and parsing
- `summarizer.py` - Report summarization logic
- `requirements.txt` - Python dependencies
- `credentials.json` - Your Google OAuth credentials (not committed)
