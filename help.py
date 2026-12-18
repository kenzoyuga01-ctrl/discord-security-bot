import discord
from discord.ext import commands
from discord import app_commands
from utils.helpers import security_embed
import config


class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="Show all available commands")
    async def help(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="🛡️ Security Bot — Commands",
            description="Advanced Anti-Nuke & Anti-Raid protection bot",
            color=config.COLORS["info"]
        )

        embed.add_field(
            name="🔐 Security Commands",
            value=(
                "`/security` — View current protection status\n"
                "`/antinuke <on/off>` — Toggle Anti-Nuke\n"
                "`/antiraid <on/off>` — Toggle Anti-Raid\n"
                "`/setpunishment` — Set punishment type\n"
                "`/setlogs` — Set security log channel\n"
                "`/setquarantine` — Set quarantine role\n"
                "`/setlimit` — Change action limits\n"
                "`/whitelist` — Manage whitelist\n"
                "`/extraowner` — Manage extra owners\n"
                "`/lockdown` — Emergency lock all channels\n"
                "`/unlockdown` — Unlock all channels"
            ),
            inline=False
        )

        embed.add_field(
            name="🔨 Moderation Commands",
            value=(
                "`/ban` — Ban a member\n"
                "`/kick` — Kick a member\n"
                "`/timeout` — Timeout a member\n"
                "`/untimeout` — Remove timeout\n"
                "`/purge` — Delete messages\n"
                "`/lock` — Lock current channel\n"
                "`/unlock` — Unlock current channel"
            ),
            inline=False
        )

        embed.add_field(
            name="📌 How Protection Works",
            value=(
                "• Anti-Nuke watches channel/role create & delete, bans, kicks, webhooks & bot adds.\n"
                "• If someone exceeds the limit within 15 seconds → punishment is applied.\n"
                "• Whitelisted users & Extra Owners are immune.\n"
                "• Anti-Raid kicks/bans when too many people join too fast."
            ),
            inline=False
        )

        embed.set_footer(text="Made with ❤️ • Python + discord.py")
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Help(bot))
