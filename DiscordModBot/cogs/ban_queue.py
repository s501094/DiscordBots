import discord
from discord import app_commands
from discord.ext import commands

# ---------------------------------------------------------
# STEP 2: The Approval Buttons (Sent to Ty)
# ---------------------------------------------------------
class BanApprovalView(discord.ui.View):
    def __init__(self, target_member: discord.Member, mod_member: discord.Member, reason: str, duration: str):
        super().__init__(timeout=None) # No timeout, so you can review it hours later
        self.target_member = target_member
        self.mod_member = mod_member
        self.reason = reason
        self.duration = duration

    @discord.ui.button(label="Approve Ban", style=discord.ButtonStyle.danger, custom_id="approve_ban")
    async def approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            # 1. Execute the ban
            await self.target_member.ban(reason=f"Approved by {interaction.user.name} | Mod: {self.mod_member.name} | Reason: {self.reason}")
            
            # 2. Update the message you are looking at
            embed = interaction.message.embeds[0]
            embed.color = 0xa6e3a1 # Green
            embed.title = "✅ Ban Approved & Executed"
            await interaction.response.edit_message(embed=embed, view=None)

            # 3. Notify the Mod who requested it
            try:
                await self.mod_member.send(f"✅ **Update:** Skrody approved your ban request for `{self.target_member.name}`. They have been removed from the server.")
            except discord.Forbidden:
                pass # Mod has DMs off

        except discord.Forbidden:
            await interaction.response.send_message("❌ I lack permissions to ban this user. Is their role higher than mine?", ephemeral=True)

    @discord.ui.button(label="Deny & Suggest Timeout", style=discord.ButtonStyle.secondary, custom_id="deny_ban")
    async def deny(self, interaction: discord.Interaction, button: discord.ui.Button):
        # 1. Update the message you are looking at
        embed = interaction.message.embeds[0]
        embed.color = 0x6c7086 # Grey
        embed.title = "🛑 Ban Request Denied"
        await interaction.response.edit_message(embed=embed, view=None)

        # 2. Notify the Mod with the timeout suggestion
        try:
            await self.mod_member.send(
                f"🛑 **Update:** Skrody denied your ban request for `{self.target_member.name}`.\n"
                f"**Resolution:** Please right-click the user and apply a **Timeout** instead (e.g., 24 hours or 1 week) to let them cool off."
            )
        except discord.Forbidden:
            pass # Mod has DMs off


# ---------------------------------------------------------
# STEP 1: The Pop-Up Form (Seen by the Mod)
# ---------------------------------------------------------
class BanRequestModal(discord.ui.Modal, title='Official Ban Request Form'):
    reason = discord.ui.TextInput(
        label='Reason for Ban',
        style=discord.TextStyle.paragraph,
        placeholder='What rule did they break? Provide context.',
        required=True
    )

    duration = discord.ui.TextInput(
        label='Duration & Evidence',
        style=discord.TextStyle.short,
        placeholder='e.g. Permanent, or "Link to screenshot"',
        required=True
    )

    def __init__(self, target_member: discord.Member):
        super().__init__()
        self.target_member = target_member

    async def on_submit(self, interaction: discord.Interaction):
        mod = interaction.user
        guild = interaction.guild
        owner = guild.owner # This automatically fetches you (the server owner)

        # Build the alert embed
        embed = discord.Embed(
            title="🚨 Pending Ban Request",
            description=f"{mod.mention} is requesting permission to ban {self.target_member.mention}.",
            color=0xf38ba8 # Catppuccin Red
        )
        embed.add_field(name="User ID", value=self.target_member.id, inline=False)
        embed.add_field(name="Reason", value=self.reason.value, inline=False)
        embed.add_field(name="Duration / Evidence", value=self.duration.value, inline=False)
        embed.set_footer(text="Awaiting your approval. Select an option below.")

        # Send it to you directly
        try:
            view = BanApprovalView(self.target_member, mod, self.reason.value, self.duration.value)
            await owner.send(embed=embed, view=view)
            
            # Confirm to the mod
            await interaction.response.send_message(f"✅ Ban request for `{self.target_member.name}` has been sent directly to Skrody for review.", ephemeral=True)
        except discord.Forbidden:
            # Fallback if your DMs are closed
            await interaction.response.send_message("❌ Failed to send request. Skrody's DMs are currently closed!", ephemeral=True)

# ---------------------------------------------------------
# THE COMMANDS: Slash & Right-Click Context Menu
# ---------------------------------------------------------
class BanQueue(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        # 1. Create the Custom Right-Click Menu Button
        self.ctx_menu = app_commands.ContextMenu(
            name="Request Ban (Barbara)",
            callback=self.request_ban_context,
        )
        self.bot.tree.add_command(self.ctx_menu)

    async def cog_unload(self):
        # Clean up the menu if the cog is ever reloaded
        self.bot.tree.remove_command(self.ctx_menu.name, type=self.ctx_menu.type)

    # 2. The Right-Click Logic
    async def request_ban_context(self, interaction: discord.Interaction, user: discord.Member):
        # Check permissions manually for context menus
        if not interaction.user.guild_permissions.kick_members:
            await interaction.response.send_message("❌ You do not have permission to request bans.", ephemeral=True)
            return

        if user == interaction.user or user == self.bot.user:
            await interaction.response.send_message("You cannot submit a ban request for yourself or the bot.", ephemeral=True)
            return

        # Pop up the form
        await interaction.response.send_modal(BanRequestModal(user))

    # 3. The Standard Slash Command Logic
    @app_commands.command(
        name="request-ban", 
        description="Mods: Request the owner to ban a user."
    )
    @app_commands.checks.has_permissions(kick_members=True)
    async def request_ban_slash(self, interaction: discord.Interaction, user: discord.Member):
        if user == interaction.user or user == self.bot.user:
            await interaction.response.send_message("You cannot submit a ban request for yourself or the bot.", ephemeral=True)
            return

        # Pop up the form
        await interaction.response.send_modal(BanRequestModal(user))

async def setup(bot):
    await bot.add_cog(BanQueue(bot))
