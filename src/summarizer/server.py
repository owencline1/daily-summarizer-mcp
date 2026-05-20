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
def get_browser_activity(limit: int = 200) -> dict:
    """Return today's Chrome browsing history (URLs and page titles)."""
    return chrome_history_today(limit=limit)


@mcp.tool()
def get_claude_code_sessions() -> dict:
    """Return today's Claude Code sessions with the user's prompts and project context."""
    return claude_code_sessions_today()


@mcp.tool()
def get_recent_files(limit: int = 100) -> dict:
    """Return files opened or modified today, as recorded in Windows Recent Items."""
    return recent_files_today(limit=limit)


@mcp.tool()
def get_everything_today() -> dict:
    """Return a single payload combining all four sources for a daily summary."""
    return {
        "terminal": recent_commands(limit=200),
        "browser": chrome_history_today(limit=200),
        "claude_code": claude_code_sessions_today(),
        "recent_files": recent_files_today(limit=100),
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
