# daily-summarizer-mcp

An [MCP](https://modelcontextprotocol.io/) server that gives Claude read-only access to your local activity logs so it can summarize your day in plain English.

It doesn't track anything itself — it just reads what Windows, Chrome, and Claude Code already store. No background process, no extra apps to install.

![demo](docs/demo.png)

## What it does

Ask Claude:

> Summarize what I did today.

And it'll write something like:

> Today you spent most of your time setting up an MCP server in Python. You ran ~40 PowerShell commands (mostly `pip install`, `git`, and `python -c` one-liners), opened 12 pages in Chrome (MCP docs, Atlassian Forge docs, and the Anthropic status page), had 4 Claude Code sessions across `C:\inetpub\Git\bin` and `Desktop\Work`, and modified 7 files in `daily-summarizer-mcp/`.

## How it works

Five MCP tools, each reading one source on demand:

| Tool | Reads |
|---|---|
| `get_terminal_commands` | `…\PSReadLine\ConsoleHost_history.txt` |
| `get_browser_activity` | Chrome's `History` SQLite DB (today only) |
| `get_claude_code_sessions` | `~/.claude/projects/**/*.jsonl` (today only) |
| `get_recent_files` | `…\Windows\Recent\` (.lnk shortcuts modified today) |
| `get_everything_today` | All four bundled |

Each source is one small module under `src/summarizer/sources/`. `server.py` registers them as MCP tools with `FastMCP`.

## Requirements

- Windows 10/11
- Python 3.10+
- An MCP-compatible client (built for Claude Desktop)

## Install

```powershell
git clone https://github.com/owencline1/daily-summarizer-mcp.git
cd daily-summarizer-mcp
pip install -e .
```

Find where pip put the launcher:

```powershell
(Get-Command daily-summarizer-mcp).Source
```

## Register with Claude Desktop

Open `%APPDATA%\Claude\claude_desktop_config.json` and add an `mcpServers` block (merge with any existing config):

```json
{
  "mcpServers": {
    "daily-summarizer": {
      "command": "C:\\Users\\YOUR_NAME\\AppData\\Local\\Python\\pythoncore-3.14-64\\Scripts\\daily-summarizer-mcp.exe"
    }
  }
}
```

Quit Claude Desktop from the system tray (not just close the window) and reopen. The tools `mcp__daily-summarizer__*` will be available in a new chat.

## Privacy

- 100% local. Nothing leaves your machine except over the MCP stdio channel to Claude Desktop when you explicitly call a tool.
- `.gitignore` excludes `.db`, `.sqlite`, and `.jsonl` files so you can't accidentally commit personal logs.
- Browser history is the most sensitive source. Remove `get_browser_activity` from `server.py` if you don't want it included.

## Known limits

- **PowerShell history has no per-line timestamps.** `get_terminal_commands` returns the last N commands rather than strictly "today's." Fine for daily summaries; not suitable for forensic timelines.
- **Chrome locks its History DB** while running. The tool copies it to a temp file first; if that fails it returns `available: false` rather than crashing.
- **Recent Items only captures Explorer-aware file accesses.** Files you open directly inside an IDE don't always register.

## Project layout

```
daily-summarizer-mcp/
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── docs/
│   └── demo.png              ← README screenshot
├── tests/
│   └── test_filters.py       ← 19 tests pinning the filter contract
└── src/summarizer/
    ├── server.py             ← FastMCP entry point, 5 tools
    ├── util.py               ← today() window helper
    ├── filters.py            ← work / leisure / poker-bot classifier
    └── sources/
        ├── powershell.py
        ├── browser.py
        ├── claude_code.py
        └── recent_files.py
```

## Development

```powershell
pip install -e .
pip install pytest
python -m pytest tests/ -v
```

The filter classification rules are pinned by `tests/test_filters.py` — if
you tune the keyword lists in `summarizer/filters.py`, run the tests and
update any assertions that intentionally flip.

## License

MIT — see [LICENSE](LICENSE).
