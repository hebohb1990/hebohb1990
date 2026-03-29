"""Email content extraction and parsing utilities."""

import base64
import re
from datetime import datetime, timedelta, timezone

from bs4 import BeautifulSoup
import html2text


def build_query(sender_domain, days):
    """Build a Gmail search query for emails from the given domain within a date range."""
    after_date = datetime.now(timezone.utc) - timedelta(days=days)
    date_str = after_date.strftime("%Y/%m/%d")
    return f"from:{sender_domain} after:{date_str}"


def fetch_emails(service, query, limit):
    """Fetch emails matching the query, returning message metadata and IDs."""
    messages = []
    page_token = None

    while len(messages) < limit:
        max_results = min(limit - len(messages), 100)
        result = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results, pageToken=page_token)
            .execute()
        )

        batch = result.get("messages", [])
        if not batch:
            break

        messages.extend(batch)
        page_token = result.get("nextPageToken")
        if not page_token:
            break

    return messages[:limit]


def get_email_detail(service, msg_id):
    """Fetch full email content and parse it into a structured dict."""
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=msg_id, format="full")
        .execute()
    )

    headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}

    subject = headers.get("Subject", "(no subject)")
    sender = headers.get("From", "unknown")
    date_str = headers.get("Date", "")
    date = _parse_date(date_str)

    body_html = _extract_body(msg["payload"], "text/html")
    body_plain = _extract_body(msg["payload"], "text/plain")

    if body_html:
        body_text = _html_to_text(body_html)
    elif body_plain:
        body_text = body_plain
    else:
        body_text = "(no body content)"

    return {
        "id": msg_id,
        "subject": subject,
        "sender": sender,
        "date": date,
        "date_str": date_str,
        "body": body_text.strip(),
    }


def _extract_body(payload, mime_type):
    """Recursively extract body content of the specified MIME type."""
    if payload.get("mimeType") == mime_type:
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")

    for part in payload.get("parts", []):
        result = _extract_body(part, mime_type)
        if result:
            return result

    return None


def _html_to_text(html_content):
    """Convert HTML email content to clean plain text."""
    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = True
    converter.body_width = 0
    return converter.handle(html_content)


def _parse_date(date_str):
    """Best-effort parse of email date header."""
    if not date_str:
        return None

    # Remove timezone name in parentheses, e.g. "(EST)"
    date_str = re.sub(r"\s*\(.*?\)\s*$", "", date_str).strip()

    formats = [
        "%a, %d %b %Y %H:%M:%S %z",
        "%d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S",
        "%d %b %Y %H:%M:%S",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    return None
