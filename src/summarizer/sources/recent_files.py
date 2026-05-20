from datetime import datetime
from pathlib import Path

from summarizer.filters import is_work_filename
from summarizer.util import today_window, windows_home


RECENT_DIR = windows_home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Recent"


def recent_files_today(limit: int = 100, work_only: bool = True) -> dict:
    """Return Windows 'Recent Items' entries touched today.

    Recent Items is a folder of .lnk shortcut files. We use the shortcut file's
    own modification time as a proxy for 'last accessed'. When `work_only` is
    True, filenames matching leisure patterns are filtered out.
    """
    if not RECENT_DIR.exists():
        return {"available": False, "reason": f"Recent Items folder not found at {RECENT_DIR}", "files": []}

    start, end = today_window()
    items = []
    filtered = 0

    for entry in RECENT_DIR.iterdir():
        try:
            if not entry.is_file() or entry.suffix.lower() != ".lnk":
                continue
            mtime = datetime.fromtimestamp(entry.stat().st_mtime)
            if not (start <= mtime < end):
                continue
            name = entry.stem
            if work_only and not is_work_filename(name):
                filtered += 1
                continue
            items.append({"name": name, "modified": mtime.isoformat(timespec="minutes")})
        except OSError:
            continue

    items.sort(key=lambda x: x["modified"], reverse=True)
    return {
        "available": True,
        "count": len(items),
        "filtered_out": filtered if work_only else 0,
        "files": items[:limit],
    }
