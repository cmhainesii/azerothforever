import discord
import asyncio
from repo import *
from discord.ext import commands
import azerothbot


class Character(commands.Cog):
    """Commands for looking up player character summaries, gear, stats, and talents."""

    def __init__(self, bot: azerothbot.AzerothBot) -> None:
        self.bot = bot

    @commands.command(name="inspect", aliases=['ins', 'i'],
             help="Detailed summary via DM")
    async def inspect_character(self, ctx: commands.Context, first_name: str = commands.parameter(
        description="First Name"), last_name: str = commands.parameter(description="Last name")) -> None:


        async with ctx.typing():
        
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            char_name = f"{first_name.strip().lower().capitalize()} {last_name.strip().lower().capitalize()}"

            summary, equip, stats, professions, specs, quest_data = await asyncio.gather(
                get_character_summary(self.bot.session, token, first_name, last_name),
                get_character_equipment(self.bot.session, token, first_name, last_name),
                get_character_stats(self.bot.session, token, first_name, last_name),
                get_character_professions(self.bot.session, token, first_name, last_name),
                get_character_specs(self.bot.session, token, first_name, last_name),
                get_quests_inprogress(self.bot.session, token, first_name, last_name)
            )


            responses = []
            errors = []


            # Character Summary

            if not summary or "error" in summary:
                errors.append(discord.Embed(
                    title="Character Summary Not Found",
                    description=summary.get("error", "An unknown error has occurred."),
                    color=discord.Color.red()))
            else:
                char_class: str = summary["class"]
                embed_color = WOW_CLASS_COLORS.get(char_class, 0x5865F2)

                raw_guild: str = summary['guild']
                guild_display: str = raw_guild.replace(" | Guild: ", "") if raw_guild else "None"

                embed = discord.Embed(
                    title=char_name,
                    description=f"Level **{summary['level']}** {summary['race']} {char_class} ({summary['gender']})",
                    color=embed_color)

                embed.add_field(name="Item Level", value=str(summary['ilvl']), inline=True)
                embed.add_field(name="XP Progress", value=f"{summary['xp_progress_pct']}%", inline=True)
                embed.add_field(name="Faction", value=summary['faction'], inline=True)
                embed.add_field(name="Ruleset", value=summary['ruleset'], inline=True)
                embed.add_field(name="Guild", value=guild_display, inline=True)

                embed.set_footer(text=f"WoW {summary['version'].capitalize()}: Character Summary")

                responses.append(embed)


            if not equip or "error" in equip:
                errors.append(discord.Embed(
                    title="Equipment Not Found",
                    description=equip.get("error"),
                    color=discord.Color.red()))
            else:
                embed = discord.Embed(
                    description=f"**Equipment:**",
                    color=embed_color)

                for piece in equip["equipment"]:
                    embed.add_field(name=piece.get("slot"), value=piece.get("name"), inline=True)

                embed.set_footer(text=f"WoW {equip['version'].capitalize()}: Equipment Summary")
                responses.append(embed)

            # Stats
            if not stats or "error" in stats:
                errors.append(discord.Embed(
                    title="Character Stats Error",
                    description=stats.get("error", "An unexpected error has occurred."),
                    color=discord.Color.red()))
            
            else:
            
                
                embed = discord.Embed(
                    description="**Stats:**",
                    color=embed_color
                )

                embed.add_field(name="Strength", value=stats.get("strength", 0), inline=True)
                embed.add_field(name="Agility", value=stats.get("agility", 0), inline=True)
                embed.add_field(name="Stamina", value=stats.get("stamina", 0), inline=True)
                embed.add_field(name="Intellect", value=stats.get("intellect", 0), inline=True)
                embed.add_field(name="Spirit", value=stats.get("spirit", 0), inline=True)
                embed.add_field(name="Armor", value=stats.get("armor", 0), inline=True)

                embed.set_footer(text="WoW Forever Character Stats")

                responses.append(embed)
            
            
            # Professions

            if not professions or "error" in professions:
                errors.append(discord.Embed(
                    title="Error Retrieving Profession Data",
                    description=professions.get("error", "An unknown error has occurred."),
                    color=discord.Color.red()))

            else:
                embed = discord.Embed(
                description="**Professions:**",
                color=embed_color)

                primary = [f"**{p['name']}**: {p['skill']} / {p['max_skill']}"for p in professions["primary"]]
                secondary = [f"**{p['name']}**: {p['skill']} / {p['max_skill']}" for p in professions["secondary"]]

                embed.add_field(
                    name="Primary Professions:",
                    value="\n".join(primary) if primary else "None",
                    inline=False
                )

                embed.add_field(
                    name="Secondary Professions:",
                    value="\n".join(secondary) if secondary else "None",
                    inline=False
                )

                embed.set_footer(text=f"WoW {VERSION.capitalize()}: Profession Summary")
                responses.append(embed)

            # Specs

            if not specs or "error" in specs:
                errors.append(discord.Embed(
                    title="Specializations Not Found",
                    description=specs.get("error", "Unknown error"),
                    color=discord.Color.red()))
                
            else:

                embed = discord.Embed(
                    description="**Specialization:**",
                    color=embed_color,
                )

                trees: list[dict] = specs.get("trees", [])
                for tree_data in trees:
                    tree_name: str = tree_data.get("tree", "Unknown Tree")
                    talents: list[dict[str, str | int]] = tree_data.get("talents", [])

                    total_points: int = sum(int(t.get("rank", 0)) for t in talents)
                    talent_lines: list[str] = [
                        f"• {t.get('name', 'Unknown')} ({t.get('rank', 0)})"
                        for t in talents
                    ]

                    field_value: str = "\n".join(talent_lines) if talent_lines else "No points spent"
                    # Discord caps individual embed field values at 1024 characters
                    if len(field_value) > 1024:
                        field_value = field_value[:1021] + "..."

                    embed.add_field(
                        name=f"{tree_name} ({total_points})",
                        value=field_value,
                        inline=True,
                    )

                embed.set_footer(text=f"WoW {specs['version'].capitalize()}: Specialization Summary")

                responses.append(embed)

                # Quests



                if not quest_data or "error" in quest_data:
                    errors.append(discord.Embed(
                        title="Error Retrieving Quest Data",
                        description=quest_data.get("error", "An unknown error has occurred."),
                        color=discord.Color.red()))
                else:
                    embed = discord.Embed(
                        title="Quests: In-Progress",
                        description=f"For: **{quest_data.get("name", "Unknown Name")}**",
                        color=embed_color
                    )
        
                    quests = quest_data.get("results", [])
        
                    for quest in quests[:25]:
                        name = quest.get("name", "Unknown Name")
                        id = quest.get("id", 0)
                        url = get_wowhead_quest_link(id)
                        embed.add_field(name=name, value=url, inline=True)
        
                    embed.set_footer(text="WoW Forever: Quests In-Progress")
        
                    responses.append(embed)

                    if len(quests) > 25:
                        embed = discord.Embed(
                            title="Quests: In-Progress",
                            description=f"For: **{quest_data.get("name", "Unknown Name")}**",
                            color=embed_color
                        )
        
                        for quest in quests[25:]:
                            name = quest.get("name", "Unknown Name")
                            id = quest.get("id", 0)
                            url = get_wowhead_quest_link(id)
                            embed.add_field(name=name, value=url, inline=True)
        
                        responses.append(embed)
            
            if responses:
                await ctx.author.send(embeds=responses)

            if errors:
                await ctx.author.send(embeds=errors)

    @commands.command(name="equip", aliases=["equipment", "gear"],
             help="Returns a list of a character's equipment")
    async def character_equip(self, ctx: commands.Context, first_name: str = commands.parameter(description="First Name"), 
                            last_name: str = commands.parameter(description="Last Name")) -> None:
        assert self.bot.session is not None
        token = await self.bot.get_valid_blizzard_token()
        equip = await get_character_equipment(self.bot.session, token, first_name, last_name)

        if not equip or "error" in equip:
            error_embed = discord.Embed(
                title="Equipment Not Found",
                description=equip.get("error"),
                color=discord.Color.red()
            )
            await ctx.send(embed=error_embed)
            return


        embed = discord.Embed(
            title=f"Equipment:",
            description=f"**{first_name.lower().capitalize()} {last_name.lower().capitalize()}**",
            color=discord.Color.blue()
        )

        for piece in equip["equipment"]:
            embed.add_field(name=piece.get("slot"), value=piece.get("name"), inline=True)

        embed.set_footer(text=f"WoW: {equip['version'].capitalize()} Equipment Summary")

        await ctx.send(embed=embed)


    @commands.command(name="compare",
             help="Brief comparison of two players",)
    async def compare_characters(self, ctx: commands.Context,
                                first_name1: str = commands.parameter(
                                    description="Player 1 - First Name"
                                ), last_name1: str = commands.parameter(
                                    description="Player 1 - Last Name"
                                ),
                                first_name2: str = commands.parameter(
                                    description="Player 2 - First Name"
                                ), last_name2: str = commands.parameter(
                                    description="Player 2 - Last Name"
                                )) -> None:

        async with ctx.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            char1 = await get_character_summary(self.bot.session, token, first_name1, last_name1)
            char2 = await get_character_summary(self.bot.session, token, first_name2, last_name2)

            c1_name = f"{first_name1.strip().lower().capitalize()} {last_name1.strip().lower().capitalize()}"
            c2_name = f"{first_name2.strip().lower().capitalize()} {last_name2.strip().lower().capitalize()}"

            if not char1 or "error" in char1:
                error_embed = discord.Embed(
                    title="Character Summary Error",
                    description=(f"An error occurred fetching data for '{first_name1} {last_name1}'."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            if not char2 or "error" in char2:
                error_embed = discord.Embed(
                    title="Character Summary Error",
                    description=f"An error occurred fetching data for '{first_name2} {last_name2}'.",
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            level_difference = format_diff(char1['level'], char2['level'])
        
            
            ## *****
            ## Temporarily disabling item level comparison as it's missing from the API currently
            #item_level_difference = format_diff(char1['ilvl'], char2['ilvl'])
            item_level_difference = "Unavailable"

            response_embed = discord.Embed(
                title="Character Comparison",
                color = discord.Color.orange()
            )

            
            response_embed.add_field(
                name=c1_name, 
                value=(
                    f"Level **{char1['level']}** {char1['race']} {char1['class']}\n"
                    f"Item Level: **{char1['ilvl']}**"),
                    inline=True)

            response_embed.add_field(
                name="Difference",
                value=( 
                    f"Level: **{level_difference}**\n"
                    f"Item Level: **{item_level_difference}**"),
                    inline=True)

            response_embed.add_field(
                name=c2_name,
                value=(
                    f"Level **{char2['level']}** {char2['race']} {char2['class']}\n"
                    f"Item Level: **{char2['ilvl']}**"),
                    inline=True)

            response_embed.set_footer(text=f"Perspective: {c1_name} | WoW: {char1['version'].capitalize()}")

            await ctx.send(embed=response_embed)



    @commands.command(name="quests",
                      help="List in-progress quests")
    async def character_quests(self,
                               ctx: commands.Context,
                               first_name: str = commands.parameter(description="First Name"),
                               last_name: str = commands.parameter(description="Last Name")) -> None:

        async with ctx.typing():

            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await get_quests_inprogress(self.bot.session, token, first_name, last_name)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Error Retrieving Quest Data",
                    description=data.get("error", "An unknown error has occurred."),
                    color=discord.Color.red())

                await ctx.send(embed=error_embed)
                return

            embed = discord.Embed(
                title="Quests: In-Progress",
                description=f"For: **{data.get("name", "Unknown Name")}**",
                color=discord.Color.orange()
            )

            quests = data.get("results", [])

            for quest in quests[:25]:
                name = quest.get("name", "Unknown Name")
                id = quest.get("id", 0)
                url = get_wowhead_quest_link(id)
                embed.add_field(name=name, value=url, inline=True)

            embed.set_footer(text="WoW Forever: Quests In-Progress")

            await ctx.send(embed=embed)

            if len(quests) > 25:
                second_embed = discord.Embed(
                    title="Quests: In-Progress",
                    description=f"For: **{data.get("name", "Unknown Name")}**",
                    color=discord.Color.orange()
                )

                for quest in quests[25:]:
                    name = quest.get("name", "Unknown Name")
                    id = quest.get("id", 0)
                    url = get_wowhead_quest_link(id)
                    second_embed.add_field(name=name, value=url, inline=True)

                await ctx.send(embeds=[embed, second_embed])


    @commands.command(name="professions", aliases=["prof", "profs"],
             help="Summary of characters professions")
    async def character_professions(self, ctx: commands.Context,
                                    first_name: str = commands.parameter(description="First Name"),
                                    last_name: str = commands.parameter(description="Last Name")) -> None:

        async with ctx.typing():

            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            professions = await get_character_professions(self.bot.session, token, first_name, last_name)
            char_name = f"{first_name.strip().lower().capitalize()} {last_name.strip().lower().capitalize()}"

            if not professions or "error" in professions:
                error_embed = discord.Embed(
                    title="Error Retrieving Profession Data",
                    description=professions.get("error", "An unknown error has occurred."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            response_embed = discord.Embed(
                title="Profession Summary",
                description=f"For: **{char_name}**",
                color=discord.Color.orange()
            )

            

            primary = [f"**{p['name']}**: {p['skill']} / {p['max_skill']}"for p in professions["primary"]]
            secondary = [f"**{p['name']}**: {p['skill']} / {p['max_skill']}" for p in professions["secondary"]]

            response_embed.add_field(
                name="Primary Professions:",
                value="\n".join(primary) if primary else "None",
                inline=False
            )

            response_embed.add_field(
                name="Secondary Professions:",
                value="\n".join(secondary) if secondary else "None",
                inline=False
            )

            await ctx.send(embed=response_embed)    

    @commands.command(name="stats", aliases=['stat'],
                help="Returns base or effective character stats")
    async def character_stats(self, ctx: commands.Context,
                            first_name: str = commands.parameter(description="First Name"),
                            last_name: str = commands.parameter(description="Last Name"),
                            mode = commands.parameter(
                                default= "effective",
                                description="Must be set to either 'effective' or 'base'"
                            )) -> None:

        async with ctx.typing():
        
            is_effective: bool = mode.lower() not in ("base", "raw", "false", "no", "0")    

            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await get_character_stats(self.bot.session, token, first_name, last_name, is_effective)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Character Stats Error",
                    description=data.get("error", "An unexpected error has occurred."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            stat_type = "effective" if is_effective == True else "base"
            embed = discord.Embed(
                title=f"Character {stat_type.capitalize()} Stats",
                description="Results:",
                color=discord.Color.blue()
            )

            embed.add_field(name="**Name: **", value=f"**{data.get("name", "Unknown Name")}**", inline = False)
            embed.add_field(name="Strength", value=data.get("strength", 0), inline=True)
            embed.add_field(name="Agility", value=data.get("agility", 0), inline=True)
            embed.add_field(name="Stamina", value=data.get("stamina", 0), inline=True)
            embed.add_field(name="Intellect", value=data.get("intellect", 0), inline=True)
            embed.add_field(name="Spirit", value=data.get("spirit", 0), inline=True)
            embed.add_field(name="Armor", value=data.get("armor", 0), inline=True)

            embed.set_footer(text="WoW Forever Character Stats")

            await ctx.send(embed=embed)    

    @commands.command(name="status",
             aliases=['servers', 'server'],
             help="Returns server status for all rulesets")
    async def realm_status(self, ctx: commands.Context, region = commands.parameter(default= "us", description="Optionally specify a region")) -> None:
        region = region.strip().lower()

        async with ctx.typing():

            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await get_realm_status(self.bot.session, token, region)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Realm Status Error",
                    description=data['error'],
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return


            status_data = data.get("rulesets", [])
            embed = discord.Embed(
                title=f"Server Status: {region.upper()}",
                color=discord.Color.blue()
            )

            for s in status_data:
                embed.add_field(name=s.get("name", "Unknown Name"), value=s.get("status", "Unknown Status"), inline=True)

            embed.set_footer(text="WoW Forever Server/Ruleset Status")

            await ctx.send(embed=embed)

    @commands.command(name="char", aliases=["character"],
                help="Brief character summary")
    async def character_summary(self, ctx: commands.Context,
                                first_name: str = commands.parameter(description="First Name"),
                                last_name: str = commands.parameter(description="Last Name")) -> None:

        async with ctx.typing():
            token = await self.bot.get_valid_blizzard_token()
            assert self.bot.session is not None
            summary = await get_character_summary(self.bot.session, token, first_name, last_name)

            if "error" in summary:
                error_embed = discord.Embed(
                    title="Character Not Found",
                    description=summary["error"],
                    color=discord.Color.red(),
                )
                await ctx.send(embed=error_embed)
                return
            
            char_class: str = summary["class"]
            embed_color = WOW_CLASS_COLORS.get(char_class, 0x5865F2)

            raw_guild: str = summary['guild']
            guild_display: str = raw_guild.replace(" | Guild: ", "") if raw_guild else "None"

            embed = discord.Embed(
                title=f"{summary['first_name']} {summary['last_name']}",
                description=f"Level **{summary['level']}** {summary['race']} {char_class} ({summary['gender']})",
                color=embed_color
            )

            embed.add_field(name="Item Level", value=str(summary['ilvl']), inline=True)
            embed.add_field(name="XP Progress", value=f"{summary['xp_progress_pct']}%", inline=True)
            embed.add_field(name="Faction", value=summary['faction'], inline=True)
            embed.add_field(name="Ruleset", value=summary['ruleset'], inline=True)
            embed.add_field(name="Guild", value=guild_display, inline=True)
            #embed.add_field(name="Gender", value=summary['gender'], inline=True)

            embed.set_footer(text=f"WoW: {summary['version'].capitalize()} Character Summary")

            await ctx.send(embed=embed)

    @commands.command(name="item_search", aliases=["search", "isearch", "is"],
             help="Search for an item ID by name")
    async def item_search(self, ctx: commands.Context, *,
                        search_query: str = commands.parameter(description="Your Search Query")) -> None:

        async with ctx.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await search_items(self.bot.session, token, search_query)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Item Search Error",
                    description=data.get("error", "Unknown error."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            # Build embed response
            embed = discord.Embed(
                title="Item Search",
                description="Results:",
                color=discord.Color.blue()
            )
            for r in data.get("results", []):
                embed.add_field(name=r.get("id", 0), value=r.get("name", "Unknown Item"), inline=True)
            embed.set_footer(text="WoW Forever Item Search")

            await ctx.send(embed=embed)

    @commands.command(name="item",
             aliases=['itm'],
             help="Brief item summary & WoWHead URL")
    async def item_summary(self, ctx: commands.Context, item_id: str = commands.parameter(description="Item ID")) -> None:

        async with ctx.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await get_item_summary(self.bot.session, token, item_id)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Item Summary Error",
                    description=data.get("error", "Unknown error."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return
            embed = discord.Embed(
                title="Item Summary:",
                color=discord.Color.blue()
            )
            embed.add_field(name="Name", value=data.get("name", "Unknown Name"), inline=True)
            embed.add_field(name="WowHead", value=data.get("wowhead_url", ""), inline=False)
            embed.add_field(name="Level", value=data.get("level",0), inline=True)
            embed.add_field(name="Id", value=data.get("id", 0), inline=True)
            embed.add_field(name="Required Level", value=data.get("req_level", 0), inline=True)
            embed.add_field(name="Item Class", value=data.get("item_class", "Unknown Item Class"), inline=True)
            embed.add_field(name="Item Subclass", value=data.get("item_subclass", "Unknown Item Subclass"), inline=True)
            embed.add_field(name="Vendor Price", value=data.get("purchase_price", 0))
            embed.set_footer(text="WoW Forever Item Summary")

            await ctx.send(embed=embed)

    @commands.command(name="creature",
             help="Brief creature summary & WoWHead URL")
    async def creature_summary(self, ctx: commands.Context,
                            creature_id: str = commands.parameter(description="Creature ID")) -> None:

        async with ctx.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await get_creature_summary(self.bot.session, token, creature_id)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Creature Summary Error:",
                    description=data.get("error", "Unknown error."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            embed = discord.Embed(
                title="Creature Summary:",
                color=discord.Color.blue()
            )

            embed.add_field(name="Name", value=data.get("name", "Unknown Name"), inline=True)
            embed.add_field(name="WowHead Link", value=data.get("wowhead_url",""), inline=False)
            embed.add_field(name="Type", value=data.get("type", "Unknown Type"), inline=True)
            embed.add_field(name="Family", value=data.get("family", "Unknown Family"), inline=True)
            embed.add_field(name="Tameable?", value=data.get("tameable", "Unknown"), inline=True)

            embed.set_footer(text="WoW Forever Creature Summary")

            await ctx.send(embed=embed)

    

    @commands.command(name="creature_search", aliases=["csearch", "cs"],
             help="Search for a creature ID by name")
    async def creature_search(self, ctx: commands.Context, *,
                            search_query: str = commands.parameter(description="Your Search Query")) -> None:

        async with ctx.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            data = await search_creatures(self.bot.session, token, search_query)

            if not data or "error" in data:
                error_embed = discord.Embed(
                    title="Creature Search Error",
                    description=data.get("error", "Unknown error."),
                    color=discord.Color.red()
                )
                await ctx.send(embed=error_embed)
                return

            embed = discord.Embed(
                title="Creature Search Results:",
                description="Search WoW Forever Creatures",
                color=discord.Color.blue()
            )

            for r in data.get("results", []):
                embed.add_field(name=r.get("id", 0), value=r.get("name", "Unknown Creature"), inline=True)

            embed.set_footer(text=f"WoW Forever Creature Search")

            await ctx.send(embed=embed)


    @commands.command(name="st", help="Sunken temple statue order")
    async def sunken_temple(self, ctx: commands.Context) -> None:
        async with ctx.typing():
            await ctx.send("S N SW SE NW NE")



    @commands.command(name="token", hidden=True, help="DM the current API token (Owner only)")
    @commands.is_owner()
    async def debug_token(self, ctx: commands.Context) -> None:

        async with ctx.author.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            await ctx.author.send(f"Current Blizzard API Token: {token}")

                        


    @commands.command(name="specs", aliases=["spec", "talents"],
             help="List a characters tallent points")
    async def character_specs(self, ctx: commands.Context,
                            first_name: str = commands.parameter(description="First Name"),
                            last_name: str = commands.parameter(description="Last Name")) -> None:

        async with ctx.typing():
            assert self.bot.session is not None
            token = await self.bot.get_valid_blizzard_token()
            specs = await get_character_specs(self.bot.session, token, first_name, last_name)

            if not specs or "error" in specs:
                error_embed = discord.Embed(
                    title="Specializations Not Found",
                    description=specs.get("error", "Unknown error"),
                    color=discord.Color.red(),
                )
                await ctx.send(embed=error_embed)
                return

            embed = discord.Embed(
                title="Specializations:",
                description=f"**{specs['character']}**",
                color=discord.Color.blue(),
            )

            trees: list[dict] = specs.get("trees", [])
            for tree_data in trees:
                tree_name: str = tree_data.get("tree", "Unknown Tree")
                talents: list[dict[str, str | int]] = tree_data.get("talents", [])

                total_points: int = sum(int(t.get("rank", 0)) for t in talents)
                talent_lines: list[str] = [
                    f"• {t.get('name', 'Unknown')} ({t.get('rank', 0)})"
                    for t in talents
                ]

                field_value: str = "\n".join(talent_lines) if talent_lines else "No points spent"
                # Discord caps individual embed field values at 1024 characters
                if len(field_value) > 1024:
                    field_value = field_value[:1021] + "..."

                embed.add_field(
                    name=f"{tree_name} ({total_points})",
                    value=field_value,
                    inline=True,
                )

            embed.set_footer(text=f"WoW {specs['version'].capitalize()} Specialization Summary")

            await ctx.send(embed=embed)
