import discord
from discord.ext import commands
from discord import app_commands
import os
from openai import AsyncOpenAI

class AIChat(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Initialize the OpenAI client
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_TOKEN"))

    # @app_commands creates a Slash Command instead of a ! command
    @app_commands.command(name="ask", description="Ask the AI a question")
    async def ask(self, interaction: discord.Interaction, question: str):
        # Tell Discord we are thinking so it doesn't time out
        await interaction.response.defer()
        
        try:
            # Send the prompt to OpenAI
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo", # You can change this to gpt-4o if you have access
                messages=[
                    {"role": "system", "content": "You are a helpful, highly intelligent Discord bot."},
                    {"role": "user", "content": question}
                ]
            )
            
            answer = response.choices[0].message.content
            
            # Discord messages have a strict 2000 character limit
            if len(answer) > 2000:
                answer = answer[:1996] + "..."
                
            # Send the final response
            await interaction.followup.send(answer)
            
        except Exception as e:
            await interaction.followup.send(f"❌ An error occurred: {str(e)}")

async def setup(bot):
    await bot.add_cog(AIChat(bot))
