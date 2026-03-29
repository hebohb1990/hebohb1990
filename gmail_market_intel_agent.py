#!/usr/bin/env python3
"""Gmail Market Intelligence Agent.

Connects to Gmail, reads market intelligence reports from @fundstratdirect.com,
and provides structured summaries.
"""

import argparse
import sys

from gmail_auth import authenticate
from email_parser import build_query, fetch_emails, get_email_detail
from summarizer import summarize_email, format_all_summaries

SENDER_DOMAIN = "@fundstratdirect.com"


def main():
    parser = argparse.ArgumentParser(
        description="Read and summarize Fundstrat market intelligence reports from Gmail"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Number of days to look back (default: 7)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of emails to process (default: 20)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Save summary to a file (e.g., report.md)",
    )
    args = parser.parse_args()

    print("Authenticating with Gmail...")
    service = authenticate()

    query = build_query(SENDER_DOMAIN, args.days)
    print(f"Searching for emails: {query}")

    messages = fetch_emails(service, query, args.limit)
    if not messages:
        print(f"No emails found from {SENDER_DOMAIN} in the last {args.days} days.")
        sys.exit(0)

    print(f"Found {len(messages)} email(s). Processing...")

    summaries = []
    for i, msg in enumerate(messages, 1):
        print(f"  Reading email {i}/{len(messages)}...", end="\r")
        detail = get_email_detail(service, msg["id"])
        summary = summarize_email(detail)
        summaries.append(summary)

    print()

    report = format_all_summaries(summaries)

    if args.output:
        with open(args.output, "w") as f:
            f.write(report)
        print(f"Summary saved to {args.output}")
    else:
        print()
        print(report)


if __name__ == "__main__":
    main()
