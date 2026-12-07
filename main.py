import asyncio
from pydoc import describe
from turtle import title
from unicodedata import name

from repo import *
from azerothbot import *
import discord
import os
from discord.ext import commands

from utils import format_diff

from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN", "")

intents = discord.Intents.default()
intents.message_content = True

# Create bot instance
bot: AzerothBot = AzerothBot(command_prefix="!", intents=intents)

#bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():

    # Set the bot's status
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="WoW: Forever | !help"
        )
    )

    print(f"We have logged in as {bot.user}")

    





bot.run(TOKEN)