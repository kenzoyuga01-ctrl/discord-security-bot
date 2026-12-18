import discord
from discord.ext import commands, tasks
import os
import asyncio
from dotenv import load_dotenv
from utils.database import Database
import config

load_dotenv()

class SecurityBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        intents.guilds = True
        intents.moderation = True

        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None,
            case_insensitive=True
        )

        self.db = Database()
        self.owner_id = int(os.getenv("OWNER_ID", 0))
        self.join_tracker = {}  # guild_id: list of join timestamps

    async def setup_hook(self):
        await self.db.connect()

        # Load all cogs
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py") and not filename.startswith("_"):
                try:
                    await self.load_extension(f"cogs.{filename[:-3]}")
                    print(f"✅ Loaded cog: {filename}")
                except Exception as e:
                    print(f"❌ Failed to load {filename}: {e}")

        self.clear_old_logs.start()
        print("🛡️ Security Bot is ready to protect servers!")

    async def on_ready(self):
        print(f"Logged in as {self.user} (ID: {self.user.id})")
        print(f"Connected to {len(self.guilds)} guilds")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="for raids & nukes"
            )
        )

    @tasks.loop(hours=6)
    async def clear_old_logs(self):
        await self.db.clear_old_logs()

    async def close(self):
        await self.db.close()
        await super().close()


async def main():
    bot = SecurityBot()
    token = os.getenv("TOKEN")
    if not token:
        print("❌ TOKEN not found in .env file!")
        return
    async with bot:
        await bot.start(token)


if __name__ == "__main__":
    asyncio.run(main())
