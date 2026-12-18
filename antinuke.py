import discord
from discord.ext import commands
from discord import app_commands
import time
from utils.helpers import is_protected, apply_punishment, send_log, security_embed
import config


class AntiNuke(commands.Cog):
    """Core Anti-Nuke protection system"""

    def __init__(self, bot):
        self.bot = bot

    async def check_and_punish(self, guild: discord.Guild, user: discord.Member, action: str, limit_key: str):
        """Check rate limit and punish if exceeded"""
        if await is_protected(self.bot, guild, user):
            return False

        settings = await self.bot.db.get_guild_settings(guild.id)
        if not settings.get("antinuke_enabled", 1):
            return False

        limit = settings.get(limit_key, 3)

        # Log this action
        await self.bot.db.log_action(guild.id, user.id, action)

        # Count recent actions
        recent = await self.bot.db.get_recent_actions(guild.id, user.id, action, time_ms=15000)
        count = len(recent)

        if count >= limit:
            result = await apply_punishment(
                self.bot, guild, user,
                reason=f"Anti-Nuke: Too many {action.replace('_', ' ')} actions ({count}/{limit})"
            )

            embed = security_embed(
                title="🚨 Anti-Nuke Triggered",
                description=(
                    f"**User:** {user.mention} (`{user.id}`)\n"
                    f"**Action:** `{action}`\n"
                    f"**Count:** `{count}/{limit}` in 15s\n"
                    f"**Punishment:** {result}"
                ),
                color=config.COLORS["error"]
            )
            await send_log(self.bot, guild, embed)
            return True
        return False

    # ── Channel Events ──────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel: discord.abc.GuildChannel):
        if not channel.guild:
            return
        # Try to find who created it via audit log
        async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_create):
            if entry.user and isinstance(entry.user, discord.Member):
                await self.check_and_punish(channel.guild, entry.user, "channel_create", "channel_create_limit")
            break

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
        if not channel.guild:
            return
        async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete):
            if entry.user and isinstance(entry.user, discord.Member):
                await self.check_and_punish(channel.guild, entry.user, "channel_delete", "channel_delete_limit")
            break

    # ── Role Events ─────────────────────────────────────────────────
    @commands.Cog.listener()
    async def on_guild_role_create(self, role: discord.Role):
        async for entry in role.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_create):
            if entry.user and isinstance(entry.user, discord.Member):
                await self.check_and_punish(role.guild, entry.user, "role_create", "role_create_limit")
            break

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role: discord.Role):
        async for entry in role.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_delete):
            if entry.user and isinstance(entry.user, discord.Member):
                await self.check_and_punish(role.guild, entry.user, "role_delete", "role_delete_limit")
            break

    # ── Member Ban / Kick ───────────────────────────────────────────
    @commands.Cog.listener()
    async def on_member_ban(self, guild: discord.Guild, user: discord.User):
        async for entry in guild.audit_logs(limit=1, action=discord.AuditLogAction.ban):
            if entry.user and isinstance(entry.user, discord.Member) and entry.target.id == user.id:
                await self.check_and_punish(guild, entry.user, "ban", "ban_limit")
            break

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        # Check if it was a kick
        async for entry in member.guild.audit_logs(limit=1, action=discord.AuditLogAction.kick):
            if entry.user and isinstance(entry.user, discord.Member) and entry.target.id == member.id:
                # Only count if recent (within 5 seconds)
                if (discord.utils.utcnow() - entry.created_at).total_seconds() < 5:
                    await self.check_and_punish(member.guild, entry.user, "kick", "kick_limit")
            break

    # ── Webhook & Bot Add ───────────────────────────────────────────
    @commands.Cog.listener()
    async def on_webhooks_update(self, channel: discord.abc.GuildChannel):
        async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.webhook_create):
            if entry.user and isinstance(entry.user, discord.Member):
                await self.check_and_punish(channel.guild, entry.user, "webhook_create", "webhook_limit")
            break

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if member.bot:
            async for entry in member.guild.audit_logs(limit=1, action=discord.AuditLogAction.bot_add):
                if entry.user and isinstance(entry.user, discord.Member) and entry.target.id == member.id:
                    await self.check_and_punish(member.guild, entry.user, "bot_add", "bot_add_limit")
                break


async def setup(bot):
    await bot.add_cog(AntiNuke(bot))
