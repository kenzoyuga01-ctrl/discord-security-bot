import discord
from discord.ext import commands
import time
from utils.helpers import is_protected, apply_punishment, send_log, security_embed
import config


class AntiRaid(commands.Cog):
    """Anti-Raid join protection"""

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if member.bot:
            return

        guild = member.guild
        settings = await self.bot.db.get_guild_settings(guild.id)

        if not settings.get("antiraid_enabled", 1):
            return

        guild_id = guild.id
        now = time.time()

        # Initialize tracker
        if guild_id not in self.bot.join_tracker:
            self.bot.join_tracker[guild_id] = []

        # Clean old joins
        window = config.ANTI_RAID["time_window"]
        self.bot.join_tracker[guild_id] = [
            t for t in self.bot.join_tracker[guild_id] if now - t < window
        ]

        # Add current join
        self.bot.join_tracker[guild_id].append(now)

        join_count = len(self.bot.join_tracker[guild_id])
        limit = config.ANTI_RAID["join_limit"]

        if join_count >= limit:
            # Raid detected
            action = config.ANTI_RAID["action"]

            try:
                if action == "ban":
                    await member.ban(reason=f"Anti-Raid: Join surge detected ({join_count} joins in {window}s)")
                    result = "banned"
                else:
                    await member.kick(reason=f"Anti-Raid: Join surge detected ({join_count} joins in {window}s)")
                    result = "kicked"
            except discord.Forbidden:
                result = "failed (missing permissions)"

            embed = security_embed(
                title="⚠️ Anti-Raid Triggered",
                description=(
                    f"**User:** {member.mention} (`{member.id}`)\n"
                    f"**Joins detected:** `{join_count}` in `{window}` seconds\n"
                    f"**Action taken:** {result}\n"
                    f"**Account age:** <t:{int(member.created_at.timestamp())}:R>"
                ),
                color=config.COLORS["warn"]
            )
            await send_log(self.bot, guild, embed)


async def setup(bot):
    await bot.add_cog(AntiRaid(bot))
