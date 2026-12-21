# AzerothBot

A Discord bot built with `discord.py` for querying *World of Warcraft: Forever* character profiles, active quests, and ruleset status via the Blizzard Battle.net API.

## Features

- **Character Lookups:** Retrieve character summaries, stats, equipment, professions, specializations, and in-progress quests using the `profile-forever-{region}` namespace.
- **Dynamic & Static Game Data:** Look up server/ruleset status, items, and creatures.
- **Centralized API Layer:** Uses an async `aiohttp` client with cached OAuth token management and a shared `_blizzard_get` request helper for consistent headers, parameters, and error handling.
- **Modular Architecture:** Built with `discord.py` Cogs and a subclassed `commands.Bot` (`AzerothBot`) with global error handling.
- **Structured Logging:** Uses Python's `logging` module for timestamped, level-based console output.

> **Note on Quests:** Blizzard's Game Data quest endpoints (`/data/wow/quest/...`) are not available on *Forever* namespaces. Quest data is pulled directly from the Character Profile endpoints (`/profile/wow/character/.../quests`).

## Tools

- **Python** 3.10+
- **discord.py** 2.x
- **aiohttp**
- **python-dotenv**

## Project Structure

```text
.
├── main.py          # Entry point, logging config, bot startup & presence
├── azerothbot.py    # AzerothBot (commands.Bot subclass), session & token cache
├── repo.py          # Blizzard Battle.net API client and _blizzard_get helper
├── cogs/            # Command Cogs (character lookups, utilities, etc.)
├── .env             # Local secrets (not committed)
└── requirements.txt
