
import discord
from discord.ext import commands
import time
from utils.helpers import send_log, security_embed
import config


class AntiRaid(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member):
        if member.bot:
            return

        guild = member.guild
        settings = await self.bot.db.get_guild_settings(guild.id)

        if not settings.get("antiraid_enabled", 1):
            return

        now = time.time()
        guild_id = guild.id

        if guild_id not in self.bot.join_tracker:
            self.bot.join_tracker[guild_id] = []

        window = config.ANTI_RAID["time_window"]

        self.bot.join_tracker[guild_id] = [
            t for t in self.bot.join_tracker[guild_id]
            if now - t < window
        ]

        self.bot.join_tracker[guild_id].append(now)

        count = len(self.bot.join_tracker[guild_id])
        limit = config.ANTI_RAID["join_limit"]

        if count >= limit:
            embed = security_embed(
                "⚠️ Raid Activity Detected",
                f"Join count: {count}\n"
                f"Time window: {window} seconds\n"
                f"New member: {member.mention}\n"
                "**Action:** Alert only. No members removed."
            )

            await send_log(self.bot, guild, embed)

            self.bot.join_tracker[guild_id] = []


async def setup(bot):
    await bot.add_cog(AntiRaid(bot))
