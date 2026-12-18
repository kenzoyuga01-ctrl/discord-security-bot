import discord
from discord.ext import commands
import config

async def is_protected(bot, guild: discord.Guild, user: discord.Member | discord.User) -> bool:
    """Check if a user is protected from anti-nuke actions"""
    if user.id == guild.owner_id:
        return True
    if str(user.id) == str(bot.owner_id):
        return True
    if await bot.db.is_whitelisted(guild.id, user.id):
        return True
    if await bot.db.is_extra_owner(guild.id, user.id):
        return True
    return False


async def apply_punishment(bot, guild: discord.Guild, member: discord.Member, reason: str):
    """Apply the configured punishment to a member"""
    settings = await bot.db.get_guild_settings(guild.id)
    punishment = settings.get("punishment", config.DEFAULT_PUNISHMENT)

    try:
        if punishment == "ban":
            await member.ban(reason=reason)
            return "banned"
        elif punishment == "kick":
            await member.kick(reason=reason)
            return "kicked"
        elif punishment == "strip":
            # Remove all roles except @everyone
            roles = [r for r in member.roles if r != guild.default_role and r < guild.me.top_role]
            if roles:
                await member.remove_roles(*roles, reason=reason)
            return "roles stripped"
        elif punishment == "quarantine":
            q_role_id = settings.get("quarantine_role")
            if q_role_id:
                role = guild.get_role(int(q_role_id))
                if role:
                    await member.edit(roles=[role], reason=reason)
                    return "quarantined"
            # fallback
            await member.kick(reason=reason)
            return "kicked (quarantine role missing)"
        else:
            await member.kick(reason=reason)
            return "kicked"
    except discord.Forbidden:
        return "failed (missing permissions)"
    except Exception as e:
        return f"failed ({str(e)[:50]})"


async def send_log(bot, guild: discord.Guild, embed: discord.Embed):
    """Send security log to the configured log channel"""
    settings = await bot.db.get_guild_settings(guild.id)
    log_channel_id = settings.get("log_channel")
    if not log_channel_id:
        return

    channel = guild.get_channel(int(log_channel_id))
    if channel:
        try:
            await channel.send(embed=embed)
        except Exception:
            pass


def security_embed(title: str, description: str, color=None) -> discord.Embed:
    embed = discord.Embed(
        title=title,
        description=description,
        color=color or config.COLORS["security"]
    )
    embed.set_footer(text="Security Bot • Protection System")
    return embed
