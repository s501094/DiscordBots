import discord
from discord.ext import commands
from discord import app_commands

# ==========================================
# REACTION-STYLE BUTTONS FOR ROLES
# ==========================================
class RoleButton(discord.ui.Button):
    def __init__(self, role_name, style, emoji):
        super().__init__(label=role_name, style=style, emoji=emoji, custom_id=f"role_{role_name.replace(' ', '_')}")

    async def callback(self, interaction: discord.Interaction):
        role = discord.utils.get(interaction.guild.roles, name=self.label)
        if role:
            if role in interaction.user.roles:
                await interaction.user.remove_roles(role)
                await interaction.response.send_message(f"Removed **{self.label}** role.", ephemeral=True)
            else:
                await interaction.user.add_roles(role)
                await interaction.response.send_message(f"Added **{self.label}** role!", ephemeral=True)

class MultiRoleView(discord.ui.View):
    def __init__(self, role_list, styles):
        super().__init__(timeout=None)
        for name, emoji in role_list.items():
            self.add_item(RoleButton(name, styles, emoji))

# ==========================================
# THE RULES VIEW (Restored & Fixed)
# ==========================================
class RulesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ I Accept the Rules", style=discord.ButtonStyle.success, custom_id="accept_rules_btn")
    async def accept_rules(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Using the base '👤 • Member' role from the new design layout
        role = discord.utils.get(interaction.guild.roles, name="👤 • Member")
        if role:
            await interaction.user.add_roles(role)
            await interaction.response.send_message("Welcome to the community!", ephemeral=True)
        else:
            await interaction.response.send_message("Verification role configuration error. Please contact staff.", ephemeral=True)

# ==========================================
# THE COMPLETED SETUP COG
# ==========================================
class ServerSetup(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def get_or_create_role(self, guild, name, color=discord.Color.default(), hoist=False, permissions=discord.Permissions.none()):
        role = discord.utils.get(guild.roles, name=name)
        if not role:
            role = await guild.create_role(name=name, color=color, hoist=hoist, permissions=permissions)
        return role

    @app_commands.command(name="setup_server", description="The Ultimate Professional Layout")
    @app_commands.checks.has_permissions(administrator=True) 
    async def setup_server(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild

        # ==========================================
        # 1. CREATE ALL ROLES FROM IMAGE LAYOUT
        # ==========================================
        colors = {
            "game": discord.Color.from_str("#1ABC9C"),       
            "gender": discord.Color.from_str("#E74C3C"),     
            "female": discord.Color.from_str("#9B59B6"),     
            "male": discord.Color.from_str("#3498DB"),       
            "level": discord.Color.from_str("#2ECC71"),      
            "bot": discord.Color.from_str("#34495E"),        
            "member": discord.Color.from_str("#95A5A6"),     
            "vip": discord.Color.from_str("#F1C40F"),        
            "staff": discord.Color.from_str("#16A085"),      
            "mod": discord.Color.from_str("#2980B9"),        
            "admin": discord.Color.from_str("#F39C12"),      
            "manager": discord.Color.from_str("#27AE60"),    
            "owner": discord.Color.from_str("#C0392B")       
        }

        roles_to_create = [
            # Games
            ("🏎️ • GTA V", colors["game"], True),
            ("🧜 • League of Legends", colors["game"], True),
            ("🎮 • Fortnite", colors["female"], True),
            ("🔫 • CS:GO", colors["vip"], True),
            ("⛏️ • Minecraft", colors["level"], True),
            ("⚡ • Valorant", colors["gender"], True),
            ("ーーー GAMES ーーー", discord.Color.default(), False), 
            
            # Genders
            ("❌ • Non-Binary", colors["gender"], True),
            ("👧 • Female", colors["female"], True),
            ("👦 • Male", colors["male"], True),
            ("ーーー GENDER ーーー", discord.Color.default(), False),

            # Levels
            ("🏆 • Level 1", colors["level"], False),
            ("🏆 • Level 5", colors["level"], False),
            ("🏆 • Level 10", colors["level"], False),
            ("🏆 • Level 15", colors["level"], False),
            ("🏆 • Level 20", colors["level"], False),
            ("🏆 • Level 25", colors["level"], False),
            ("🏆 • Level 30", colors["level"], False),
            ("🏆 • Level 35", colors["level"], False),
            ("🏆 • Level 40", colors["level"], False),
            ("🏆 • Level 45", colors["level"], False),
            ("🏆 • Level 50", colors["level"], False),
            ("ーーー LEVELS ーーー", discord.Color.default(), False),

            # Utility & Perks
            ("🤖 • Bots", colors["bot"], True),
            ("👤 • Member", colors["member"], True),
            ("💎 • VIP", colors["vip"], True),
            ("🏆 • MVP", colors["level"], True),
            
            # Color Roles
            ("❤️ • Red", colors["gender"], False),
            ("💜 • Purple", colors["female"], False),
            ("💛 • Yellow", colors["vip"], False),
            ("💚 • Green", colors["level"], False),
            ("💙 • Blue", colors["male"], False),
            ("ーーー COLORS ーーー", discord.Color.default(), False),

            # Moderation & Administration
            ("💠 • Staff Team", colors["staff"], True),
            ("⚔️ • Moderator", colors["mod"], True),
            ("🛠️ • Administrator", colors["admin"], True),
            ("⚙️ • Manager", colors["manager"], True),
            ("🎓 • Owner", colors["owner"], True)
        ]

        created_roles = {}
        for name, color, hoist in roles_to_create:
            role = await self.get_or_create_role(guild, name, color=color, hoist=hoist)
            created_roles[name] = role

        admin_role = created_roles.get("🛠️ • Administrator")
        mod_role = created_roles.get("⚔️ • Moderator")
        staff_role = created_roles.get("💠 • Staff Team")
        manager_role = created_roles.get("⚙️ • Manager")
        owner_role = created_roles.get("🎓 • Owner")

        # ==========================================
        # 2. OVERWRITE PERMISSION TEMPLATES
        # ==========================================
        everyone = guild.default_role

        read_only_overwrites = {
            everyone: discord.PermissionOverwrite(read_messages=True, send_messages=False, add_reactions=False)
        }

        staff_only_overwrites = {
            everyone: discord.PermissionOverwrite(read_messages=False, view_channel=False),
        }
        for r in [staff_role, mod_role, admin_role, manager_role, owner_role]:
            if r:
                staff_only_overwrites[r] = discord.PermissionOverwrite(read_messages=True, view_channel=True, send_messages=True, connect=True)

        # ==========================================
        # 3. BUILD SERVER TREE (Channels & Categories)
        # ==========================================

        # --- CATEGORY: DELETE THIS ---
        cat_delete = await guild.create_category("ーー DELETE THIS ーー")
        await cat_delete.create_voice_channel("🔊 Read #information topic", overwrites=read_only_overwrites)
        await cat_delete.create_voice_channel("🔊 Best Bot: dub.sh/marvo", overwrites=read_only_overwrites)

        # --- CATEGORY: IMPORTANT ---
        cat_important = await guild.create_category("💳 | IMPORTANT")
        await cat_important.create_text_channel("👋︱welcome", overwrites=read_only_overwrites)
        await cat_important.create_text_channel("📄︱information", overwrites=read_only_overwrites)
        await cat_important.create_text_channel("🔔︱announcments", overwrites=read_only_overwrites)
        roles_chan = await cat_important.create_text_channel("🌍︱self-roles", overwrites=read_only_overwrites)
        await cat_important.create_text_channel("⭐︱starboard", overwrites=read_only_overwrites)
        await cat_important.create_text_channel("📊︱polls")
        await cat_important.create_text_channel("⚡︱boosts", overwrites=read_only_overwrites)

        # --- CATEGORY: MISC ---
        cat_misc = await guild.create_category("🎁 | MISC")
        await cat_misc.create_text_channel("🎁︱giveaways", overwrites=read_only_overwrites)
        await cat_misc.create_text_channel("📅︱events")
        await cat_misc.create_text_channel("✨︱qotd")
        await cat_misc.create_text_channel("📌︱fotd")

        # --- CATEGORY: MAIN ---
        cat_main = await guild.create_category("🎯 | MAIN")
        await cat_main.create_text_channel("🌸︱introductions")
        await cat_main.create_text_channel("💬︱general")
        await cat_main.create_text_channel("📷︱media")
        await cat_main.create_text_channel("⏰︱counting")

        # --- CATEGORY: SOCIAL ---
        cat_social = await guild.create_category("🏆 | SOCIAL")
        await cat_social.create_text_channel("🎮︱gaming")
        await cat_social.create_text_channel("🍭︱anime")
        await cat_social.create_text_channel("🎨︱artwork")
        await cat_social.create_text_channel("😂︱memes")
        await cat_social.create_text_channel("🍰︱food")
        await cat_social.create_text_channel("🎶︱songs")
        await cat_social.create_text_channel("📚︱suggestions")

        # --- CATEGORY: PLAYGROUND ---
        cat_playground = await guild.create_category("😂 | PLAYGROUND")
        await cat_playground.create_text_channel("🤖︱commands")
        await cat_playground.create_text_channel("🐸︱dankmemer")
        await cat_playground.create_text_channel("👾︱mudae")
        await cat_playground.create_text_channel("🧙︱akinator")
        await cat_playground.create_text_channel("🎰︱casino")
        await cat_playground.create_text_channel("🎲︱minigames")

        # --- CATEGORY: VOICE ---
        cat_voice = await guild.create_category("🔊 | VOICE")
        await cat_voice.create_voice_channel("🔊 • Public [1]")
        await cat_voice.create_voice_channel("🔊 • Public [2]")
        await cat_voice.create_voice_channel("🔊 • Public [3]")
        await cat_voice.create_voice_channel("➕ • Lobby")
        await cat_voice.create_voice_channel("💤 • AFK")

        # --- CATEGORY: MUSIC ---
        cat_music = await guild.create_category("🎶 | MUSIC")
        await cat_music.create_text_channel("🎼︱song-requests")
        await cat_music.create_voice_channel("🎵 ︱Music [1]")
        await cat_music.create_voice_channel("🎵 ︱Music [2]")
        await cat_music.create_voice_channel("🎵 ︱Music [3]")

        # --- CATEGORY: GAMING VOICE HUB ---
        cat_gaming_rooms = await guild.create_category("🎮 | GAMING")
        await cat_gaming_rooms.create_text_channel("🔎︱lfg")
        await cat_gaming_rooms.create_voice_channel("🎮 ︱Room [1]")
        await cat_gaming_rooms.create_voice_channel("🎮 ︱Room [2]")
        await cat_gaming_rooms.create_voice_channel("🎮 ︱Room [3]")

        # --- CATEGORY: STAFF ZONE (🔒 Locked) ---
        cat_staff = await guild.create_category("🎯 | STAFF", overwrites=staff_only_overwrites)
        await cat_staff.create_text_channel("📚︱information")
        await cat_staff.create_text_channel("🎓︱staff-news")
        await cat_staff.create_text_channel("🌅︱absence")
        await cat_staff.create_text_channel("📝︱staff-chat")
        await cat_staff.create_text_channel("🔎︱logs")
        await cat_staff.create_text_channel("📛︱mod-logs")
        await cat_staff.create_text_channel("➕︱invites")
        await cat_staff.create_text_channel("📩︱community-news")
        await cat_staff.create_voice_channel("📝︱staff-voice")

        # ==========================================
        # 4. DISPATCH SELF-ASSIGNABLE ROLE INTERFACES
        # ==========================================
        await roles_chan.purge(limit=20)
        
        games_payload = {
            "🏎️ • GTA V": "🏎️", 
            "🧜 • League of Legends": "🧜", 
            "🎮 • Fortnite": "🎮", 
            "🔫 • CS:GO": "🔫", 
            "⛏️ • Minecraft": "⛏️", 
            "⚡ • Valorant": "⚡"
        }
        
        genders_payload = {
            "❌ • Non-Binary": "❌",
            "👧 • Female": "👧",
            "👦 • Male": "👦"
        }

        colors_payload = {
            "❤️ • Red": "❤️",
            "💜 • Purple": "💜",
            "💛 • Yellow": "💛",
            "💚 • Green": "💚",
            "💙 • Blue": "💙"
        }

        game_embed = discord.Embed(title="🎮 Select Your Games", color=colors["game"])
        await roles_chan.send(embed=game_embed, view=MultiRoleView(games_payload, discord.ButtonStyle.secondary))

        gender_embed = discord.Embed(title="👥 Select Your Gender Identity", color=colors["gender"])
        await roles_chan.send(embed=gender_embed, view=MultiRoleView(genders_payload, discord.ButtonStyle.secondary))

        color_embed = discord.Embed(title="🎨 Select Your Name Color", color=colors["male"])
        await roles_chan.send(embed=color_embed, view=MultiRoleView(colors_payload, discord.ButtonStyle.secondary))

        await interaction.followup.send("✅ Server setup complete! Channel hierarchy, locked staff categories, and roles built successfully.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(ServerSetup(bot))
