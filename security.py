import discord
from discord.ext import commands
from discord import app_commands
from utils.helpers import security_embed, is_protected
import config


class Security(commands.Cog):
    """Security configuration commands"""

    def __init__(self, bot):
        self.bot = bot

    async def is_admin_or_owner(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == interaction.guild.owner_id:
            return True
        if interaction.user.guild_permissions.administrator:
            return True
        if await self.bot.db.is_extra_owner(interaction.guild.id, interaction.user.id):
            return True
        if str(interaction.user.id) == str(self.bot.owner_id):
            return True
        return False

    # ── Main Security Panel ─────────────────────────────────────────
    @app_commands.command(name="security", description="View current security settings")
    async def security(self, interaction: discord.Interaction):
        settings = await self.bot.db.get_guild_settings(interaction.guild.id)

        antinuke = "🟢 Enabled" if settings.get("antinuke_enabled") else "🔴 Disabled"
        antiraid = "🟢 Enabled" if settings.get("antiraid_enabled") else "🔴 Disabled"
        log_ch = f"<#{settings['log_channel']}>" if settings.get("log_channel") else "Not set"
        q_role = f"<@&{settings['quarantine_role']}>" if settings.get("quarantine_role") else "Not set"

        embed = security_embed(
            "🛡️ Security Status",
            f"**Anti-Nuke:** {antinuke}\n"
            f"**Anti-Raid:** {antiraid}\n"
            f"**Punishment:** `{settings.get('punishment', 'kick')}`\n"
            f"**Log Channel:** {log_ch}\n"
            f"**Quarantine Role:** {q_role}\n\n"
            f"**Limits (15s window):**\n"
            f"• Channel Create/Delete: `{settings.get('channel_create_limit')}` / `{settings.get('channel_delete_limit')}`\n"
            f"• Role Create/Delete: `{settings.get('role_create_limit')}` / `{settings.get('role_delete_limit')}`\n"
            f"• Ban / Kick: `{settings.get('ban_limit')}` / `{settings.get('kick_limit')}`\n"
            f"• Webhook / Bot Add: `{settings.get('webhook_limit')}` / `{settings.get('bot_add_limit')}`"
        )
        await interaction.response.send_message(embed=embed)

    # ── Toggle Anti-Nuke ────────────────────────────────────────────
    @app_commands.command(name="antinuke", description="Enable or disable Anti-Nuke protection")
    @app_commands.describe(state="on or off")
    async def antinuke(self, interaction: discord.Interaction, state: str):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        value = 1 if state.lower() in ("on", "enable", "true", "1") else 0
        await self.bot.db.update_guild_setting(interaction.guild.id, "antinuke_enabled", value)
        status = "enabled" if value else "disabled"
        embed = security_embed("✅ Anti-Nuke Updated", f"Anti-Nuke has been **{status}**.", config.COLORS["success"])
        await interaction.response.send_message(embed=embed)

    # ── Toggle Anti-Raid ────────────────────────────────────────────
    @app_commands.command(name="antiraid", description="Enable or disable Anti-Raid protection")
    @app_commands.describe(state="on or off")
    async def antiraid(self, interaction: discord.Interaction, state: str):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        value = 1 if state.lower() in ("on", "enable", "true", "1") else 0
        await self.bot.db.update_guild_setting(interaction.guild.id, "antiraid_enabled", value)
        status = "enabled" if value else "disabled"
        embed = security_embed("✅ Anti-Raid Updated", f"Anti-Raid has been **{status}**.", config.COLORS["success"])
        await interaction.response.send_message(embed=embed)

    # ── Set Punishment ──────────────────────────────────────────────
    @app_commands.command(name="setpunishment", description="Set punishment type for anti-nuke")
    @app_commands.describe(punishment="kick / ban / strip / quarantine")
    @app_commands.choices(punishment=[
        app_commands.Choice(name="Kick", value="kick"),
        app_commands.Choice(name="Ban", value="ban"),
        app_commands.Choice(name="Strip Roles", value="strip"),
        app_commands.Choice(name="Quarantine", value="quarantine"),
    ])
    async def setpunishment(self, interaction: discord.Interaction, punishment: app_commands.Choice[str]):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        await self.bot.db.update_guild_setting(interaction.guild.id, "punishment", punishment.value)
        embed = security_embed("✅ Punishment Updated", f"Punishment set to **{punishment.name}**.", config.COLORS["success"])
        await interaction.response.send_message(embed=embed)

    # ── Set Log Channel ─────────────────────────────────────────────
    @app_commands.command(name="setlogs", description="Set the security log channel")
    async def setlogs(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        await self.bot.db.update_guild_setting(interaction.guild.id, "log_channel", str(channel.id))
        embed = security_embed("✅ Log Channel Set", f"Security logs will be sent to {channel.mention}", config.COLORS["success"])
        await interaction.response.send_message(embed=embed)

    # ── Set Quarantine Role ─────────────────────────────────────────
    @app_commands.command(name="setquarantine", description="Set the quarantine role")
    async def setquarantine(self, interaction: discord.Interaction, role: discord.Role):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        await self.bot.db.update_guild_setting(interaction.guild.id, "quarantine_role", str(role.id))
        embed = security_embed("✅ Quarantine Role Set", f"Quarantine role set to {role.mention}", config.COLORS["success"])
        await interaction.response.send_message(embed=embed)

    # ── Whitelist Management ────────────────────────────────────────
    @app_commands.command(name="whitelist", description="Manage whitelist (users immune to anti-nuke)")
    @app_commands.describe(action="add / remove / list", member="Member to add or remove")
    @app_commands.choices(action=[
        app_commands.Choice(name="Add", value="add"),
        app_commands.Choice(name="Remove", value="remove"),
        app_commands.Choice(name="List", value="list"),
    ])
    async def whitelist(self, interaction: discord.Interaction, action: app_commands.Choice[str], member: discord.Member = None):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        if action.value == "list":
            users = await self.bot.db.get_whitelist(interaction.guild.id)
            if not users:
                return await interaction.response.send_message("Whitelist is empty.", ephemeral=True)
            text = "\n".join([f"<@{uid}> (`{uid}`)" for uid in users])
            embed = security_embed("📋 Whitelist", text)
            return await interaction.response.send_message(embed=embed)

        if not member:
            return await interaction.response.send_message("❌ Please provide a member.", ephemeral=True)

        if action.value == "add":
            await self.bot.db.add_whitelist(interaction.guild.id, member.id)
            embed = security_embed("✅ Whitelisted", f"{member.mention} has been added to the whitelist.", config.COLORS["success"])
        else:
            await self.bot.db.remove_whitelist(interaction.guild.id, member.id)
            embed = security_embed("✅ Removed", f"{member.mention} has been removed from the whitelist.", config.COLORS["success"])

        await interaction.response.send_message(embed=embed)

    # ── Extra Owners ────────────────────────────────────────────────
    @app_commands.command(name="extraowner", description="Manage extra owners (full access)")
    @app_commands.describe(action="add / remove / list", member="Member to add or remove")
    @app_commands.choices(action=[
        app_commands.Choice(name="Add", value="add"),
        app_commands.Choice(name="Remove", value="remove"),
        app_commands.Choice(name="List", value="list"),
    ])
    async def extraowner(self, interaction: discord.Interaction, action: app_commands.Choice[str], member: discord.Member = None):
        # Only real owner or bot owner can manage extra owners
        if interaction.user.id != interaction.guild.owner_id and str(interaction.user.id) != str(self.bot.owner_id):
            return await interaction.response.send_message("❌ Only the server owner can manage extra owners.", ephemeral=True)

        if action.value == "list":
            users = await self.bot.db.get_extra_owners(interaction.guild.id)
            if not users:
                return await interaction.response.send_message("No extra owners set.", ephemeral=True)
            text = "\n".join([f"<@{uid}> (`{uid}`)" for uid in users])
            embed = security_embed("👑 Extra Owners", text)
            return await interaction.response.send_message(embed=embed)

        if not member:
            return await interaction.response.send_message("❌ Please provide a member.", ephemeral=True)

        if action.value == "add":
            await self.bot.db.add_extra_owner(interaction.guild.id, member.id)
            embed = security_embed("✅ Extra Owner Added", f"{member.mention} is now an extra owner.", config.COLORS["success"])
        else:
            await self.bot.db.remove_extra_owner(interaction.guild.id, member.id)
            embed = security_embed("✅ Removed", f"{member.mention} is no longer an extra owner.", config.COLORS["success"])

        await interaction.response.send_message(embed=embed)

    # ── Lockdown ────────────────────────────────────────────────────
    @app_commands.command(name="lockdown", description="Lock all text channels (emergency)")
    async def lockdown(self, interaction: discord.Interaction):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        await interaction.response.defer()
        count = 0
        for channel in interaction.guild.text_channels:
            try:
                overwrite = channel.overwrites_for(interaction.guild.default_role)
                overwrite.send_messages = False
                await channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
                count += 1
            except Exception:
                pass

        embed = security_embed("🔒 Server Lockdown", f"Locked **{count}** text channels.", config.COLORS["error"])
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="unlockdown", description="Unlock all text channels")
    async def unlockdown(self, interaction: discord.Interaction):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        await interaction.response.defer()
        count = 0
        for channel in interaction.guild.text_channels:
            try:
                overwrite = channel.overwrites_for(interaction.guild.default_role)
                overwrite.send_messages = None
                await channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
                count += 1
            except Exception:
                pass

        embed = security_embed("🔓 Lockdown Lifted", f"Unlocked **{count}** text channels.", config.COLORS["success"])
        await interaction.followup.send(embed=embed)

    # ── Set Limits ──────────────────────────────────────────────────
    @app_commands.command(name="setlimit", description="Set action limit for anti-nuke")
    @app_commands.describe(action="Which action limit to change", limit="New limit (1-10)")
    @app_commands.choices(action=[
        app_commands.Choice(name="Channel Create", value="channel_create_limit"),
        app_commands.Choice(name="Channel Delete", value="channel_delete_limit"),
        app_commands.Choice(name="Role Create", value="role_create_limit"),
        app_commands.Choice(name="Role Delete", value="role_delete_limit"),
        app_commands.Choice(name="Ban", value="ban_limit"),
        app_commands.Choice(name="Kick", value="kick_limit"),
        app_commands.Choice(name="Webhook", value="webhook_limit"),
        app_commands.Choice(name="Bot Add", value="bot_add_limit"),
    ])
    async def setlimit(self, interaction: discord.Interaction, action: app_commands.Choice[str], limit: app_commands.Range[int, 1, 10]):
        if not await self.is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Only admins / extra owners can use this.", ephemeral=True)

        await self.bot.db.update_guild_setting(interaction.guild.id, action.value, limit)
        embed = security_embed("✅ Limit Updated", f"**{action.name}** limit set to `{limit}`", config.COLORS["success"])
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Security(bot))
