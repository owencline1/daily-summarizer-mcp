"""Tests for the work/leisure classification filter.

These tests pin the contract for `is_work_related` so future tuning of the
keyword lists doesn't silently break things. If you change LEISURE_PATTERNS
or POKER_BOT_KEYWORDS, run these tests and update any assertions that flip.
"""

from summarizer.filters import is_work_filename, is_work_related


# -- Things we expect to KEEP --

def test_keeps_anthropic_docs():
    assert is_work_related("https://anthropic.com/docs/mcp", "MCP docs") is True


def test_keeps_github():
    assert is_work_related("https://github.com/anthropic/mcp", "MCP SDK") is True


def test_keeps_stackoverflow():
    assert is_work_related(
        "https://stackoverflow.com/questions/123/python-sqlite",
        "Python sqlite read-only mode",
    ) is True


def test_keeps_python_docs():
    assert is_work_related("https://docs.python.org/3/library/sqlite3.html", "sqlite3 docs") is True


def test_keeps_youtube_when_title_is_dev_content():
    assert is_work_related(
        "https://youtube.com/watch?v=abc",
        "Build an MCP server in Python",
    ) is True


def test_keeps_poker_bot_research_tesseract():
    assert is_work_related(
        "https://example.com/tesseract-install",
        "Tesseract OCR install guide",
    ) is True


def test_keeps_poker_bot_research_opencv():
    assert is_work_related(
        "https://opencv.org/tutorial",
        "OpenCV screen capture tutorial",
    ) is True


# -- Things we expect to DROP --

def test_drops_pokerstars():
    assert is_work_related("https://pokerstars.com/lobby", "6-max NLH") is False


def test_drops_wptgold_play():
    assert is_work_related("https://www.wptgold.com/table/1234", "NLH 6-max") is False


def test_drops_youtube_golf():
    assert is_work_related(
        "https://youtube.com/watch?v=xyz",
        "Tiger Woods highlights",
    ) is False


def test_drops_youtube_when_title_has_no_work_signal():
    assert is_work_related(
        "https://youtube.com/watch?v=lmn",
        "Best dad jokes of 2026",
    ) is False


def test_drops_espn():
    assert is_work_related("https://espn.com/nba", "NBA scores") is False


def test_drops_twitch():
    assert is_work_related("https://twitch.tv/somestreamer", "Live now") is False


# -- Edge cases --

def test_keeps_unknown_neutral_url():
    # Default-permissive: if we can't classify it, keep it.
    assert is_work_related("https://example.com/whatever", "Some Title") is True


def test_keeps_when_title_is_none():
    assert is_work_related("https://github.com/owencline1/daily-summarizer-mcp", None) is True


def test_poker_bot_wins_over_leisure_in_combined_text():
    # Even though "pokerstars" is in the URL, the title mentions Tesseract — bot wins.
    assert is_work_related(
        "https://pokerstars.com/help",
        "Using Tesseract OCR to read cards",
    ) is True


# -- Filename helper --

def test_filename_helper_keeps_code_file():
    assert is_work_filename("daily_summary.py") is True


def test_filename_helper_drops_poker_screenshot_filename():
    # A screenshot named for the poker table viewer with no bot-dev signal — drop.
    assert is_work_filename("wptgold table NLH 6-max screenshot") is False


def test_filename_helper_keeps_bot_dev_screenshot():
    # Same image, but the filename says it's for the bot's OCR pipeline — keep.
    assert is_work_filename("wptgold tesseract test capture") is True
