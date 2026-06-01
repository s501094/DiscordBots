import os
import asyncio
import discord
from discord.ext import commands
from pathlib import Path
from dotenv import load_dotenv
from aiohttp import web

# ADD THIS LINE so bot.py knows what RulesView and MultiRoleView are
from cogs.setup import RulesView, MultiRoleView

# 1. Setup Paths & Load Environment Variables
current_dir = Path(__file__).resolve().parent
# Adjusted path to match where your .env sits relative to your project layout
env_path = current_dir.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

TOKEN = os.getenv("DISCORD_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

# 2. Define Intents
intents = discord.Intents.default()
intents.message_content = True 

# 3. Initialize the Bot
bot = commands.Bot(command_prefix="!", intents=intents)

# ------------------------------------------------
# LIGHTWEIGHT WEBHOOK WEB SERVER (PI-SIDE API)
# ------------------------------------------------
class WebhookServer:
    def __init__(self, discord_bot):
        self.bot = discord_bot
        self.app = web.Application()
        self.app.router.add_post('/jumpscare', self.handle_jumpscare)
        
    async def handle_jumpscare(self, request):
        try:
            data = await request.json()
        except Exception:
            return web.Response(status=400, text="Bad Request - Invalid JSON")
        
        # Security Handshake Check
        if data.get("secret") != WEBHOOK_SECRET:
            print("🔒 Unauthorized webhook attempt blocked.")
            return web.Response(status=401, text="Unauthorized")
            
        print("🚨 Scream/Jumpscare payload received from gaming PC!")
        
        # Route directly to your asynchronous Twitch Cog logic
        twitch_cog = self.bot.get_cog('TwitchMod')
        if twitch_cog:
            # Safely hand off the task to the event loop so the API doesn't hang
            asyncio.create_task(twitch_cog.send_jumpscare_roast())
            return web.Response(status=200, text="Triggered Twitch Roast Successfully")
        else:
            print("⚠️ Webhook received but TwitchMod cog isn't loaded yet.")
            return web.Response(status=503, text="Twitch Service Unavailable")

    async def start(self):
        runner = web.AppRunner(self.app)
        await runner.setup()
        # Binds to all interfaces inside the container on port 8080
        site = web.TCPSite(runner, '0.0.0.0', 8080) 
        await site.start()
        print("🌐 Microservice Webhook API listening internally on port 8080")


@bot.event
async def setup_hook():
    # This tells the bot to keep listening for clicks on these IDs across restarts
    bot.add_view(RulesView())
    # We don't need to add the RoleViews here because they are dynamic, 
    # but the custom_id "role_" in the code handles the logic!

# 4. Bot Events
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name} (ID: {bot.user.id})")
    
    print("🔄 S.A.R.A. is sweeping for ghost commands and auto-syncing...")
    try:
        # Step 1: Sync the current, accurate list of commands globally
        synced = await bot.tree.sync()
        print(f"✅ Successfully synced {len(synced)} global command(s).")
        
        # Step 2: Hunt down and destroy rogue guild-specific commands (Ghosts)
        for guild in bot.guilds:
            # Clear the local guild tree
            bot.tree.clear_commands(guild=guild)
            # Push the empty tree to overwrite the cache
            await bot.tree.sync(guild=guild)
            
        print("👻 Ghost commands have been successfully purged.")
        
    except Exception as e:
        print(f"❌ Failed to sync or clean commands: {e}")

    print("------")
    print("🌐 S.A.R.A. is online and ready for the grid.")

# ------------------------------------------------
# THE INSTANT SYNC COMMAND
# ------------------------------------------------
@bot.command(name="sync", help="Instantly syncs all slash commands to this specific server.")
@commands.has_permissions(administrator=True)
async def sync(ctx):
    bot.tree.copy_global_to(guild=ctx.guild)
    synced = await bot.tree.sync(guild=ctx.guild)
    await ctx.send(f"🔄 Instantly synced {len(synced)} slash command(s) directly to this server!")

# ------------------------------------------------
# THE DUPLICATE CLEANUP COMMAND
# ------------------------------------------------
@bot.command(name="cleanup", help="Removes duplicate server-specific slash commands.")
@commands.has_permissions(administrator=True)
async def cleanup(ctx):
    bot.tree.clear_commands(guild=ctx.guild)
    await bot.tree.sync(guild=ctx.guild)
    await ctx.send("🧹 Server-specific commands wiped! You should now only see the global commands.")

# ------------------------------------------------
# 5. Load Cogs Function
# ------------------------------------------------
async def load_cogs():
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py'):
            await bot.load_extension(f'cogs.{filename[:-3]}')
            print(f"Loaded cog: {filename}")

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: discord.app_commands.AppCommandError):
    print(f"❌ Slash Command Error Detected: {error}")
    if interaction.response.is_done():
        await interaction.followup.send(f"⚠️ An error occurred: {error}", ephemeral=True)
    else:
        await interaction.response.send_message(f"⚠️ An error occurred: {error}", ephemeral=True)

# ------------------------------------------------
# 6. Main Asynchronous Startup Sequence
# ------------------------------------------------
async def main():
    async with bot:
        # 1. Load your modular architecture extensions
        await load_cogs()
        
        # 2. Spin up the background web listener for your PC agent
        api_server = WebhookServer(bot)
        await api_server.start()
        
        # 3. Fire up the core gateway connection
        await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
