"""Heuristic content filters for separating internship/work activity from leisure.

The default behavior is permissive: we only drop things that clearly match a
leisure pattern. Anything ambiguous is kept — this is a log, not a courtroom.

Edit the lists below to tune to your own activity. The filter is intentionally
keyword-based (not ML) so you can read the rules and reason about why something
got dropped.
"""

from __future__ import annotations

import re


# Anything matching these is kept even if it also matches a leisure pattern.
# Poker bot research is the main reason this list exists: image OCR libraries
# and screen-capture tools would otherwise look ambiguous.
POKER_BOT_KEYWORDS = [
    "tesseract",
    "opencv",
    "pyautogui",
    "mss screen",
    "screen capture",
    "card recognition",
    "card detection",
    "treys",
    "pokerkit",
    "pypokerengine",
    "hand evaluator",
    "holdem solver",
    "gto solver",
    "poker bot",
    "pokerbot",
]


# Positive work signal. Used to rescue YouTube/Reddit visits when the title
# clearly indicates dev/AI content.
WORK_KEYWORDS = [
    # AI / ML
    "anthropic", "claude", "openai", "gpt", "llm", "agent",
    "machine learning", "ml ", "ai ", "neural", "embedding", "rag",
    "ollama", "huggingface", "hugging face", "langchain", "llama",
    "mcp", "model context protocol",
    # Programming
    "python", "javascript", "typescript", "rust", "golang",
    "react", "vue", "next.js", "node", "django", "flask", "fastapi",
    "sqlite", "postgres", "docker", "kubernetes",
    # Web / design
    "html", "css", "tailwind", "figma", "ui design", "ux design",
    # Dev meta
    "github", "gitlab", "stack overflow", "stackoverflow",
    "documentation", "docs.", "api reference",
    # Finance tooling (since the user builds market tools)
    "sec filing", "edgar", "yfinance", "polygon.io", "alpha vantage",
]


# Explicit leisure denylist. Anything matching here is dropped unless it also
# matches POKER_BOT_KEYWORDS or WORK_KEYWORDS.
LEISURE_PATTERNS = [
    # Poker game sites (the act of playing, not bot dev)
    r"\bpokerstars\b",
    r"\bggpoker\b",
    r"\bgg\s*poker\b",
    r"\bclubgg\b",
    r"\bclub\s*gg\b",
    r"\bwptgold\b",
    r"\bwpt\s*gold\b",
    r"\bamericascardroom\b",
    r"\bacrpoker\b",
    r"\bpartypoker\b",
    r"\bignition\s*casino\b",
    r"\bbovada\b",
    r"\bwsop\b",
    # Sports / golf
    r"\bgolf\b",
    r"\bpga\b",
    r"\bespn\b",
    r"\bnfl\b", r"\bnba\b", r"\bmlb\b", r"\bnhl\b",
    # Streaming / video that isn't tutorials
    r"\btwitch\.tv\b",
    r"\bnetflix\b",
    r"\bhulu\b",
    r"\bhbomax\b",
    r"\bdisneyplus\b",
    # Social
    r"\btiktok\b",
    r"\binstagram\b",
    r"\bfacebook\.com\b",
    r"\bsnapchat\b",
    # General news / entertainment
    r"\bdailymail\b",
    r"\btmz\b",
    # Shopping (mostly noise; rarely work)
    r"\bebay\b",
    r"\bbestbuy\b",
]

_LEISURE_RE = re.compile("|".join(LEISURE_PATTERNS), flags=re.IGNORECASE)


def _text_for(url: str, title: str | None) -> str:
    return f"{url} {title or ''}".lower()


def matches_any(text: str, keywords: list[str]) -> bool:
    return any(kw.lower() in text for kw in keywords)


def is_work_related(url: str, title: str | None) -> bool:
    """Return True if this visit/file looks internship-relevant.

    Rules (in order):
      1. If poker-bot keywords appear, keep (bot dev overrides leisure).
      2. If explicit leisure pattern matches, drop.
      3. YouTube/Reddit are kept only when work keywords also appear in the title.
      4. Otherwise, keep (default permissive).
    """
    text = _text_for(url, title)

    if matches_any(text, POKER_BOT_KEYWORDS):
        return True

    if _LEISURE_RE.search(text):
        return False

    url_lower = url.lower()
    if "youtube.com" in url_lower or "youtu.be" in url_lower:
        return matches_any(text, WORK_KEYWORDS)
    if "reddit.com" in url_lower:
        return matches_any(text, WORK_KEYWORDS)

    return True


def is_work_filename(name: str) -> bool:
    """Same idea, but applied to a bare filename (no URL)."""
    return is_work_related("", name)
