from pathlib import Path

from summarizer.util import windows_home


HISTORY_PATH = windows_home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "PowerShell" / "PSReadLine" / "ConsoleHost_history.txt"


def recent_commands(limit: int = 200) -> dict:
    """Return the last `limit` PowerShell commands.

    PSReadLine doesn't write timestamps, so we can't filter to today exactly.
    We return the tail of the file, which is a good proxy for recent activity.
    """
    if not HISTORY_PATH.exists():
        return {"available": False, "reason": f"History file not found at {HISTORY_PATH}", "commands": []}

    text = HISTORY_PATH.read_text(encoding="utf-8", errors="replace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return {
        "available": True,
        "path": str(HISTORY_PATH),
        "total_in_file": len(lines),
        "commands": lines[-limit:],
    }
