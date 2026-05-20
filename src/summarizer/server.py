from mcp.server.fastmcp import FastMCP

from summarizer.sources.browser import chrome_history_today
from summarizer.sources.claude_code import claude_code_sessions_today
from summarizer.sources.powershell import recent_commands
from summarizer.sources.recent_files import recent_files_today


mcp = FastMCP("daily-summarizer")


@mcp.tool()
def get_terminal_commands(limit: int = 200) -> dict:
    """Return the last N PowerShell commands from the user's history file."""
    return recent_commands(limit=limit)


@mcp.tool()
def get_browser_activity(limit: int = 200, work_only: bool = True) -> dict:
    """Return today's Chrome browsing history (URLs and page titles).

    When `work_only` is True (default), obvious leisure visits (poker game
    sites, golf/sports, non-work YouTube, social media) are filtered out.
    Poker bot research (Tesseract, OpenCV, screen capture, etc.) is kept.
    """
    return chrome_history_today(limit=limit, work_only=work_only)


@mcp.tool()
def get_claude_code_sessions() -> dict:
    """Return today's Claude Code sessions with the user's prompts and project context."""
    return claude_code_sessions_today()


@mcp.tool()
def get_recent_files(limit: int = 100, work_only: bool = True) -> dict:
    """Return files opened or modified today, as recorded in Windows Recent Items.

    When `work_only` is True (default), filenames matching leisure patterns
    (golf, poker game sites, etc.) are filtered out.
    """
    return recent_files_today(limit=limit, work_only=work_only)


@mcp.tool()
def get_everything_today(work_only: bool = True) -> dict:
    """Return a single payload combining all four sources for a daily summary.

    By default, leisure activity (golf, non-work YouTube, poker game sites) is
    filtered from browser and recent-files results. Poker bot dev work is kept.
    Pass `work_only=False` to get the unfiltered view.
    """
    return {
        "terminal": recent_commands(limit=200),
        "browser": chrome_history_today(limit=200, work_only=work_only),
        "claude_code": claude_code_sessions_today(),
        "recent_files": recent_files_today(limit=100, work_only=work_only),
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
