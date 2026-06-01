import os
import random
import discord
from twitchio.ext import commands as twitch_commands
from discord.ext import commands

class TwitchMod(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.twitch_bot = twitch_commands.Bot(
            token=os.getenv("TWITCH_TOKEN"),
            client_id=os.getenv("TWITCH_CLIENT_ID"),
            client_secret=os.getenv("TWITCH_CLIENT_SECRET"),
            bot_id=os.getenv("TWITCH_BOT_ID"),
            prefix="!",
            initial_channels=[os.getenv("TWITCH_CHANNEL")]
        )
        
        # Register the event and commands
        self.twitch_bot.event_message = self.event_twitch_message
        self.twitch_bot.add_command(self.set_title)
        self.twitch_bot.add_command(self.set_game)
        
        import asyncio
        asyncio.create_task(self.twitch_bot.start())

    # --- THE "BARBARA" BRAIN ---
    async def event_twitch_message(self, message):
        if message.echo: return # Ignore bot's own messages

        # 1. Follower Check Logic
        is_follower = False
        try:
            # Check if user follows you
            # Note: Requires 'moderator:read:followers' scope on your Twitch Token
            user_follow = await self.twitch_bot.fetch_followers(
                user_id=message.author.id, 
                to_id=os.getenv("TWITCH_BOT_ID")
            )
            is_follower = len(user_follow) > 0
        except Exception:
            # Fallback if the token lacks scope
            is_follower = False

        # 2. Sassy Interaction (Followers Only)
        if is_follower:
            # 15% chance to roast, or 100% if they tag the bot
            if "skr0dy" in message.content.lower() or random.random() < 0.15:
                # Use the AI logic from your ai_chat cog
                ai_cog = self.bot.get_cog('AIChat')
                if ai_cog:
                    try:
                        response = await ai_cog.client.chat.completions.create(
                            model="gpt-3.5-turbo",
                            messages=[
                                {"role": "system", "content": "You are a sassy, sarcastic Twitch bot named skrody-bot. You act like the bot 'Barbara'. You love to roast the streamer Ty and give the chat a hard time. Be witty and punchy. Keep it under 200 characters."},
                                {"role": "user", "content": f"{message.author.name} says: {message.content}"}
                            ]
                        )
                        await message.channel.send(response.choices[0].message.content)
                    except Exception as e:
                        print(f"AI Error: {e}")

        # This line ensures that !settitle and !setgame still work
        await self.twitch_bot.handle_commands(message)

    # --- TWITCH COMMANDS ---

    @twitch_commands.command(name="settitle")
    async def set_title(self, ctx, *, title: str):
        if ctx.author.is_mod or ctx.author.is_broadcaster:
            await ctx.author.channel.modify_stream(token=os.getenv("TWITCH_TOKEN"), title=title)
            await ctx.send(f"✅ Stream title updated to: {title}")
            
            # Log to Discord
            log_ch = discord.utils.get(self.bot.get_all_channels(), name="bot-logs")
            if log_ch:
                await log_ch.send(f"📺 **Twitch Update:** {ctx.author.name} changed the title to: *{title}*")

    @twitch_commands.command(name="setgame")
    async def set_game(self, ctx, *, game_name: str):
        if ctx.author.is_mod or ctx.author.is_broadcaster:
            games = await self.twitch_bot.search_categories(game_name)
            if games:
                target = games[0]
                await ctx.author.channel.modify_stream(token=os.getenv("TWITCH_TOKEN"), game_id=target.id)
                await ctx.send(f"🎮 Category updated to: {target.name}")
                
                log_ch = discord.utils.get(self.bot.get_all_channels(), name="bot-logs")
                if log_ch:
                    await log_ch.send(f"📺 **Twitch Update:** {ctx.author.name} changed the game to: *{target.name}*")

async def setup(bot):
    await bot.add_cog(TwitchMod(bot))
