# Default configuration for the Security Bot

DEFAULT_PUNISHMENT = "kick"  # options: kick, ban, strip, quarantine

# Default action limits (within 15 seconds)
LIMITS = {
    "channel_create": 3,
    "channel_delete": 3,
    "role_create": 3,
    "role_delete": 3,
    "ban": 3,
    "kick": 3,
    "webhook_create": 3,
    "bot_add": 1,
    "mention_everyone": 2,
}

# Anti-Raid settings
ANTI_RAID = {
    "enabled": True,
    "join_limit": 8,       # max joins
    "time_window": 10,     # seconds
    "action": "kick",      # kick or ban
}

# Embed colors
COLORS = {
    "success": 0x57F287,
    "error": 0xED4245,
    "warn": 0xFEE75C,
    "info": 0x5865F2,
    "security": 0xEB459E,
}
