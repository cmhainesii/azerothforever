from http.client import NOT_EXTENDED

import discord
from discord.ext import commands
import aiohttp

import time
import os

from dotenv import load_dotenv
load_dotenv()

from character import Character

# Grab client secret and ID to retrieve a Blizzard API token.
CLIENT_ID= os.getenv("BLIZZARD_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("BLIZZARD_CLIENT_SECRET", "")

class AzerothBot(commands.Bot):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.session: aiohttp.ClientSession | None = None
        self._token_cache: dict[str, str | float] = {
            "access_token": "",
            "expires_at": 0.0 }

    async def setup_hook(self) -> None:
        timeout = aiohttp.ClientTimeout(total=10)
        self.session = aiohttp.ClientSession(timeout=timeout)
        await self.add_cog(Character(self))

        if self.help_command:
            self.help_command.cog = self.get_cog("Character")

    async def close(self) -> None:
        if self.session and not self.session.closed:
            await self.session.close()
        await super().close()

    async def get_valid_blizzard_token(self) -> str:
        now = time.time()

        cached_token = self._token_cache["access_token"]
        expires_at = self._token_cache["expires_at"]
        if isinstance(cached_token, str) and cached_token and isinstance(expires_at, float) and now < expires_at:
            return cached_token

        url = "https://oauth.battle.net/token"
        #auth = aiohttp.BasicAuth(CLIENT_ID, CLIENT_SECRET)
        headers = {"Authorization": aiohttp.encode_basic_auth(CLIENT_ID, CLIENT_SECRET)}
        assert self.session is not None
        async with self.session.post(url, data={"grant_type": "client_credentials"}, headers=headers) as resp:
            resp.raise_for_status()
            res = await resp.json()

            token: str = res["access_token"]
            expires_in: int = res.get("expires_in", 86400)

            self._token_cache["access_token"] = token
            self._token_cache["expires_at"] = now + expires_in - 300

            print("Fetched fresh Blizzard API token.")

            return token

    async def on_command_error(self, ctx: commands.Context[AzerothBot], error: commands.CommandError) -> None:
        # Unwrap CommandInvokeError so you can inspect the actual exception if needed
        error = getattr(error, "original", error)

        if isinstance(error, commands.MissingRequiredArgument) and ctx.command:
            embed = discord.Embed(
                title="Missing Argument",
                description=(
                    f"Missing required argument: `{error.param.name}`\n"
                    f"**Usage:** `{ctx.prefix}{ctx.command.qualified_name} {ctx.command.signature}"
                ),
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)

        elif isinstance(error, commands.CommandNotFound):
            return

        elif isinstance(error, commands.NotOwner):
            await ctx.author.send("You do not have permission to run this command.")
            return
        else:
            raise error