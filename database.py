import aiosqlite
import os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "security.db"

class Database:
    def __init__(self):
        self.db = None

    async def connect(self):
        os.makedirs(DB_PATH.parent, exist_ok=True)
        self.db = await aiosqlite.connect(DB_PATH)
        self.db.row_factory = aiosqlite.Row
        await self._create_tables()

    async def close(self):
        if self.db:
            await self.db.close()

    async def _create_tables(self):
        await self.db.executescript("""
            CREATE TABLE IF NOT EXISTS guild_settings (
                guild_id TEXT PRIMARY KEY,
                antinuke_enabled INTEGER DEFAULT 1,
                antiraid_enabled INTEGER DEFAULT 1,
                punishment TEXT DEFAULT 'kick',
                log_channel TEXT,
                quarantine_role TEXT,
                channel_create_limit INTEGER DEFAULT 3,
                channel_delete_limit INTEGER DEFAULT 3,
                role_create_limit INTEGER DEFAULT 3,
                role_delete_limit INTEGER DEFAULT 3,
                ban_limit INTEGER DEFAULT 3,
                kick_limit INTEGER DEFAULT 3,
                webhook_limit INTEGER DEFAULT 3,
                bot_add_limit INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS whitelist (
                guild_id TEXT,
                user_id TEXT,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS extra_owners (
                guild_id TEXT,
                user_id TEXT,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS action_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id TEXT,
                user_id TEXT,
                action TEXT,
                target TEXT,
                timestamp INTEGER
            );
        """)
        await self.db.commit()

    # ── Guild Settings ──────────────────────────────────────────────
    async def get_guild_settings(self, guild_id: str):
        async with self.db.execute(
            "SELECT * FROM guild_settings WHERE guild_id = ?", (str(guild_id),)
        ) as cursor:
            row = await cursor.fetchone()

        if not row:
            await self.db.execute(
                "INSERT INTO guild_settings (guild_id) VALUES (?)", (str(guild_id),)
            )
            await self.db.commit()
            async with self.db.execute(
                "SELECT * FROM guild_settings WHERE guild_id = ?", (str(guild_id),)
            ) as cursor:
                row = await cursor.fetchone()

        return dict(row)

    async def update_guild_setting(self, guild_id: str, key: str, value):
        await self.get_guild_settings(guild_id)  # ensure exists
        await self.db.execute(
            f"UPDATE guild_settings SET {key} = ? WHERE guild_id = ?",
            (value, str(guild_id)),
        )
        await self.db.commit()

    # ── Whitelist ───────────────────────────────────────────────────
    async def is_whitelisted(self, guild_id: str, user_id: str) -> bool:
        async with self.db.execute(
            "SELECT 1 FROM whitelist WHERE guild_id = ? AND user_id = ?",
            (str(guild_id), str(user_id)),
        ) as cursor:
            return await cursor.fetchone() is not None

    async def add_whitelist(self, guild_id: str, user_id: str):
        await self.db.execute(
            "INSERT OR IGNORE INTO whitelist (guild_id, user_id) VALUES (?, ?)",
            (str(guild_id), str(user_id)),
        )
        await self.db.commit()

    async def remove_whitelist(self, guild_id: str, user_id: str):
        await self.db.execute(
            "DELETE FROM whitelist WHERE guild_id = ? AND user_id = ?",
            (str(guild_id), str(user_id)),
        )
        await self.db.commit()

    async def get_whitelist(self, guild_id: str) -> list:
        async with self.db.execute(
            "SELECT user_id FROM whitelist WHERE guild_id = ?", (str(guild_id),)
        ) as cursor:
            rows = await cursor.fetchall()
        return [r["user_id"] for r in rows]

    # ── Extra Owners ────────────────────────────────────────────────
    async def is_extra_owner(self, guild_id: str, user_id: str) -> bool:
        async with self.db.execute(
            "SELECT 1 FROM extra_owners WHERE guild_id = ? AND user_id = ?",
            (str(guild_id), str(user_id)),
        ) as cursor:
            return await cursor.fetchone() is not None

    async def add_extra_owner(self, guild_id: str, user_id: str):
        await self.db.execute(
            "INSERT OR IGNORE INTO extra_owners (guild_id, user_id) VALUES (?, ?)",
            (str(guild_id), str(user_id)),
        )
        await self.db.commit()

    async def remove_extra_owner(self, guild_id: str, user_id: str):
        await self.db.execute(
            "DELETE FROM extra_owners WHERE guild_id = ? AND user_id = ?",
            (str(guild_id), str(user_id)),
        )
        await self.db.commit()

    async def get_extra_owners(self, guild_id: str) -> list:
        async with self.db.execute(
            "SELECT user_id FROM extra_owners WHERE guild_id = ?", (str(guild_id),)
        ) as cursor:
            rows = await cursor.fetchall()
        return [r["user_id"] for r in rows]

    # ── Action Logs (rate limiting) ─────────────────────────────────
    async def log_action(self, guild_id: str, user_id: str, action: str, target: str = None):
        import time
        await self.db.execute(
            "INSERT INTO action_logs (guild_id, user_id, action, target, timestamp) VALUES (?, ?, ?, ?, ?)",
            (str(guild_id), str(user_id), action, target, int(time.time() * 1000)),
        )
        await self.db.commit()

    async def get_recent_actions(self, guild_id: str, user_id: str, action: str, time_ms: int = 15000):
        import time
        since = int(time.time() * 1000) - time_ms
        async with self.db.execute(
            """SELECT * FROM action_logs 
               WHERE guild_id = ? AND user_id = ? AND action = ? AND timestamp > ?""",
            (str(guild_id), str(user_id), action, since),
        ) as cursor:
            return await cursor.fetchall()

    async def clear_old_logs(self):
        import time
        cutoff = int(time.time() * 1000) - (24 * 60 * 60 * 1000)
        await self.db.execute("DELETE FROM action_logs WHERE timestamp < ?", (cutoff,))
        await self.db.commit()
