import os
import json
import discord
from discord.ext import commands
from discord import app_commands

# ================= CONFIG =================
TOKEN = os.getenv("TOKEN") or "YOUR_BOT_TOKEN_HERE"
PREFIX = os.getenv("PREFIX", ".")
SETTINGS_FILE = "server_data.json"

# Tere Asli Links
PANEL_LINK = "https://panel.hypermc.lol/"
TICKET_LINK = "https://discord.com/channels/1495412922220941452/1581276380623142954"

# Naya Custom Banner Link
CUSTOM_BANNER = "https://cdn.discordapp.com/banners/1581338505018347623/f80d1b3b0db7d83b6b5bc7e9747093f1.png?size=4096"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix=PREFIX, intents=intents, help_command=None)
        
    async def setup_hook(self):
        await self.tree.sync()
        print("✅ Slash commands synced!")

bot = MyBot()

# ================= STORAGE =================
def load_data():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"greet": {}, "responder": {}}

data = load_data()

def save_data():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

# ================= GLOBAL BRANDING HELPER =================
def apply_global_branding(embed, guild):
    # Icon lagana
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    # Banner lagana (Pehle custom banner try karega, agar nahi toh server banner)
    if CUSTOM_BANNER:
        embed.set_image(url=CUSTOM_BANNER)
    elif guild.banner:
        embed.set_image(url=guild.banner.url)
        
    # Footer me panel link
    embed.set_footer(
        text=f"🖥️ Panel: {PANEL_LINK}",
        icon_url=guild.icon.url if guild.icon else discord.Embed.Empty
    )
    return embed

# ================= CUSTOM RESPONDER EVENT =================
@bot.event
async def on_message(message):
    if message.author.bot or not message.guild:
        return

    content_lower = message.content.lower()
    responders = data["responder"].get(str(message.guild.id), {})

    for trigger, response_text in responders.items():
        if trigger.lower() in content_lower:
            try:
                webhooks = await message.channel.webhooks()
                webhook = discord.utils.get(webhooks, name="HyperNodes AutoResponder")
                if webhook is None:
                    webhook = await message.channel.create_webhook(name="HyperNodes AutoResponder")
                
                embed = discord.Embed(description=response_text, color=discord.Color.blurple())
                apply_global_branding(embed, message.guild)
                
                await webhook.send(
                    embed=embed,
                    username="HyperNodes Support",
                    avatar_url=message.guild.icon.url if message.guild.icon else None
                )
            except discord.Forbidden:
                pass
            break 

    await bot.process_commands(message)

# ================= BASIC EVENTS =================
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    print("🚀 HyperNodes Bot is online!")

# ================= PREMIUM WELCOME =================
@bot.event
async def on_member_join(member):
    greet_data = data["greet"].get(str(member.guild.id))
    if not greet_data or not greet_data.get("enabled"):
        return
        
    channel = member.guild.get_channel(greet_data["channel"])
    if not channel: return

    msg = greet_data["message"].replace("{member}", member.mention).replace("{server}", member.guild.name).replace("{member_count}", str(member.guild.member_count))
    
    embed = discord.Embed(
        title="👑 WELCOME TO THE FAMILY",
        description=f"{msg}\n\n**📌 Important Links:**\n> 🛒 **[Purchase Hosting]({TICKET_LINK})**\n> 🖥️ **[Access Panel]({PANEL_LINK})**",
        color=discord.Color.from_rgb(255, 0, 127)
    )
    embed.set_author(name=f"Welcome to {member.guild.name}!", icon_url=member.guild.icon.url if member.guild.icon else None)
    embed.set_thumbnail(url=member.display_avatar.url)
    apply_global_branding(embed, member.guild)
    
    await channel.send(embed=embed)

# ================= HELPER COMMANDS =================
@bot.hybrid_command(name="help", description="Show all bot commands")
async def custom_help(ctx):
    embed = discord.Embed(title="🤖 HyperNodes Bot Commands", description="Here is the list of commands:", color=discord.Color.blurple())
    embed.add_field(name="General", value=f"`/panel`\n`/plans`\n`/rules`", inline=False)
    embed.add_field(name="Admin", value=f"`/sentembdrs`\n`/responder add`\n`/greet setup`", inline=False)
    apply_global_branding(embed, ctx.guild)
    await ctx.send(embed=embed)

@bot.hybrid_command(name="panel", description="Get HyperNodes control panel link")
async def panel_cmd(ctx):
    embed = discord.Embed(title="🖥️ HyperNodes Control Panel", description=f"Access your server panel here:\n**[Click to Login]({PANEL_LINK})**", color=discord.Color.green())
    apply_global_branding(embed, ctx.guild)
    await ctx.send(embed=embed)

@bot.hybrid_command(name="plans", description="Buy HyperNodes hosting plans", aliases=["buy", "pricing"])
async def plans_cmd(ctx):
    embed = discord.Embed(title="💎 HyperNodes Plans & Pricing", description=f"Want to purchase a server?\n\n🎟️ **[Click Here to Open a Ticket]({TICKET_LINK})**", color=discord.Color.blue())
    apply_global_branding(embed, ctx.guild)
    await ctx.send(embed=embed)

# ================= ADMIN: PREMIUM EMBED SENDER =================
@bot.hybrid_command(name="sentembdrs", description="Send a custom embed with Title and Description")
@app_commands.describe(
    channel="Select the channel where you want to send the embed",
    title="Enter the main headline of the embed",
    description="Enter the main text/content of the embed",
    color="Enter a hex color code (e.g., #FF007F) or leave blank for default"
)
@commands.has_guild_permissions(manage_messages=True)
async def sentembdrs(ctx, channel: discord.TextChannel, title: str, description: str, color: str = None):
    
    embed_color = discord.Color.from_rgb(255, 0, 127)
    if color:
        try:
            if color.startswith("#"):
                embed_color = discord.Color(int(color.strip('#'), 16))
            else:
                embed_color = discord.Color(int(color))
        except ValueError:
            pass 

    embed = discord.Embed(title=title, description=description, color=embed_color)
    apply_global_branding(embed, ctx.guild)
    
    try:
        await channel.send(embed=embed)
        if ctx.interaction is None:
            await ctx.message.delete()
        else:
            await ctx.send(f"✅ Embed sent successfully in {channel.mention}!", ephemeral=True)
    except discord.Forbidden:
        await ctx.send("❌ I don't have permission to send messages in that channel.", ephemeral=True)

# ================= CUSTOM RESPONDER SETUP =================
@bot.hybrid_group(name="responder", description="Manage auto-responders")
@commands.has_guild_permissions(manage_messages=True)
async def responder(ctx):
    await ctx.send(f"Usage: `/responder add` or `/responder remove`")

@responder.command(name="add", description="Add an auto-responder")
@commands.has_guild_permissions(manage_messages=True)
async def responder_add(ctx, trigger: str, *, reply: str):
    guild_data = data["responder"].setdefault(str(ctx.guild.id), {})
    guild_data[trigger.lower()] = reply
    save_data()
    await ctx.send(f"✅ Auto-responder added for word: **{trigger}**")

@responder.command(name="remove", description="Remove an auto-responder")
@commands.has_guild_permissions(manage_messages=True)
async def responder_remove(ctx, trigger: str):
    guild_data = data["responder"].get(str(ctx.guild.id), {})
    if trigger.lower() in guild_data:
        del guild_data[trigger.lower()]
        save_data()
        await ctx.send(f"✅ Auto-responder removed for word: **{trigger}**")
    else:
        await ctx.send("❌ Trigger not found.")

# ================= GREET SYSTEM =================
@bot.hybrid_group(name="greet", description="Manage welcome system")
@commands.has_guild_permissions(manage_guild=True)
async def greet(ctx):
    await ctx.send(f"Usage: `/greet setup` | `/greet message`")

@greet.command(name="setup", description="Set welcome channel")
@commands.has_guild_permissions(manage_guild=True)
async def greet_setup(ctx, channel: discord.TextChannel):
    guild_data = data["greet"].setdefault(str(ctx.guild.id), {"enabled": True, "message": "Greetings, {member}! 🫡\n\nWelcome to the ultimate hosting frontier. You are our {member_count}th warrior to join **{server}**. ⚡"})
    guild_data["channel"] = channel.id
    guild_data["enabled"] = True
    save_data()
    await ctx.send(f"✅ Welcome messages enabled in {channel.mention}")

# ================= RULES =================
@bot.hybrid_command(name="rules", description="Show server rules")
async def rules_cmd(ctx):
    desc = "**1. Be Respectful**\nNo harassment or hate speech.\n\n**2. No Spam**\nNo message spam or unwanted promos.\n\n**3. No Scams**\nPhishing and malicious links are banned.\n\n**4. Follow Staff**\nListen to moderators.\n\n**5. Have Fun!**"
    embed = discord.Embed(title="🛡️ HyperNodes — Server Rules", description=desc, color=discord.Color.green())
    apply_global_branding(embed, ctx.guild)
    await ctx.send(embed=embed)

# ================= ERROR HANDLING =================
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        return await ctx.send("❌ You need **Manage Server** or **Manage Messages** permission.", ephemeral=True)
    print(f"Command error: {error}")

# ================= START =================
if __name__ == "__main__":
    bot.run(TOKEN)
