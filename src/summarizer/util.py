from datetime import datetime, time, timedelta
from pathlib import Path


def today_window() -> tuple[datetime, datetime]:
    now = datetime.now()
    start = datetime.combine(now.date(), time.min)
    end = start + timedelta(days=1)
    return start, end


def windows_home() -> Path:
    return Path.home()
