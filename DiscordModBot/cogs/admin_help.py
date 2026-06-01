import discord
from discord import app_commands
from discord.ext import commands

class AdminHelp(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="sara-status", 
        description="Admin Only: Lists all active commands, services, and directives for S.A.R.A."
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def sara_status(self, interaction: discord.Interaction):
        # Build the S.A.R.A. embed
        embed = discord.Embed(
            title="⚙️ S.A.R.A. (Stream Administration & Regulation Assistant)",
            description="Here is everything I am currently programmed to do. Try not to forget it this time.",
            color=0xca9ee6 # Catppuccin Mocha Mauve
        )

        # 1. Fetch all Slash Commands dynamically
        slash_commands = self.bot.tree.get_commands()
        slash_text = ""
        for cmd in slash_commands:
            slash_text += f"**/{cmd.name}**\n* {cmd.description}\n\n"
            
        if not slash_text:
            slash_text = "No slash commands currently synced."
            
        embed.add_field(name="💻 Slash Commands", value=slash_text, inline=False)

        # 2. Fetch Traditional Prefix Commands (like !sync)
        prefix_text = ""
        for cmd in self.bot.commands:
            if not cmd.hidden: # Hides standard default help commands if any
                description = cmd.help or "Forces an instant command sync to the current server."
                prefix_text += f"**!{cmd.name}**\n* {description}\n\n"
                
        if prefix_text:
            embed.add_field(name="🛠️ Prefix Commands (Admin)", value=prefix_text, inline=False)

        # 3. Background Microservices
        services_text = (
            "**Twitch Promo Loop**: Roasts chat automatically every 30 minutes.\n"
            "**Jumpscare Listener**: Waiting for local LAN payload on NodePort 30080.\n"
            "**Event Broadcast**: Routes live alerts to all configured server databases."
        )
        embed.add_field(name="📡 Background Microservices", value=services_text, inline=False)

        # Send it as an ephemeral message so only you see it
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(AdminHelp(bot))
