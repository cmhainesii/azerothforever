"""
***----------------------------------------------------------------------------
*** HELPER / UTILITY FUNCTIONS
***>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
"""


import urllib.parse
import math
from config import *

WOW_CLASS_COLORS: dict[str, int] = {
    "Warrior": 0xC69B6D,
    "Paladin": 0xF48CBA,
    "Hunter": 0xAAD372,
    "Rogue": 0xFFF468,
    "Priest": 0xFFFFFF,
    "Death Knight": 0xC41E3A,
    "Shaman": 0x0070DD,
    "Mage": 0x3FC7EB,
    "Warlock": 0x8788EE,
    "Monk": 0x00FF98,
    "Druid": 0xFF7C0A,
    "Demon Hunter": 0xA330C9,
    "Evoker": 0x33937F,
}

WOWHEAD_BASE_URL = "https://wowhead.com"


def format_diff(val1: int, val2: int) -> str:
    diff = val1 - val2
    if diff > 0:
        return f"+{diff}"
    return str(diff)  # Handles negative ("-3") and zero ("0") naturally


def formatted_name(first_name: str, last_name: str) -> str :

    return f"{first_name.strip().lower().capitalize()} {last_name.strip().lower().capitalize()}"



def to_wowhead_version(version: str) -> str:
    if version == "tbc":
        return "tbc"
    elif version == "era":
        return "classic"
    elif version == "mop":
        return "mop-classic"
    elif version == "forever":
        return "forever"
    else:
        return "invalid"

def get_wowhead_item_link(id: str) -> str:
    return f"{WOWHEAD_BASE_URL}/{VERSION}/item={id}"


def get_wowhead_creature_link(id: str) -> str:
    return f"{WOWHEAD_BASE_URL}/{VERSION}/npc={id}/"


def get_wowhead_quest_link(id: str) -> str:
    return f"{WOWHEAD_BASE_URL}/{VERSION}/quest={id}"

def is_valid_version(version: str) -> bool:
    VALID_VERSIONS = { "era", "tbc", "mop", "forever" }

    return version in VALID_VERSIONS

def format_with_gold(copper_in) -> str :
    gold = copper_in // 10_000
    silver = copper_in % 10_000 // 100
    copper = copper_in % 100
    return f"{gold}g {silver}s {copper}c"

def format_slug(name: str) -> str:
    cleaned = name.strip().lower().replace(' ', '-').replace("'", "")
    # Percent-encode Unicode characters (e.g. 'ö' becomes '%C3%B6')
    return urllib.parse.quote(cleaned, safe="")

def get_xp_progress(level: int, current_xp: int) -> str:

    if level >= MAX_LEVEL:
        return "Max Level"

    needed_xp = FOREVER_XP_TABLE.get(level)

    if not needed_xp:
        return "Unknown"

    pct = math.ceil((current_xp / needed_xp) * 100)
    return f"{pct:.1f}"