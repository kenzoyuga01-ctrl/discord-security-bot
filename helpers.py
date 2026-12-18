
import discord
import config


async def is_protected(bot, guild, user):
    if user.id == guild.owner_id:
        return True
    if str(user.id) == str(bot.owner_id):
        return True
    if await bot.db.is_whitelisted(guild.id, user.id):
        return True
    if await bot.db.is_extra_owner(guild.id, user.id):
        return True
    return False


async def apply_punishment(bot, guild, member, reason):
    return "Alert only - no punishment taken"


async def send_log(bot, guild, embed):
    settings = await bot.db.get_guild_settings(guild.id)
    log_channel_id = settings.get("log_channel")

    if not log_channel_id:
        return

    channel = guild.get_channel(int(log_channel_id))

    if channel:
        try:
            await channel.send(embed=embed)
        except discord.HTTPException:
            pass


def security_embed(title, description, color=None):
    embed = discord.Embed(
        title=title,
        description=description,
        color=color or config.COLORS["security"]
    )
    embed.set_footer(text="Security Bot - Alert Only")
    return embed
