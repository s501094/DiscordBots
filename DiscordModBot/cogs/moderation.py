import discord
from discord.ext import commands
import datetime



class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # The !clear command
    @commands.command(name="clear", help="Clears a specified amount of messages.")
    @commands.has_permissions(manage_messages=True) # Security: Only mods can use this
    async def clear(self, ctx, amount: int = 5):
        # We add 1 to the amount to also delete the '!clear' command the user just typed
        deleted = await ctx.channel.purge(limit=amount + 1)
        
        # Send a temporary confirmation message that deletes itself after 3 seconds
        await ctx.send(f"🧹 Successfully cleared {len(deleted) - 1} messages.", delete_after=3)

    # Error handling just in case someone without permissions tries to use it
    @clear.error
    async def clear_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to delete messages!", delete_after=5)
    # The !kick command
    @commands.command(name="kick", help="Kicks a user from the server.")
    @commands.has_permissions(kick_members=True) # Security check
    async def kick(self, ctx, member: discord.Member, *, reason=None):
        # Prevent moderators from accidentally kicking themselves
        if member == ctx.author:
            return await ctx.send("You cannot kick yourself!")
        
        await member.kick(reason=reason)
        await ctx.send(f"👢 **{member.display_name}** has been kicked. Reason: {reason}")

    # Kick Error Handling
    @kick.error
    async def kick_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to kick members!")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("⚠️ Please specify a member to kick. Example: `!kick @user Spamming`")

    # The !ban command
    @commands.command(name="ban", help="Bans a user from the server.")
    @commands.has_permissions(ban_members=True) # Security check
    async def ban(self, ctx, member: discord.Member, *, reason=None):
        if member == ctx.author:
            return await ctx.send("You cannot ban yourself!")
            
        await member.ban(reason=reason)
        await ctx.send(f"🔨 **{member.display_name}** has been banned. Reason: {reason}")

    # The !timeout command
    @commands.command(name="timeout", help="Times out a user for a specified number of minutes.")
    @commands.has_permissions(moderate_members=True)
    async def timeout(self, ctx, member: discord.Member, minutes: int, *, reason=None):
        if member == ctx.author:
            return await ctx.send("You cannot time yourself out!")
            
        # Convert the integer into a timedelta object that Discord understands
        duration = datetime.timedelta(minutes=minutes)
        
        await member.timeout(duration, reason=reason)
        await ctx.send(f"🔇 **{member.display_name}** has been timed out for {minutes} minutes. Reason: {reason}")

    @timeout.error
    async def timeout_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to time people out!")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("⚠️ Usage: `!timeout @user <minutes> [reason]`")


    # Ban Error Handling
    @ban.error
    async def ban_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to ban members!")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("⚠️ Please specify a member to ban. Example: `!ban @user Rule violation`")
# This function is required to load the cog into the bot
async def setup(bot):
    await bot.add_cog(Moderation(bot))
