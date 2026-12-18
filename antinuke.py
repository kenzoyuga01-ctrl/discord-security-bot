
import discord
from discord.ext import commands
import time
from utils.helpers import is_protected, send_log, security_embed
import config


class AntiNuke(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    async def check_and_alert(self, guild, user, action, limit_key):
        if await is_protected(self.bot, guild, user):
            return

        settings = await self.bot.db.get_guild_settings(guild.id)

        if not settings.get("antinuke_enabled", 1):
            return

        limit = settings.get(limit_key, 3)

        await self.bot.db.log_action(guild.id, user.id, action)

        recent = await self.bot.db.get_recent_actions(
            guild.id, user.id, action, time_ms=15000
        )

        count = len(recent)

        if count >= limit:
            embed = security_embed(
                "🚨 Suspicious Activity Detected",
                f"User: {user.mention}\n"
                f"Action: {action}\n"
                f"Count: {count}/{limit} in 15 seconds\n"
                "**Action:** Alert only. No punishment."
            )

            await send_log(self.bot, guild, embed)

    async def check_audit(self, guild, action_type, action, limit_key, target_id=None):
        async for entry in guild.audit_logs(limit=1, action=action_type):
            if not entry.user or not isinstance(entry.user, discord.Member):
                return

            if target_id is not None and entry.target.id != target_id:
                return

            if (discord.utils.utcnow() - entry.created_at).total_seconds() > 5:
                return

            await self.check_and_alert(guild, entry.user, action, limit_key)
            break

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        await self.check_audit(
            channel.guild, discord.AuditLogAction.channel_create,
            "channel_create", "channel_create_limit"
        )

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        await self.check_audit(
            channel.guild, discord.AuditLogAction.channel_delete,
            "channel_delete", "channel_delete_limit"
        )

    @commands.Cog.listener()
    async def on_guild_role_create(self, role):
        await self.check_audit(
            role.guild, discord.AuditLogAction.role_create,
            "role_create", "role_create_limit"
        )

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):
        await self.check_audit(
            role.guild, discord.AuditLogAction.role_delete,
            "role_delete", "role_delete_limit"
        )

    @commands.Cog.listener()
    async def on_member_ban(self, guild, user):
        await self.check_audit(
            guild, discord.AuditLogAction.ban,
            "ban", "ban_limit", user.id
        )

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        await self.check_audit(
            member.guild, discord.AuditLogAction.kick,
            "kick", "kick_limit", member.id
        )

    @commands.Cog.listener()
    async def on_webhooks_update(self, channel):
        await self.check_audit(
            channel.guild, discord.AuditLogAction.webhook_create,
            "webhook_create", "webhook_limit"
        )

    @commands.Cog.listener()
    async def on_member_join(self, member):
        if member.bot:
            await self.check_audit(
                member.guild, discord.AuditLogAction.bot_add,
                "bot_add", "bot_add_limit", member.id
            )


async def setup(bot):
    await bot.add_cog(AntiNuke(bot))
