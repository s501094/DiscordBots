import discord
from discord.ext import commands
import yt_dlp
import traceback
import asyncio
if not discord.opus.is_loaded():
    discord.opus.load_opus('/opt/homebrew/lib/libopus.dylib')

# Suppress noise about console usage from errors
yt_dlp.utils.bug_reports_message = lambda *args, **kwargs: ''

ytdl_format_options = {
    'format': 'bestaudio/best',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',  # bind to ipv4 since ipv6 addresses cause issues sometimes
}

ffmpeg_options = {
    'options': '-vn -loglevel error',
    # These options help keep live streams from buffering/disconnecting
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5' 
}

ytdl = yt_dlp.YoutubeDL(ytdl_format_options)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get('title')
        self.url = data.get('url')

    @classmethod
    async def from_url(cls, url, *, loop=None, stream=False):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=not stream))

        if 'entries' in data:
            # take first item from a playlist
            data = data['entries'][0]

        filename = data['url'] if stream else ytdl.prepare_filename(data)
        return cls(discord.FFmpegPCMAudio(filename, **ffmpeg_options), data=data)


class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="join", help="Tells the bot to join the voice channel")
    async def join(self, ctx):
        if not ctx.message.author.voice:
            return await ctx.send("You are not connected to a voice channel!")
        
        channel = ctx.message.author.voice.channel
        
        # If the bot is already in a channel, move it to the new one
        if ctx.voice_client is not None:
            return await ctx.voice_client.move_to(channel)
            
        await channel.connect()

    @commands.command(name="lofi", help="Streams the classic Lofi Girl radio")
    async def lofi(self, ctx):
        # We enforce the join command first
        if ctx.voice_client is None:
            await ctx.invoke(self.join)

        async with ctx.typing():
            try:
                # The official Lofi Girl YouTube live stream URL
                url = "https://www.youtube.com/watch?v=jfKfPfyJRdk"
                player = await YTDLSource.from_url(url, loop=self.bot.loop, stream=True)
                ctx.voice_client.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
                await ctx.send(f'🎧 Now playing: **{player.title}**')
            except Exception as e:
                # This forces the raw, detailed error to print in your terminal
                print("\n--- ERROR DETAILS ---")
                traceback.print_exc()
                print("---------------------\n")
                await ctx.send("An error occurred. Check the terminal for the real error message.")


    @commands.command(name="leave", help="To make the bot leave the voice channel")
    async def leave(self, ctx):
        voice_client = ctx.message.guild.voice_client
        if voice_client.is_connected():
            await voice_client.disconnect()
            await ctx.send("Disconnected from the voice channel.")
        else:
            await ctx.send("The bot is not connected to a voice channel.")

async def setup(bot):
    await bot.add_cog(Music(bot))
