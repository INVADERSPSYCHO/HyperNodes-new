
import os
import json
import discord
from discord.ext import commands

# ==========================================
# HYPERNODES ALL-IN-ONE EMBED BOT
# ==========================================

TOKEN = os.getenv("TOKEN")
PREFIX = os.getenv("PREFIX", ".")

LOGO_URL = "https://cdn.discordapp.com/avatars/1581338505018347623/8cc87f58e93b73c4daa4fc1bbf40b75f.png?size=512"

BANNER_URL = "https://cdn.discordapp.com/banners/1581338505018347623/251453e60082e40eca6ae92f8d74d44c.png?size=4096"

DATA_FILE = "hypernodes_data.json"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(
    command_prefix=PREFIX,
    intents=intents,
    help_command=None
)

# ==========================================
# DATA STORAGE
# ==========================================

def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

data = load_data()

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def get_guild(guild_id):
    return data.setdefault(str(guild_id), {
        "welcome_channel": None,
        "welcome_message": "Welcome {member} to {server}!",
        "draft": {
            "title": "HyperNodes",
            "description": "Your custom embed description.",
            "color": "#5865F2",
            "image": None,
            "thumbnail": LOGO_URL,
            "footer": "HyperNodes Community",
            "fields": []
        }
    })

# ==========================================
# EMBED BRANDING
# ==========================================

def brand_embed(embed):
    embed.set_thumbnail(url=LOGO_URL)
    embed.set_image(url=BANNER_URL)
    embed.set_footer(
        text="HyperNodes • Community",
        icon_url=LOGO_URL
    )
    return embed

def make_embed(title, description, color=0x5865F2):
    embed = discord.Embed(
        title=title,
        description=description,
        color=color
    )
    return brand_embed(embed)

def get_draft_embed(guild_id):
    draft = get_guild(guild_id)["draft"]

    try:
        color = int(draft["color"].replace("#", ""), 16)
    except (ValueError, AttributeError):
        color = 0x5865F2

    embed = discord.Embed(
        title=draft["title"] or None,
        description=draft["description"] or None,
        color=color
    )

    thumbnail = draft.get("thumbnail")
    image = draft.get("image")
    footer = draft.get("footer")

    if thumbnail:
        embed.set_thumbnail(url=thumbnail)

    if image:
        embed.set_image(url=image)

    if footer:
        embed.set_footer(text=footer, icon_url=LOGO_URL)

    for field in draft.get("fields", [])[:25]:
        embed.add_field(
            name=field["name"],
            value=field["value"],
            inline=field.get("inline", False)
        )

    return embed

# ==========================================
# EVENTS
# ==========================================

@bot.event
async def on_ready():
    print("================================")
    print(f"HyperNodes online: {bot.user}")
    print(f"Prefix: {PREFIX}")
    print("Embed system loaded!")
    print("================================")

@bot.event
async def on_member_join(member):
    settings = get_guild(member.guild.id)
    channel_id = settings.get("welcome_channel")

    if not channel_id:
        return

    channel = member.guild.get_channel(channel_id)

    if not channel:
        return

    message = settings.get(
        "welcome_message",
        "Welcome {member} to {server}!"
    )

    message = message.format(
        member=member.mention,
        server=member.guild.name,
        member_count=member.guild.member_count
    )

    embed = discord.Embed(
        title="🎉 Welcome to HyperNodes!",
        description=(
            f"{message}\n\n"
            f"👤 **Member:** {member.mention}\n"
            f"📊 **Members:** {member.guild.member_count}"
        ),
        color=0x5865F2
    )

    embed.set_thumbnail(url=member.display_avatar.url)
    brand_embed(embed)

    try:
        await channel.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions.none()
        )
    except discord.HTTPException as error:
        print(f"Welcome error: {error}")

# ==========================================
# SETUP COMMAND
# ==========================================

@bot.command()
@commands.has_guild_permissions(manage_guild=True)
async def setup(ctx, channel: discord.TextChannel = None):
    if channel:
        settings = get_guild(ctx.guild.id)
        settings["welcome_channel"] = channel.id
        save_data()

        description = (
            f"✅ Welcome channel configured: {channel.mention}\n\n"
            "Your welcome system is ready!"
        )
    else:
        description = (
            "**HyperNodes Setup**\n\n"
            f"`{PREFIX}setup #welcome` — Configure welcome channel\n"
            f"`{PREFIX}rules` — Send server rules\n"
            f"`{PREFIX}terms` — Send server terms\n"
            f"`{PREFIX}embed` — Custom embed help\n"
            f"`{PREFIX}announce #channel message` — Announcement"
        )

    embed = make_embed("⚙️ HyperNodes Setup", description)
    await ctx.send(embed=embed)

# ==========================================
# RULES COMMAND
# ==========================================

@bot.command()
@commands.has_guild_permissions(manage_guild=True)
async def rules(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel

    description = """
**1. Respect Everyone**
Treat all members with respect. Harassment and hate speech are not allowed.

**2. No Spam**
Do not spam messages, mentions or unwanted promotions.

**3. No Scams**
Scams, phishing, malicious links and suspicious downloads are prohibited.

**4. Use Correct Channels**
Keep conversations in their appropriate channels.

**5. Protect Privacy**
Never share anyone's private information without permission.

**6. Follow Staff Instructions**
Respect moderators and their decisions.

**7. Follow Discord Guidelines**
All members must follow Discord's Terms of Service and Community Guidelines.

**8. Enjoy HyperNodes**
Help us keep this community friendly and welcoming!
"""
    embed = make_embed("🛡️ HYPERNODES • SERVER RULES", description)
    await channel.send(embed=embed)
    await ctx.send(f"✅ Rules embed sent to {channel.mention}.")

# ==========================================
# TERMS COMMAND
# ==========================================

@bot.command()
@commands.has_guild_permissions(manage_guild=True)
async def terms(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel

    description = """
**1. Acceptance**
By participating in HyperNodes, you agree to follow these Terms.

**2. Community Conduct**
Members must behave respectfully and responsibly.

**3. Platform Guidelines**
Follow Discord's Terms of Service and Community Guidelines.

**4. Prohibited Activities**
Scams, spam, harassment and malicious activities are not allowed.

**5. Privacy**
Do not publish another person's private information without permission.

**6. Moderation**
Moderators may remove content or restrict access when necessary.

**7. Updates**
These Terms may be updated when required. Members are responsible for following the latest version.
"""
    embed = make_embed("📜 HYPERNODES • TERMS & CONDITIONS", description)
    await channel.send(embed=embed)
    await ctx.send(f"✅ Terms embed sent to {channel.mention}.")

# ==========================================
# CUSTOM EMBED BUILDER
# ==========================================

@bot.group(invoke_without_command=True)
@commands.has_guild_permissions(manage_guild=True)
async def embed(ctx):
    description = f"""
**HyperNodes Custom Embed Builder**

`{PREFIX}embed title <text>`
`{PREFIX}embed description <text>`
`{PREFIX}embed color <hex>`
`{PREFIX}embed image <url>`
`{PREFIX}embed thumbnail <url>`
`{PREFIX}embed footer <text>`
`{PREFIX}embed field Name | Value`
`{PREFIX}embed preview`
`{PREFIX}embed send #channel`
`{PREFIX}embed clear`

Create your own embeds and send them to any channel!
"""
    await ctx.send(embed=make_embed("🎨 EMBED BUILDER", description))

@embed.command(name="title")
@commands.has_guild_permissions(manage_guild=True)
async def embed_title(ctx, *, text):
    settings = get_guild(ctx.guild.id)
    settings["draft"]["title"] = text[:256]
    save_data()
    await ctx.send("✅ Embed title updated.")

@embed.command(name="description")
@commands.has_guild_permissions(manage_guild=True)
async def embed_description(ctx, *, text):
    settings = get_guild(ctx.guild.id)
    settings["draft"]["description"] = text[:4000]
    save_data()
    await ctx.send("✅ Embed description updated.")

@embed.command(name="color")
@commands.has_guild_permissions(manage_guild=True)
async def embed_color(ctx, color):
    color = color.lstrip("#")

    try:
        value = int(color, 16)
        if len(color) not in (3, 6) or value > 0xFFFFFF:
            raise ValueError
        if len(color) == 3:
            color = "".join(ch * 2 for ch in color)
    except ValueError:
        return await ctx.send("❌ Use a valid hex color, e.g. `5865F2`.")

    settings = get_guild(ctx.guild.id)
    settings["draft"]["color"] = "#" + color
    save_data()
    await ctx.send(f"✅ Embed color set to `#{color}`.")

@embed.command(name="image")
@commands.has_guild_permissions(manage_guild=True)
async def embed_image(ctx, url):
    if not url.startswith(("https://", "http://")):
        return await ctx.send("❌ Please provide a valid image URL.")

    settings = get_guild(ctx.guild.id)
    settings["draft"]["image"] = url
    save_data()
    await ctx.send("✅ Embed image updated.")

@embed.command(name="thumbnail")
@commands.has_guild_permissions(manage_guild=True)
async def embed_thumbnail(ctx, url):
    if not url.startswith(("https://", "http://")):
        return await ctx.send("❌ Please provide a valid image URL.")

    settings = get_guild(ctx.guild.id)
    settings["draft"]["thumbnail"] = url
    save_data()
    await ctx.send("✅ Embed thumbnail updated.")

@embed.command(name="footer")
@commands.has_guild_permissions(manage_guild=True)
async def embed_footer(ctx, *, text):
    settings = get_guild(ctx.guild.id)
    settings["draft"]["footer"] = text[:2048]
    save_data()
    await ctx.send("✅ Embed footer updated.")

@embed.command(name="field")
@commands.has_guild_permissions(manage_guild=True)
async def embed_field(ctx, *, text):
    if "|" not in text:
        return await ctx.send(
            "❌ Format: `.embed field Field Name | Field Value`"
        )

    name, value = [part.strip() for part in text.split("|", 1)]

    if not name or not value or len(name) > 256 or len(value) > 1024:
        return await ctx.send("❌ Invalid field name or value.")

    settings = get_guild(ctx.guild.id)
    fields = settings["draft"].setdefault("fields", [])

    if len(fields) >= 25:
        return await ctx.send("❌ Maximum 25 fields allowed.")

    fields.append({
        "name": name,
        "value": value,
        "inline": False
    })
    save_data()
    await ctx.send("✅ Embed field added.")

@embed.command(name="preview")
@commands.has_guild_permissions(manage_guild=True)
async def embed_preview(ctx):
    await ctx.send(embed=get_draft_embed(ctx.guild.id))

@embed.command(name="send")
@commands.has_guild_permissions(manage_guild=True)
async def embed_send(ctx, channel: discord.TextChannel):
    try:
        await channel.send(embed=get_draft_embed(ctx.guild.id))
        await ctx.send(f"✅ Custom embed sent to {channel.mention}.")
    except discord.HTTPException as error:
        await ctx.send(f"❌ Could not send embed: {error}")

@embed.command(name="clear")
@commands.has_guild_permissions(manage_guild=True)
async def embed_clear(ctx):
    settings = get_guild(ctx.guild.id)
    settings["draft"] = {
        "title": "HyperNodes",
        "description": "Your custom embed description.",
        "color": "#5865F2",
        "image": None,
        "thumbnail": LOGO_URL,
        "footer": "HyperNodes Community",
        "fields": []
    }
    save_data()
    await ctx.send("✅ Embed builder reset.")

# ==========================================
# WELCOME MESSAGE CUSTOMIZATION
# ==========================================

@bot.command()
@commands.has_guild_permissions(manage_guild=True)
async def welcome(ctx, *, message):
    settings = get_guild(ctx.guild.id)

    settings["welcome_message"] = message
    save_data()

    await ctx.send(
        "✅ Welcome message updated!\n"
        "Placeholders: `{member}`, `{server}`, `{member_count}`"
    )

# ==========================================
# ANNOUNCEMENT COMMAND
# ==========================================

@bot.command()
@commands.has_guild_permissions(manage_guild=True)
async def announce(ctx, channel: discord.TextChannel, *, message):
    embed = make_embed("📢 HYPERNODES • ANNOUNCEMENT", message)

    await channel.send(embed=embed)
    await ctx.send(f"✅ Announcement sent to {channel.mention}.")

# ==========================================
# HELP COMMAND
# ==========================================

@bot.command()
async def help(ctx):
    description = f"""
**⚙️ Setup**
`{PREFIX}setup #welcome`

**👋 Welcome**
`{PREFIX}welcome <message>`

**📜 Server Information**
`{PREFIX}rules`
`{PREFIX}terms`

**🎨 Custom Embeds**
`{PREFIX}embed`
`{PREFIX}embed preview`
`{PREFIX}embed send #channel`

**📢 Announcements**
`{PREFIX}announce #channel <message>`

**Made with HyperNodes branding.**
"""
    await ctx.send(embed=make_embed("✨ HYPERNODES • HELP", description))

# ==========================================
# ERROR HANDLER
# ==========================================

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        return await ctx.send("❌ You need **Manage Server** permission.")

    if isinstance(error, commands.MissingRequiredArgument):
        return await ctx.send(
            f"❌ Missing argument. Use `{PREFIX}help`."
        )

    if isinstance(error, commands.BadArgument):
        return await ctx.send("❌ Invalid channel or argument.")

    if isinstance(error, commands.CommandNotFound):
        return

    print(f"Command error: {error}")

# ==========================================
# START BOT
# ==========================================

if not TOKEN:
    raise RuntimeError("TOKEN environment variable is missing!")

bot.run(TOKEN)
  
