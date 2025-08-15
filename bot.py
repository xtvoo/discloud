# bot.py
import discord
from discord import app_commands
import requests
import os

BOT_TOKEN = os.getenv("TOKEN")  # Discloud will provide this
CLASSIC_SHIRT_TYPE_ID = 11  # Roblox Classic Shirt category ID

class MyBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        print("✅ Slash commands synced globally.")

bot = MyBot()

@bot.event
async def on_ready():
    print(f"🤖 Logged in as {bot.user}")

@bot.tree.command(name="check", description="Check if a Roblox user owns a Classic Shirt")
async def check(interaction: discord.Interaction, username: str):
    await interaction.response.defer()
    user_id = get_roblox_user_id(username)
    if not user_id:
        await interaction.followup.send(f"❌ Could not find Roblox user `{username}`.")
        return

    if check_for_classic_shirt(user_id):
        await interaction.followup.send(f"✅ {username} has at least one Classic Shirt.")
    else:
        await interaction.followup.send(f"❌ {username} does not have any Classic Shirts.")

def get_roblox_user_id(username):
    url = f"https://api.roblox.com/users/get-by-username?username={username}"
    r = requests.get(url).json()
    return r.get("Id")

def check_for_classic_shirt(user_id):
    page = 1
    while True:
        url = f"https://inventory.roblox.com/v2/users/{user_id}/inventory/{CLASSIC_SHIRT_TYPE_ID}?pageNumber={page}&itemsPerPage=50"
        r = requests.get(url).json()
        if "data" not in r:
            return False
        if len(r["data"]) > 0:
            return True
        if not r["data"]:
            return False
        page += 1

bot.run(BOT_TOKEN)
