import shutil
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path

from summarizer.util import today_window, windows_home


CHROME_HISTORY = windows_home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data" / "Default" / "History"

CHROME_EPOCH_OFFSET_US = 11_644_473_600_000_000


def _to_chrome_time(dt: datetime) -> int:
    return int(dt.timestamp() * 1_000_000) + CHROME_EPOCH_OFFSET_US


def chrome_history_today(limit: int = 200) -> dict:
    """Return today's Chrome browsing history.

    Chrome locks its History DB while running, so we copy it to a temp file first.
    """
    if not CHROME_HISTORY.exists():
        return {"available": False, "reason": f"Chrome history not found at {CHROME_HISTORY}", "visits": []}

    start, end = today_window()
    start_us = _to_chrome_time(start)
    end_us = _to_chrome_time(end)

    with tempfile.TemporaryDirectory() as tmpdir:
        copy_path = Path(tmpdir) / "History"
        try:
            shutil.copy2(CHROME_HISTORY, copy_path)
        except PermissionError as e:
            return {"available": False, "reason": f"Could not copy Chrome DB (is Chrome running?): {e}", "visits": []}

        conn = sqlite3.connect(f"file:{copy_path}?mode=ro", uri=True)
        try:
            rows = conn.execute(
                """
                SELECT urls.url, urls.title, visits.visit_time
                FROM visits
                JOIN urls ON urls.id = visits.url
                WHERE visits.visit_time BETWEEN ? AND ?
                ORDER BY visits.visit_time DESC
                LIMIT ?
                """,
                (start_us, end_us, limit),
            ).fetchall()
        finally:
            conn.close()

    visits = [{"url": url, "title": title or ""} for url, title, _ in rows]
    return {"available": True, "count": len(visits), "visits": visits}
