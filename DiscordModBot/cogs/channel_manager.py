import discord
import difflib
from discord.ext import commands

class DuplicateResolutionView(discord.ui.View):
    def __init__(self, existing_channel: discord.abc.GuildChannel):
        super().__init__(timeout=60.0)
        self.existing_channel = existing_channel
        self.result = None # Will store our final decision

    @discord.ui.button(label="Delete Old & Replace", style=discord.ButtonStyle.danger, custom_id="dup_replace")
    async def replace_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.existing_channel.delete(reason="Admin chose to overwrite duplicate channel.")
        self.result = "replace"
        await interaction.response.edit_message(content=f"🗑️ Deleted old `{self.existing_channel.name}`. Proceeding with new creation...", view=None)
        self.stop()

    @discord.ui.button(label="Keep Both", style=discord.ButtonStyle.primary, custom_id="dup_keep")
    async def keep_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.result = "keep"
        await interaction.response.edit_message(content="✅ Kept existing channel. Proceeding with duplicate creation...", view=None)
        self.stop()

    @discord.ui.button(label="Cancel Creation", style=discord.ButtonStyle.secondary, custom_id="dup_cancel")
    async def cancel_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.result = "cancel"
        await interaction.response.edit_message(content="🛑 Creation cancelled. Keeping existing setup.", view=None)
        self.stop()

class ChannelManager(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def find_potential_duplicate(self, guild: discord.Guild, proposed_name: str, threshold: float = 0.85):
        """
        Scans the server for channels with similar names using fuzzy matching.
        """
        # Strip dashes and spaces to ensure "voice-chat" matches "voicechat"
        clean_proposed = proposed_name.lower().replace("-", "").replace(" ", "").replace("_", "")
        
        for channel in guild.channels:
            clean_existing = channel.name.lower().replace("-", "").replace(" ", "").replace("_", "")
            
            # Calculate how similar the two strings are (0.0 to 1.0)
            similarity = difflib.SequenceMatcher(None, clean_proposed, clean_existing).ratio()
            
            if similarity >= threshold:
                return channel
                
        return None

    @discord.app_commands.command(name="smart-create-channel", description="Creates a channel but checks for duplicates first.")
    @discord.app_commands.checks.has_permissions(manage_channels=True)
    async def smart_create(self, interaction: discord.Interaction, channel_name: str):
        # 1. Scan for duplicates
        duplicate = self.find_potential_duplicate(interaction.guild, channel_name)
        
        if duplicate:
            # 2. Duplicate found! Prompt the user.
            view = DuplicateResolutionView(existing_channel=duplicate)
            await interaction.response.send_message(
                f"⚠️ **Wait up!** I found a channel that looks suspiciously like a duplicate: {duplicate.mention} (`{duplicate.name}`).\nWhat do you want me to do?",
                view=view,
                ephemeral=True
            )
            
            # Wait for the user to click a button
            await view.wait()
            
            if view.result == "cancel" or view.result is None:
                return # Stop the process
                
        else:
            # No duplicate found, acknowledge immediately
            await interaction.response.send_message(f"✨ Name looks clean. Creating `{channel_name}`...", ephemeral=True)
            
        # 3. Proceed with channel creation
        new_channel = await interaction.guild.create_text_channel(name=channel_name)
        
        # Follow up on the interaction to confirm
        await interaction.followup.send(f"✅ Successfully created {new_channel.mention}!", ephemeral=True)

async def setup(bot):
    await bot.add_cog(ChannelManager(bot))
