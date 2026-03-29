"""Summarization logic for Fundstrat market intelligence reports."""

import re
import textwrap


# Key sections/topics commonly found in Fundstrat reports
MARKET_KEYWORDS = [
    "S&P", "Nasdaq", "Dow", "Russell",
    "Bitcoin", "BTC", "ETH", "crypto",
    "bull", "bear", "rally", "correction", "pullback",
    "support", "resistance", "breakout",
    "earnings", "revenue", "EPS",
    "Fed", "FOMC", "interest rate", "inflation", "CPI", "PPI",
    "buy", "sell", "overweight", "underweight",
    "target", "price target", "upside", "downside",
    "sector", "rotation",
    "GDP", "employment", "jobs", "payroll",
]


def summarize_email(email_detail, max_body_chars=8000):
    """Generate a structured summary of a single email report."""
    subject = email_detail["subject"]
    date = email_detail.get("date")
    date_display = date.strftime("%Y-%m-%d %H:%M") if date else email_detail.get("date_str", "Unknown date")
    body = email_detail["body"][:max_body_chars]

    key_points = _extract_key_points(body)
    tickers = _extract_tickers(body)

    summary = {
        "subject": subject,
        "date": date_display,
        "sender": email_detail["sender"],
        "key_points": key_points,
        "tickers_mentioned": tickers,
        "preview": _make_preview(body, 500),
    }

    return summary


def format_summary(summary):
    """Format a single email summary as readable text."""
    lines = []
    lines.append(f"## {summary['subject']}")
    lines.append(f"**Date:** {summary['date']}  ")
    lines.append(f"**From:** {summary['sender']}")
    lines.append("")

    if summary["key_points"]:
        lines.append("**Key Points:**")
        for point in summary["key_points"]:
            lines.append(f"- {point}")
        lines.append("")

    if summary["tickers_mentioned"]:
        lines.append(f"**Tickers Mentioned:** {', '.join(sorted(summary['tickers_mentioned']))}")
        lines.append("")

    lines.append("**Preview:**")
    lines.append(summary["preview"])
    lines.append("")
    lines.append("---")
    lines.append("")

    return "\n".join(lines)


def format_all_summaries(summaries):
    """Format all summaries into a complete report."""
    lines = []
    lines.append("# Fundstrat Market Intelligence Summary")
    lines.append(f"**Reports found:** {len(summaries)}")
    lines.append("")
    lines.append("---")
    lines.append("")

    for s in summaries:
        lines.append(format_summary(s))

    return "\n".join(lines)


def _extract_key_points(body):
    """Extract key sentences that contain market-relevant keywords."""
    sentences = re.split(r"(?<=[.!?])\s+", body)
    scored = []

    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 15 or len(sentence) > 500:
            continue

        score = sum(1 for kw in MARKET_KEYWORDS if kw.lower() in sentence.lower())
        if score > 0:
            scored.append((score, sentence))

    scored.sort(key=lambda x: x[0], reverse=True)

    seen = set()
    key_points = []
    for _, sentence in scored[:8]:
        normalized = sentence.lower().strip()
        if normalized not in seen:
            seen.add(normalized)
            key_points.append(sentence)
        if len(key_points) >= 5:
            break

    return key_points


def _extract_tickers(body):
    """Extract stock/crypto ticker symbols from the body."""
    # Match $TICKER or standalone uppercase 1-5 letter words that look like tickers
    dollar_tickers = set(re.findall(r"\$([A-Z]{1,5})\b", body))

    known_tickers = {
        "AAPL", "MSFT", "GOOGL", "GOOG", "AMZN", "META", "TSLA", "NVDA",
        "AMD", "INTC", "NFLX", "DIS", "JPM", "BAC", "GS", "WFC",
        "BTC", "ETH", "SOL", "XRP", "DOGE", "ADA",
        "SPY", "QQQ", "IWM", "DIA", "VTI", "VOO",
        "XLF", "XLK", "XLE", "XLV", "XLI", "XLP", "XLU", "XLRE",
    }

    found_known = set()
    for ticker in known_tickers:
        if re.search(rf"\b{ticker}\b", body):
            found_known.add(ticker)

    return dollar_tickers | found_known


def _make_preview(body, max_length):
    """Create a short preview of the body text."""
    # Remove excessive whitespace
    clean = re.sub(r"\n{3,}", "\n\n", body)
    clean = clean.strip()

    if len(clean) <= max_length:
        return clean

    truncated = clean[:max_length]
    last_period = truncated.rfind(".")
    if last_period > max_length // 2:
        truncated = truncated[: last_period + 1]
    else:
        truncated = truncated.rsplit(" ", 1)[0] + "..."

    return truncated
