# bot.py
# Job of this file: run the Discord bot and handle the /eat command.

import asyncio
import os

import discord
from discord import app_commands
from dotenv import load_dotenv

# Load the secrets from .env BEFORE importing claude_client,
# because claude_client reads ANTHROPIC_API_KEY as soon as it's imported
load_dotenv()
from claude_client import get_meal_options

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

# Your Discord server's ID. Registering the command to one server
# makes it show up instantly instead of taking up to an hour.
MY_SERVER = discord.Object(id=int(os.getenv("GUILD_ID")))


def format_option(number, option):
    # Turn one meal option (a dictionary) into a readable Discord message
    macros = option["macros"]

    lines = []
    lines.append(f"**Option {number}: {option['name']}** ({option['time_minutes']} min)")
    lines.append(f"_{option['why']}_")
    lines.append(
        f"~{macros['calories']} cal | "
        f"{macros['protein_g']}g protein | "
        f"{macros['carbs_g']}g carbs | "
        f"{macros['fat_g']}g fat"
    )

    lines.append("")
    lines.append("**Ingredients**")
    for ingredient in option["ingredients"]:
        lines.append(f"- {ingredient['grams']}g {ingredient['item']}")

    lines.append("")
    lines.append("**Steps**")
    step_number = 1
    for step in option["steps"]:
        lines.append(f"{step_number}. {step}")
        step_number = step_number + 1

    return "\n".join(lines)


@tree.command(name="eat", description="Get 3 meal ideas that fit your goals", guild=MY_SERVER)
@app_commands.describe(meal = "breakfast, lunch, dinner, or snack", craving="What are you in the mood for? e.g. something warm, 20 mins")
async def eat(interaction: discord.Interaction, meal: str, craving: str = "anything"):
    # Discord only waits 3 seconds for a reply. Claude takes longer,
    # so "defer" tells Discord: I'm working on it, show 'thinking...'
    await interaction.response.defer()

    try:
        # Run the Claude call in a separate thread so the bot doesn't freeze while waiting
        options = await asyncio.to_thread(get_meal_options, craving, meal)
    except Exception as error:
        await interaction.followup.send(f"Something went wrong: {error}")
        return

    # Discord messages max out at 2000 characters, so send one message per option
    number = 1
    for option in options:
        message = format_option(number, option)
        await interaction.followup.send(message)
        number = number + 1


@client.event
async def on_ready():
    # When the bot starts, register the /eat command with your server
    await tree.sync(guild=MY_SERVER)
    print(f"Logged in as {client.user}")


client.run(os.getenv("DISCORD_TOKEN"))
