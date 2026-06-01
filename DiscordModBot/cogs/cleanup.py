import discord
from discord import app_commands
from discord.ext import commands
import difflib

class DeleteSelect(discord.ui.Select):
    def __init__(self, group):
        options = []
        for i, item in enumerate(group):
            # Limit name to 100 chars to respect Discord API limits
            label_name = f"Delete: {item.name}"[:100]
            options.append(discord.SelectOption(label=label_name, description=f"ID: {item.id}", value=str(item.id)))
        
        super().__init__(
            placeholder="Select the ones you want to DELETE...", 
            min_values=1, 
            max_values=len(group), 
            options=options,
            row=0
        )
        self.group = group

    async def callback(self, interaction: discord.Interaction):
        view = self.view
        deleted_names = []
        
        for item in self.group:
            if str(item.id) in self.values:
                try:
                    await item.delete(reason="Interactive Admin Cleanup")
                    deleted_names.append(item.name)
                except Exception as e:
                    print(f"Failed to delete {item.name}: {e}")
        
        # Send a quick confirmation
        await interaction.response.send_message(f"🗑️ Nuked: {', '.join(deleted_names)}", ephemeral=True)
        
        # Move to the next group in the queue
        view.current_index += 1
        await view.update_message()

class InteractiveCleanupView(discord.ui.View):
    def __init__(self, interaction, duplicate_groups):
        super().__init__(timeout=1800) # 30 minute timeout so you aren't rushed
        self.interaction = interaction
        self.duplicate_groups = duplicate_groups
        self.current_index = 0

    async def update_message(self):
        # Check if we finished the whole list
        if self.current_index >= len(self.duplicate_groups):
            embed = discord.Embed(
                title="✅ Cleanup Complete", 
                description="You've gone through the entire queue! The server is looking pristine.", 
                color=0xa6e3a1
            )
            await self.interaction.edit_original_response(embed=embed, view=None)
            return

        group = self.duplicate_groups[self.current_index]
        is_category = isinstance(group[0], discord.CategoryChannel)
        type_str = "Category" if is_category else "Channel"

        embed = discord.Embed(
            title=f"🧹 Interactive Cleanup: {type_str} ({self.current_index + 1}/{len(self.duplicate_groups)})",
            description="Use the dropdown below to select the duplicates you want to **DELETE**. \n\n*Tip: If you aren't sure which one has chat history, click 'Skip' and check manually later.*",
            color=0xca9ee6
        )

        # List the options clearly
        for i, item in enumerate(group):
            parent = f"[{item.category.name}] " if not is_category and item.category else ""
            stats = f" *(Has {len(item.channels)} channels inside)*" if is_category else ""
            embed.add_field(name=f"Option {i+1}", value=f"{parent}**{item.name}**{stats}", inline=False)

        self.clear_items()
        
        # 1. Add Dropdown Menu
        self.add_item(DeleteSelect(group))
        
        # 2. Add Skip Button
        skip_btn = discord.ui.Button(label="Skip (Keep All)", style=discord.ButtonStyle.secondary, row=1)
        async def skip_callback(inter):
            await inter.response.defer()
            self.current_index += 1
            await self.update_message()
        skip_btn.callback = skip_callback
        self.add_item(skip_btn)
        
        # 3. Add Quit Button
        stop_btn = discord.ui.Button(label="Quit Cleanup", style=discord.ButtonStyle.danger, row=1)
        async def stop_callback(inter):
            await inter.response.edit_message(content="🛑 Cleanup paused. You can run the command again later to resume.", embed=None, view=None)
            self.stop()
        stop_btn.callback = stop_callback
        self.add_item(stop_btn)

        # Update the UI
        await self.interaction.edit_original_response(embed=embed, view=self)

class CleanupMod(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def normalize_name(self, name: str):
        return name.lower().replace("-", "").replace(" ", "").replace("_", "")

    @app_commands.command(
        name="interactive-cleanup", 
        description="Starts an interactive wizard to delete duplicate channels one by one."
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def interactive_cleanup(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        categories = guild.categories
        channels = guild.text_channels + guild.voice_channels
        all_duplicates = []

        # Scan Categories
        checked_cats = set()
        for i, cat1 in enumerate(categories):
            if cat1.id in checked_cats: continue
            current_group = [cat1]
            for cat2 in categories[i+1:]:
                if cat2.id in checked_cats: continue
                sim = difflib.SequenceMatcher(None, self.normalize_name(cat1.name), self.normalize_name(cat2.name)).ratio()
                if sim >= 0.85:
                    current_group.append(cat2)
                    checked_cats.add(cat2.id)
            if len(current_group) > 1:
                all_duplicates.append(current_group)
            checked_cats.add(cat1.id)

        # Scan Channels
        checked_chans = set()
        for i, ch1 in enumerate(channels):
            if ch1.id in checked_chans: continue
            current_group = [ch1]
            for ch2 in channels[i+1:]:
                if ch2.id in checked_chans: continue
                sim = difflib.SequenceMatcher(None, self.normalize_name(ch1.name), self.normalize_name(ch2.name)).ratio()
                if sim >= 0.85:
                    current_group.append(ch2)
                    checked_chans.add(ch2.id)
            if len(current_group) > 1:
                all_duplicates.append(current_group)
            checked_chans.add(ch1.id)

        if not all_duplicates:
            await interaction.edit_original_response(content="✨ Clean as a whistle! No duplicates found.")
            return

        # Launch Interactive UI
        view = InteractiveCleanupView(interaction, all_duplicates)
        await view.update_message()

async def setup(bot):
    await bot.add_cog(CleanupMod(bot))
