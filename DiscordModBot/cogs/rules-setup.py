import discord
from discord import app_commands
from discord.ext import commands

class VerifyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) 

    @discord.ui.button(label="I accept the rules", style=discord.ButtonStyle.green, custom_id="verify_button_accept")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        # S.A.R.A. dynamically looks for this exact role name when the button is clicked.
        # CHANGE "Member" TO THE EXACT NAME OF YOUR LOWEST LEVEL ROLE.
        role_name = "Verified" 
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        
        if role:
            if role in interaction.user.roles:
                await interaction.response.send_message("You are already verified, get back in the grid.", ephemeral=True)
            else:
                await interaction.user.add_roles(role)
                await interaction.response.send_message("Welcome to the server. Try not to break anything.", ephemeral=True)
        else:
            await interaction.response.send_message(f"Error: Could not find a role named '{role_name}'. Please tell an admin.", ephemeral=True)

class RulesSetup(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Notice we removed the "role" parameter here. It will no longer prompt you!
    @app_commands.command(name="setup-rules", description="Admin: Posts the official rules embed with a verification button.")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_rules(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📜 Official Server Rules",
            description=(
                "Welcome to the grid. To keep things running smoothly and keep **S.A.R.A.** from roasting you into oblivion, read the rules below and click the verify button.\n\n"
                "**1. Don't Be a Jerk**\n"
                "No hate speech, racism, sexism, or discrimination of any kind. Banter about missed open nets in Rocket League is highly encouraged; actual targeted harassment is an instant ban.\n\n"
                "**2. Spam & Self-Promotion**\n"
                "Keep your Twitch links, server invites, and mixtape drops out of `#general`. Put them in the dedicated promo channels where they belong. Unsolicited DMs to other members will get you kicked.\n\n"
                "**3. Voice Chat Etiquette**\n"
                "Use Push-to-Talk if your mechanical keyboard sounds like a machine gun, your dog is barking, or you have a fan blowing directly into your mic. Screaming is strictly reserved for Phasmophobia jumpscares.\n\n"
                "**4. Keep it SFW & Legal**\n"
                "We strictly abide by Discord's Terms of Service. Absolutely no NSFW text, images, or links. If it wouldn't fly on a standard Twitch stream, it doesn't fly here.\n\n"
                "**5. Mod Discretion & The Appeals Process**\n"
                "If a human mod (or S.A.R.A.) tells you to drop a topic, drop it. We reserve the right to mute, kick, or ban anyone actively trying to ruin the vibe. **However, if you feel you were unjustly kicked or banned, you have the right to DM Skrody directly to plead your case.** He will review the evidence and make the final call. Bring receipts."
            ),
            color=0xca9ee6 # Catppuccin Mocha Mauve
        )

        view = VerifyButton()
        await interaction.channel.send(embed=embed, view=view)
        await interaction.response.send_message("Rules posted successfully!", ephemeral=True)

async def setup(bot):
    await bot.add_cog(RulesSetup(bot))
