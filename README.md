# Ops Board

A lightweight kanban board for managing AI agent tasks. Click any card to chat with the assigned agent. Reassign cards between agents on the fly.

Zero dependencies. Just Python 3.

## Quick Start

```bash
git clone https://github.com/foose212/ops-board.git
cd ops-board
python3 server.py
```

Open **http://localhost:8420** in your browser.

## Setup

1. Edit `board-data.json` to define your agents and cards
2. Run `python3 server.py` (default port 8420, or pass a port: `python3 server.py 9000`)
3. That's it

## Features

- **Agent filtering** — click agent names in the legend to filter the board
- **Tag filtering** — filter cards by tag (govcon, ops, etc.)
- **Card chat** — click any card to open a conversation thread with the assigned agent
- **Reassign cards** — dropdown in the card modal to move work between agents
- **Priority levels** — high / medium / low with color coding
- **Due dates** — tracks deadlines with overdue warnings
- **Auto-refresh** — board polls `board-data.json` every 60 seconds

## How It Works

Everything lives in `board-data.json`. The Python server serves the static HTML and handles two POST endpoints:

- `POST /api/note` — add a chat message to a card
- `POST /api/reassign` — move a card to a different agent

Your AI agents read/write `board-data.json` directly to update cards, respond to chat messages, and sync status.

## Auto-Start (macOS)

To run on boot, create a LaunchAgent:

```bash
cat > ~/Library/LaunchAgents/com.opsboard.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.opsboard</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>server.py</string>
        <string>8420</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/path/to/ops-board</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
EOF
launchctl load ~/Library/LaunchAgents/com.opsboard.plist
```

## File Structure

```
ops-board/
├── index.html        # The board UI (single file, no build step)
├── server.py         # Python server (static files + API)
├── board-data.json   # Your agents, cards, and chat threads
└── README.md
```

## License

MIT
