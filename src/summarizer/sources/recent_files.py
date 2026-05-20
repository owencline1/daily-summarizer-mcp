from datetime import datetime
from pathlib import Path

from summarizer.util import today_window, windows_home


RECENT_DIR = windows_home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Recent"


def recent_files_today(limit: int = 100) -> dict:
    """Return Windows 'Recent Items' entries touched today.

    Recent Items is a folder of .lnk shortcut files. We use the shortcut file's
    own modification time as a proxy for 'last accessed'.
    """
    if not RECENT_DIR.exists():
        return {"available": False, "reason": f"Recent Items folder not found at {RECENT_DIR}", "files": []}

    start, end = today_window()
    items = []

    for entry in RECENT_DIR.iterdir():
        try:
            if not entry.is_file() or entry.suffix.lower() != ".lnk":
                continue
            mtime = datetime.fromtimestamp(entry.stat().st_mtime)
            if not (start <= mtime < end):
                continue
            items.append({"name": entry.stem, "modified": mtime.isoformat(timespec="minutes")})
        except OSError:
            continue

    items.sort(key=lambda x: x["modified"], reverse=True)
    return {"available": True, "count": len(items), "files": items[:limit]}
