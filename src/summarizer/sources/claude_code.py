import json
from datetime import datetime
from pathlib import Path

from summarizer.util import today_window, windows_home


PROJECTS_DIR = windows_home() / ".claude" / "projects"


def _decode_project_dir(name: str) -> str:
    """Claude Code encodes paths by replacing : and / and \\ with - and -- in places.
    We can't reverse it perfectly, but we leave it close enough for a human reader.
    """
    return name.replace("--", ":\\").replace("-", "\\")


def _parse_iso(ts: str) -> datetime | None:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
    except Exception:
        return None


def claude_code_sessions_today(max_prompt_chars: int = 300) -> dict:
    """Return one entry per Claude Code session active today, with user prompts."""
    if not PROJECTS_DIR.exists():
        return {"available": False, "reason": f"No Claude Code projects dir at {PROJECTS_DIR}", "sessions": []}

    start, end = today_window()
    sessions = []

    for project_dir in PROJECTS_DIR.iterdir():
        if not project_dir.is_dir():
            continue
        for jsonl_path in project_dir.glob("*.jsonl"):
            mtime = datetime.fromtimestamp(jsonl_path.stat().st_mtime)
            if not (start <= mtime < end):
                continue

            title = None
            prompts: list[str] = []
            cwd = None

            try:
                for line in jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines():
                    if not line.strip():
                        continue
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    if record.get("type") == "ai-title" and record.get("aiTitle"):
                        title = record["aiTitle"]
                    if cwd is None and record.get("cwd"):
                        cwd = record["cwd"]

                    if record.get("type") == "user":
                        ts = _parse_iso(record.get("timestamp", ""))
                        if ts is None or not (start <= ts < end):
                            continue
                        msg = record.get("message") or {}
                        content = msg.get("content")
                        if isinstance(content, str) and content.strip():
                            prompts.append(content.strip()[:max_prompt_chars])
            except OSError:
                continue

            if not prompts and not title:
                continue

            sessions.append({
                "session_id": jsonl_path.stem,
                "project": cwd or _decode_project_dir(project_dir.name),
                "title": title,
                "prompt_count": len(prompts),
                "prompts": prompts,
            })

    return {"available": True, "count": len(sessions), "sessions": sessions}
