# 🛡️ Discord Security Bot

Advanced **Anti-Nuke + Anti-Raid** Discord bot written in **Python** (discord.py).

## Features

### Anti-Nuke Protection
- Channel Create / Delete limits
- Role Create / Delete limits
- Mass Ban / Kick detection
- Webhook Create protection
- Unauthorized Bot Add protection
- Configurable punishment (Kick / Ban / Strip Roles / Quarantine)

### Anti-Raid
- Detects sudden join spikes
- Automatically kicks or bans raid accounts

### Other
- Whitelist system (immune users)
- Extra Owners system
- Server Lockdown / Unlockdown
- Security logging
- Basic moderation commands (ban, kick, timeout, purge, lock/unlock)
- Fully slash-command based

---

## Setup Instructions

### 1. Requirements
- Python 3.10 or higher
- A Discord Bot Token

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure
```bash
cp .env.example .env
```

Edit `.env` file:
```
TOKEN=your_bot_token_here
OWNER_ID=your_discord_user_id_here
```

### 4. Enable Intents (Important!)
Go to [Discord Developer Portal](https://discord.com/developers/applications) → Your Bot → Privileged Gateway Intents:

- ✅ **SERVER MEMBERS INTENT**
- ✅ **MESSAGE CONTENT INTENT**

### 5. Invite the Bot
Generate invite link with these permissions:
- Administrator (recommended for full protection)
or at minimum:
- Ban Members, Kick Members, Manage Roles, Manage Channels, Moderate Members, View Audit Log, Manage Webhooks

### 6. Run the bot
```bash
python bot.py
```

---

## Commands

| Command | Description |
|---------|-------------|
| `/security` | View protection status |
| `/antinuke on/off` | Toggle Anti-Nuke |
| `/antiraid on/off` | Toggle Anti-Raid |
| `/setpunishment` | Set punishment type |
| `/setlogs #channel` | Set log channel |
| `/setquarantine @role` | Set quarantine role |
| `/setlimit` | Change action limits |
| `/whitelist add/remove/list` | Manage whitelist |
| `/extraowner add/remove/list` | Manage extra owners |
| `/lockdown` | Lock all channels |
| `/unlockdown` | Unlock all channels |
| `/ban` `/kick` `/timeout` `/purge` `/lock` `/unlock` | Moderation |

---

## Folder Structure
```
discord-security-bot/
├── bot.py              # Main entry point
├── config.py           # Default settings
├── requirements.txt
├── .env.example
├── cogs/
│   ├── antinuke.py     # Anti-Nuke system
│   ├── antiraid.py     # Anti-Raid system
│   ├── security.py     # Config commands
│   ├── moderation.py   # Mod commands
│   └── help.py
├── utils/
│   ├── database.py     # SQLite database
│   └── helpers.py      # Helper functions
└── data/               # Database files (auto created)
```

---

## Notes
- The bot uses **local SQLite** database (no external DB needed).
- Make sure the bot role is **higher** than the roles it needs to manage.
- View Audit Log permission is required for accurate detection.
