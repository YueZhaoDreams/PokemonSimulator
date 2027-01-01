from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode
import unicodedata

import httpx

from app.config import CACHE_DIR, TCGDEX_BASE
from app.engine.effects import parse_ability_effects, parse_attack
from app.engine.models import Ability, Card

CACHE_DIR.mkdir(parents=True, exist_ok=True)
_CLIENT = httpx.Client(timeout=20.0, headers={"User-Agent": "PokemonFamilySimulator/1.0"})
_SEARCH_CLIENT = httpx.Client(timeout=2.5, headers={"User-Agent": "PokemonFamilySimulator/1.0"})

ENERGY_NAME_TO_TYPE = {
    "grass energy": "Grass",
    "fire energy": "Fire",
    "water energy": "Water",
    "lightning energy": "Lightning",
    "psychic energy": "Psychic",
    "fighting energy": "Fighting",
    "darkness energy": "Darkness",
    "dark energy": "Darkness",
    "metal energy": "Metal",
    "fairy energy": "Fairy",
    "basic grass energy": "Grass",
    "basic fire energy": "Fire",
    "basic water energy": "Water",
    "basic lightning energy": "Lightning",
    "basic psychic energy": "Psychic",
    "basic fighting energy": "Fighting",
    "basic darkness energy": "Darkness",
    "basic dark energy": "Darkness",
    "basic metal energy": "Metal",
}

TRAINER_KIND_HINTS = {
    "rare candy": "item",
    "quick ball": "item",
    "great ball": "item",
    "nest ball": "item",
    "nesting ball": "item",
    "picnic basket": "item",
    "energy search": "item",
    "energy retrieval": "item",
    "energy switch": "item",
    "switch": "item",
    "nest ball": "item",
    "buddy-buddy poffin": "item",
    "maximum belt": "item",
    "bravery charm": "item",
    "beach court": "stadium",
    "moonlight stadium": "stadium",
    "arven": "supporter",
    "acerola": "supporter",
    "ultra ball": "item",
    "poké ball": "item",
    "poke ball": "item",
    "tool box": "item",
    "trekking shoes": "item",
    "lake acuity": "stadium",
    "hop": "supporter",
    "lillie": "supporter",
    "youngster": "supporter",
    "shauna": "supporter",
    "jacq": "supporter",
    "tulip": "supporter",
    "lillie's determination": "supporter",
    "boss's orders": "supporter",
    "crispin": "supporter",
    "surfer": "supporter",
    "iris's fighting spirit": "supporter",
    "iono": "supporter",
    "switch cart": "item",
    "irida": "supporter",
    "poké pad": "item",
    "poke pad": "item",
    "crushing hammer": "item",
    "night stretcher": "item",
    "unfair stamp": "item",
    "judge": "supporter",
    "rosa's encouragement": "supporter",
    "special red card": "item",
    "risky ruins": "stadium",
    "counter catcher": "item",
    "forest seal stone": "item",
    "professor turo's scenario": "supporter",
    "collapsed stadium": "stadium",
    "drayton": "supporter",
    "lacey": "supporter",
}

# Carpet-photo printings confirmed via attack OCR phrases / user correction.
PREFERRED_IDS = {
    "Dondozo": "sv04-055",  # Supplemental Swallow-Up / Hydro Splash 180 (Paradox Rift)
    "Orthworm": "sv04-138",  # Punch and Draw / Crunch-Time Rush
    "Flutter Mane": "sv05-078",  # Hex Hurl
    "Pikachu": "sm3-40",  # Set B original: Tail Whap / Thunder Shock. sm12-66 (Nuzzle) is B's second copy after the Tulip trade.
    "Raichu": "swsh12-050",  # Silver Tempest: Ambushing Spark 40 / Electric Ball 120 (not “Electro Ball”)
    "Baltoy": "swsh12.5-070",  # Fighting — Carbink Power Gem fuel under Family Cup
    "Tulip": "sv04-181",
    "Plusle": "sv04-060",
    "Crocalor": "sv04-024",
    "Salazzle": "swsh12.5-028",
    "Roselia": "swsh11-014",
    "Relicanth": "swsh11-101",
    "Carbink": "swsh11-108",
    "Hisuian Sliggoo": "swsh11-133",
    "Lickilicky": "swsh11-139",
    "Emolga": "sv10.5b-029",
    "Pichu": "hgss1-28",  # Playground / Sweet Sleeping Face
    "Smoochum": "hgss1-30",  # Energy Antics / Sweet Sleeping Face
    "Slumbering Forest": "sm11-207",

    "Spheal": "sv08-043",  # Powder Snow 10 + Asleep (Surging Sparks)
    "Sealeo": "sv08-044",  # Lunge Out 30 / Ice Ball 60
    "Walrein": "sv08-045",  # Frigid Fangs 60 / Megaton Fall 170
    "Gimmighoul": "sv04-087",  # Call for Family / Corkscrew Punch
    "Litwick": "swsh11-024",  # Kindling Panic — mill opponent deck
    "Oddish": "swsh12.5-001",
    "Clefairy": "swsh11-062",
    "Moonlight Stadium": "dp4-100",
    "Latias ex": "sv08-076",  # Surging Sparks Skyliner / Eon Blade 200
    "Clefable": "swsh2-75",
    "Clefable ex": "sv03-082",
    "Mega Clefable ex": "me03-031",
    "Mewtwo": "sv07-059",  # Stellar Crown Super Psy Bolt (not Mewtwo ex)
    "Mewtwo ex": "sv04-058",
    "Wo-Chien ex": "sv02-027",
    "Sprigatito": "sv01-013",  # Paldea Evolved Scratch / Leafage
    "Floragato": "sv01-014",  # Paldea Evolved art; engine keeps Slashing Claw 90
    "Jacq": "sv01-175",
    "Ledyba": "sv07-002",
    "Ledian": "sv07-003",
    "Misdreavus": "pl1-83",  # Platinum Take Back / Tackle — not Paldea Evolved Hypnoblast
    "Mismagius": "pl1-55",  # Platinum Upper Hand / Psybeam — not Astral Radiance Ominous Prose
    "Munkidori": "sv06-095",
    "Scatterbug": "sv08-005",
    "Drifloon": "swsh10-063",
    "Drifblim": "swsh10-064",
    "Iron Boulder": "sv07-071",
    "Dedenne": "swsh9-067",
    "Energy Switch": "swsh12.5-129",
    "Poké Ball": "swsh3.5-59",
    "Buddy-Buddy Poffin": "sv05-144",
    "Maximum Belt": "sv05-154",
    "Muscle Band": "xy1-121",
    "Energy Search": "sv01-172",
    # Astral Radiance 140. sv08-140 is Appletun.
    "Energy Loto": "swsh10-140",
    "Energy Retrieval": "sv01-171",
    "Trekking Shoes": "swsh12.5-145",
    "Switch": "sv01-194",
    "Beach Court": "sv01-167",
    "Hop": "swsh1-165",
    "Lillie": "sm5-125",
    "Tool Box": "swsh11-168",
    "Arven": "sv01-166",
    "Super Rod": "sv02-188",
    "Earthen Vessel": "sv04-163",
    # Shrouded Fable uncommon. sv01-084 is Ralts.
    "Colress's Tenacity": "sv06.5-057",
    # Brilliant Stars uncommon. sv04-163 is Earthen Vessel.
    "Double Turbo Energy": "swsh9-151",
    "Cornerstone Mask Ogerpon ex": "sv06-112",
    "Mr. Mime": "base2-6",
    "Nest Ball": "sv01-181",
    "Bravery Charm": "sv02-173",
    "Max Potion": "sm2-128",  # Guardians Rising: heal all, then discard Energy if you healed
    "Hero's Cape": "sv05-152",  # Temporal Forces ACE SPEC: +100 HP, immune to Special Conditions
    "Eco Arm": "xy7-71",  # Ancient Origins: shuffle 3 Pokémon Tools from discard into the deck
    "Survival Brace": "sv06-164",  # Twilight Masquerade ACE SPEC: full HP lethal attack leaves 10 HP
    "Dual Ball": "ex11-89",  # EX Delta Species: two coins, one Basic per heads
    "Luxury Ball": "dp7-86",  # Stormfront: one Pokémon, LV.X excluded, dead once one is discarded
    "Acerola": "sm3-112",
    "Double Colorless Energy": "sm1-136",
    "Twin Energy": "swsh2-174",  # Rebel Clash, two Colorless except on Pokémon V and Pokémon-GX
    "Spiky Energy": "sv09-159",  # Journey Together: Colorless, counters stack, no Tool clause
    "Dusclops": "swsh12.5-063",  # Fade to Black / Confused (Crown Zenith) — not Brilliant Stars
    "Spinarak": "swsh11-112",  # Darkness Poison Sting 10 (Lost Origin) — not Pokémon GO Grass
    "Bronzor": "swsh11-125",  # Spinning Attack 10, HP 70 (Lost Origin)
    "Metang": "swsh12.5-090",  # Bullet Punch 30+ flip 2 coins (Crown Zenith)
    "Seel": "swsh12.5-029",  # Headbutt 10 / Rain Splash 20 (Crown Zenith)
    "Corphish": "swsh12.5-033",  # Water Gun 10 / Crabhammer 50 (Crown Zenith)
    "Poliwhirl": "swsh11-031",  # Light Punch / Double Smash 50× (Lost Origin)
    "Phantump": "swsh11-016",  # Hook 10, pink/purple forest (Lost Origin) — not OF Branch Poke
    "Gloom": "swsh11-002",  # Absorb 30, Komiya circular flowers (Lost Origin) — not OF IR
    "Pumpkaboo": "sv04-077",  # Seed Bomb / Reckless Charge (Paradox Rift). Set A had this, not Flittle.
    "Flittle": "sv04-079",  # Keep for real Flittle photos; Carpet Set A uses Pumpkaboo.
    "Sudowoodo": "swsh11-094",  # Joust / Impound (Lost Origin)
    "Gible": "sv04-094",  # Bite 20, HP 70 Fighting (Paradox Rift) — not Forbidden Light / POP
    "Slugma": "swsh11-021",  # Draw In / Combustion 50 (Lost Origin)
    "Ferroseed": "sv04-127",  # Spike Sting 30 (Paradox Rift) — not White Flare
    "Electrike": "swsh11-054",  # Zap Kick / Thunder Fang (Lost Origin)
    "Wailmer": "swsh12.5-031",  # Nap / Water Gun 70 (Crown Zenith)
    "Aron": "swsh12.5-087",  # Ram / Slight Intrusion (Crown Zenith)
    "Starly": "sv01-148",  # Flap 20 (Paldea Evolved)
    "Staravia": "sv01-149",  # Wing Attack / Speed Dive
    "Staraptor": "sv01-150",  # Tailspin Away 60 / Power Blast 180
    "Gligar": "sv04-091",  # Toxic (Paradox Rift)
    "Surfer": "sv08-187",  # Regular Surging Sparks 187 — not 191 Enriching Energy
    "Iris's Fighting Spirit": "sv09-149",
    "Zapdos": "xy6-23",  # Roaring Skies Drill Peck / Raging Thunder 120
    "Team Rocket's Zapdos": "sv10-070",  # Destined Rivals Jamming Wing / Wicked Thunder
    "Wattrel": "sv01-077",  # Paldea Evolved Collect / Glide
    "Jolteon": "sv08.5-029",  # Prismatic Evolutions 110 HP Fighting Lightning
    "Shinx": "swsh12.5-039",  # Crown Zenith Rear Kick
    "Oranguru": "sv08-156",  # Surging Sparks Now You're in My Power / Smack
    "Tornadus": "sv07-120",  # Stellar Crown Knuckle Punch / Storm Barrier
    "Zekrom": "sv04-066",  # Paradox Rift Crushing Short / Raging Thunder — Hidden Fates has no art
    "Minun": "xy3-32",  # Furious Fists Negative Discard / Static Shock
    "Kecleon": "sv09-122",  # Journey Together Stealth Attack
    "Druddigon": "sv10.5w-071",  # White Flare Shred / Ambush — rsv10pt5-71 is not a TCGdex id
    "Zoroark": "sv10.5w-062",  # White Flare Mind Jack / Foul Play
    "Hisuian Voltorb": "swsh10-002",
    "Sandygast": "sv02-095",  # Paldea Evolved Mumble / Mud Shot
    "Skiddo": "sv01-011",  # Paldea Evolved Vine Whip / Smash Kick
    "Pawmi": "sv01-073",  # Paldea Evolved Jolt
    "Rotom": "swsh4.5-34",  # Shining Fates
    "Lechonk": "sv01-154",
    "Iono": "sv02-185",
    "Switch Cart": "sv02-178",
    "Hippopotas": "swsh7-084",  # Evolving Skies Hippopotas — not sv01-112 Riolu
    "Skwovet": "sv01-151",
    "Scream Tail": "sv04-086",
    "Gengar": "sv06-057",
    "Haunter": "sv06-056",
    "Gastly": "sv06-055",
    "Ultra Ball": "sv01-196",
    "Lake Acuity": "swsh11-160",  # Lost Origin 160/196 — not Astral Radiance 160 Beedrill V
    "Boomerang Energy": "sv06-166",
    "Telepathic Psychic Energy": "me03-088",
    "Telepathic Energy": "me03-088",
    "Dragapult ex": "sv06-130",
    "Dreepy": "sv06-128",
    "Drakloak": "sv06-129",
    "Fezandipiti ex": "sv06.5-038",
    "Budew": "sv08.5-004",
    "Lillie's Determination": "me01-119",
    "Lillie's Clefairy ex": "sv09-056",
    "Boss's Orders": "sv02-172",
    "Crispin": "sv07-133",
    "Drayton": "sv08-174",  # Surging Sparks — look at the top 7 for a Pokémon and a Trainer
    "Lacey": "sv07-139",
    "Poké Pad": "me02.5-198",
    "Crushing Hammer": "swsh12.5-125",
    "Night Stretcher": "sv06.5-061",
    "Unfair Stamp": "sv06-165",
    "Judge": "sv01-176",
    "Rosa's Encouragement": "me03-084",
    "Special Red Card": "me04-082",
    "Risky Ruins": "me01-127",
    "Dunsparce": "sv09-120",
    "Dudunsparce": "sv05-129",
    "Meowth ex": "me03-062",
    "Pidgey": "sv03-162",
    "Pidgeotto": "sv03-163",
    "Pidgeot ex": "sv03-164",
    "Rotom V": "swsh11-058",
    "Lumineon V": "swsh9-040",
    "Manaphy": "swsh9-041",
    "Counter Catcher": "sv04-160",
    "Forest Seal Stone": "swsh12-156",
    "Raikou V": "swsh9-48",  # Brilliant Stars Fleet-Footed / Lightning Streak
    "Draw Energy": "sm12-209",  # Cosmic Eclipse: attach from hand, draw a card
    "Professor Turo's Scenario": "sv04-171",
    "Penny": "sv01-183",
    "AZ": "xy4-91",
    "Cheren's Care": "swsh9-134",
    "Mr. Briney's Compassion": "ex3-87",
    # Triumphant 88/102. TCGdex hgss3-85 is Slowking Prime, not this Supporter.
    "Seeker": "hgss4-88",
    "Collapsed Stadium": "swsh9-137",
    "Ultra Ball": "sv04.5-091",
    "Rare Candy": "sv04.5-089",
    "Ivysaur": "sv03.5-002",  # Leech Seed / Vine Whip (151)
    "Tangela": "swsh12.5-004",  # Beat 10 / Vine Whip 60, Razz berries (Crown Zenith) — not TWM meadow
    "Aipom": "swsh11-144",  # Mischievous Tail / Scratch 10 (Lost Origin) — not Pokémon GO
    "Buneary": "xy2-84",  # Flashfire Bounce — evolves into FLF 85 Lopunny
    "Lopunny": "xy2-85",  # Flashfire Big Jump (return this Pokémon and attachments to hand)
    "Hoppip": "bw6-1",  # Dragons Exalted line into Jumpluff Leave It to the Wind
    "Skiploom": "bw6-2",
    "Jumpluff": "bw6-3",  # Dragons Exalted Leave It to the Wind
    "Galarian Meowth": "swsh12.5-084",  # Fasten Claws (Crown Zenith)
    # Rockruff is NOT pinned globally: Set A is Crown Zenith Invite Out, Set B is Lost Origin Double Draw.
}

# Extra household printings of the same name (search / scan / replace). PREFERRED_IDS is the default.
EXTRA_PRINT_IDS: dict[str, tuple[str, ...]] = {
    "Pikachu": ("sm3-40", "sm12-66"),
    "Rockruff": ("swsh12.5-073", "swsh11-109"),
    "Starly": ("sv01-148", "swsh9-117"),  # Flap 20 Paldea Evolved; Claw 30 Brilliant Stars 117/172
    "Staravia": ("sv01-149", "swsh9-118"),  # Speed Dive 80 HP; Brilliant Stars 90 HP Wing Attack
    "Oranguru": ("sv08-156", "sm1-113"),
    # Rebel Clash Prankish is the default; CLC 014 / TWM 079 share the printed name.
    "Clefable": ("swsh2-75", "clc-014", "sv06-079"),
    # Paldean Fates Mimed Games stays the default. Call of Legends is the mill wall.
    "Mime Jr.": ("sv04.5-031", "col1-47"),
    # Obsidian Flames Grasping Draw stays the default. HeartGold & SoulSilver is Doll's Eeeeeeek.
    "Cleffa": ("sv03-080", "hgss1-17"),
    # 30th Celebration Bouncy Circle stays the default. Cosmic Eclipse is Mill's Sleepy Voice.
    "Igglybuff": ("30th-120", "sm12-168"),
}

# Prints whose picture is not `{series}/{series}/{number}`.
# CLC 014 reprints Jungle Clefable (Mitsuhiro Arita, base2-1).
# EX Delta Species 89 lives under `ex/ex11`, not `ex11/ex11`.
PRINT_ART_URLS = {
    "clc-014": "https://assets.tcgdex.net/en/base/base2/1/low.webp",
    "ex11-89": "https://assets.tcgdex.net/en/ex/ex11/89/low.webp",
}

# Undaunted #85 on TCGdex is Slowking Prime. Seeker is Triumphant #88.
SLOWKING_PRIME_ART = "https://assets.tcgdex.net/en/hgss/hgss3/85"
SEEKER_ART = "https://assets.tcgdex.net/en/hgss/hgss4/88/low.webp"

# Saved ids whose TCGdex file is a different card, or no card.
# me6-83 404s; Delta Reign Colorful Whip is me06-083.
# rsv10pt5-71 is not an id; White Flare Shred / Ambush is sv10.5w-071.
# sv08-140 is Appletun; Astral Radiance Energy Loto is swsh10-140.
# swsh5-165 is Victini VMAX; Rebel Clash Scoop Up Net is swsh2-165.
WRONG_PRINT_IDS = {
    ("Kecleon", "me6-83"): "me06-083",
    ("Druddigon", "rsv10pt5-71"): "sv10.5w-071",
    ("Energy Loto", "sv08-140"): "swsh10-140",
    ("Scoop Up Net", "swsh5-165"): "swsh2-165",
}


def allowed_print_ids(name: str) -> set[str] | None:
    extra = EXTRA_PRINT_IDS.get(name)
    if extra:
        return set(extra)
    pinned = PREFERRED_IDS.get(name)
    return {pinned} if pinned else None


def _names_match(got: str, wanted: str) -> bool:
    return (got or "").strip().lower() == (wanted or "").strip().lower()

# When resolving by name, prefer candidates whose attacks/text match these phrases.
PRINT_PREFER = {
    "Dondozo": ["supplemental swallow", "hydro splash"],
    "Orthworm": ["crunch-time", "punch and draw"],
    "Flutter Mane": ["hex hurl", "midnight fluttering"],
    "Mewtwo": ["super psy bolt"],
    "Pikachu": ["thunder shock", "tail whap", "paralyze"],
    "Raichu": ["electric ball", "electro ball"],
    "Roselia": ["soothing scent"],
    "Salazzle": ["tail trickery", "super singe"],
    "Carbink": ["lucky find", "power gem"],
    "Baltoy": ["smack"],
    "Clefairy": ["wonder storm", "moon-watching"],
    "Clefable": ["prankish"],
    "Clefable ex": ["lunar zone"],
    "Mega Clefable ex": ["luminous wing", "shooting moons"],
    "Mewtwo ex": ["photon kinesis", "transfer charge"],
    "Wo-Chien ex": ["forest blast", "covetous ivy"],
    "Floragato": ["slashing claw"],
    "Sprigatito": ["leafage", "scratch"],
    "Cornerstone Mask Ogerpon ex": ["demolish", "cornerstone stance"],
    "Mr. Mime": ["invisible wall", "meditate"],
    "Buddy-Buddy Poffin": ["70 hp"],
    "Maximum Belt": ["50 more damage"],
    "Muscle Band": ["20 more damage"],
    "Beach Court": ["retreat"],
    "Arven": ["item", "tool"],
    "Bravery Charm": ["+50 hp"],
    "Tool Box": ["top 7", "pokemon tool"],
    "Acerola": ["damage counters"],
    "Relicanth": ["into the deep"],
    "Tornadus": ["knuckle punch", "storm barrier"],
    "Oranguru": ["now you're in my power", "smack"],
    "Plusle": ["plus damage"],
    "Emolga": ["static shock", "call for family"],
    "Spheal": ["powder snow"],
    "Sealeo": ["lunge out", "ice ball"],
    "Walrein": ["frigid fangs", "megaton fall"],
    "Gimmighoul": ["call for family", "corkscrew"],
    "Litwick": ["kindling panic", "discard the top"],
    "Hisuian Sliggoo": ["rigidify", "gentle slap"],
    "Dusclops": ["fade to black"],
    "Oddish": ["leaf boomerang"],
    "Lickilicky": ["tongue slap", "heavy impact"],
    "Spinarak": ["poison sting"],
    "Sudowoodo": ["joust", "impound"],
    "Gible": ["bite"],
    "Slugma": ["draw in", "combustion"],
    "Ferroseed": ["spike sting"],
    "Electrike": ["zap kick", "thunder fang"],
    "Team Rocket's Zapdos": ["jamming wing", "wicked thunder"],
    "Zekrom": ["crushing short", "raging thunder"],
    "Zoroark": ["foul play", "mind jack"],
    "Minun": ["negative discard", "static shock"],
    "Kecleon": ["stealth attack"],
    "Pawmi": ["jolt"],
    "Wailmer": ["nap", "water gun"],
    "Aron": ["slight intrusion", "ram"],
    "Ivysaur": ["leech seed", "vine whip"],
    "Tangela": ["beat", "vine whip"],
    "Aipom": ["mischievous tail", "scratch"],
    "Starly": ["flap"],
    "Staravia": ["wing attack", "speed dive"],
    "Staraptor": ["tailspin away", "power blast"],
    "Ledyba": ["headbutt bounce"],
    "Ledian": ["glittering star", "swift"],
    "Misdreavus": ["take back", "tackle"],
    "Mismagius": ["upper hand", "psybeam"],
    "Munkidori": ["adrena-brain", "mind bend"],
    "Scatterbug": ["call for family"],
    "Drifloon": ["triple spin"],
    "Drifblim": ["spooky balloon"],
    "Iron Boulder": ["adjusted horn"],
    "Dedenne": ["dede-flash"],
    "Gligar": ["toxic"],
    "Surfer": ["benched", "until you have 5"],
    "Lake Acuity": ["water", "fighting", "20 less"],
    "Hippopotas": ["mud shot", "tackle"],
    "Boomerang Energy": ["provides", "discarded by an effect"],
    "Telepathic Psychic Energy": ["provides psychic", "basic psychic pokemon"],
    "Galarian Meowth": ["fasten claws"],
    "Corphish": ["water gun", "crabhammer"],
    "Bronzor": ["spinning attack"],
    "Metang": ["bullet punch", "flip 2 coins"],
    "Seel": ["headbutt", "rain splash"],
    "Poliwhirl": ["light punch", "double smash"],
    "Phantump": ["hook"],
    "Gloom": ["absorb"],
    "Pumpkaboo": ["seed bomb", "reckless charge"],
    "Flittle": ["quick attack"],
    "Crocalor": ["rolling fireball"],
    "Tulip": ["psychic"],
    "Dragapult ex": ["phantom dive"],
    "Dreepy": ["petty grudge"],
    "Drakloak": ["recon directive"],
    "Fezandipiti ex": ["flip the script", "cruel arrow"],
    "Budew": ["itchy pollen"],
    "Lillie": ["until you have 6", "first turn"],
    "Lillie's Determination": ["exactly 6 prize"],
    "Lillie's Clefairy ex": ["fairy zone", "full moon rondo"],
    "Boss's Orders": ["switch in"],
    "Crispin": ["different types"],
    "Poké Pad": ["rule box"],
    "Crushing Hammer": ["flip a coin"],
    "Night Stretcher": ["discard pile"],
    "Unfair Stamp": ["knocked out during your opponent's last turn"],
    "Judge": ["draws 4"],
    "Rosa's Encouragement": ["more prize cards remaining"],
    "Special Red Card": ["3 or fewer prize"],
    "Risky Ruins": ["non-darkness"],
    "Dunsparce": ["trading places"],
    "Dudunsparce": ["run away draw"],
    "Meowth ex": ["last-ditch catch"],
    "Pidgey": ["gust"],
    "Pidgeotto": ["wing attack"],
    "Pidgeot ex": ["quick search"],
    "Rotom V": ["instant charge"],
    "Lumineon V": ["luminous sign"],
    "Manaphy": ["wave veil"],
    "Counter Catcher": ["more prize cards remaining"],
    "Forest Seal Stone": ["star alchemy"],
    "Raikou V": ["fleet-footed", "lightning streak"],
    "Draw Energy": ["draw a card"],
    "Professor Turo's Scenario": ["discard all attached"],
    "Penny": ["basic pokemon", "attached cards"],
    "AZ": ["discard all cards attached"],
    "Cheren's Care": ["colorless", "damage counters"],
    "Mr. Briney's Compassion": ["excluding pokemon-ex"],
    "Seeker": ["benched pokemon", "each player"],
    "Collapsed Stadium": ["4 benched"],
}


def _cache_path(kind: str, key: str) -> Path:
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", key)[:180]
    folder = CACHE_DIR / kind
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"{safe}.json"


def _get_json(url: str, cache_key: str) -> Any:
    path = _cache_path("http", cache_key)
    if path.exists():
        return json.loads(path.read_text())
    response = _CLIENT.get(url)
    response.raise_for_status()
    data = response.json()
    path.write_text(json.dumps(data))
    return data


def search_briefs(name: str) -> list[dict[str, Any]]:
    url = f"{TCGDEX_BASE}/cards?name={quote(name)}"
    data = _get_json(url, f"search-{name.lower()}")
    if isinstance(data, list):
        return data
    return data.get("data") or []


def fetch_full(card_id: str) -> dict[str, Any]:
    url = f"{TCGDEX_BASE}/cards/{quote(card_id)}"
    return _get_json(url, f"card-{card_id}")


def _image_url(raw: dict[str, Any]) -> str | None:
    image = raw.get("image")
    if not image:
        return None
    if image.endswith((".png", ".jpg", ".jpeg", ".webp")):
        return image
    return f"{image}/low.webp"


def _trainer_kind(name: str, stage: str, category: str, trainer_type: str | None = None) -> str | None:
    if category.lower() != "trainer":
        return None
    hinted = TRAINER_KIND_HINTS.get(name.lower())
    if hinted:
        return hinted
    for blob in (trainer_type or "", stage or ""):
        stage_l = blob.lower()
        if "support" in stage_l:
            return "supporter"
        if "stadium" in stage_l:
            return "stadium"
        if "item" in stage_l or "tool" in stage_l:
            return "item"
    return "item"


def normalize_card(raw: dict[str, Any]) -> Card:
    category = raw.get("category") or "Pokemon"
    name = raw.get("name") or "Unknown"
    types = list(raw.get("types") or [])
    energy_type = None
    if category.lower() == "energy":
        energy_type = ENERGY_NAME_TO_TYPE.get(name.lower())
        if not energy_type and types:
            energy_type = types[0]
        if not energy_type:
            for energy_name, etype in ENERGY_NAME_TO_TYPE.items():
                if etype.lower() in name.lower():
                    energy_type = etype
                    break
            energy_type = energy_type or "Colorless"
        types = types or [energy_type]
        category = "Energy"
        if (raw.get("energyType") or raw.get("energy_type") or "").lower() == "special":
            raw = {**raw, "stage": raw.get("stage") or "Special"}

    attacks = [parse_attack(a) for a in raw.get("attacks") or []]
    abilities = []
    for a in raw.get("abilities") or []:
        text = a.get("effect") or a.get("text") or ""
        abilities.append(
            Ability(
                name=a.get("name") or "Ability",
                text=text,
                effects=parse_ability_effects(text),
            )
        )
    set_info = raw.get("set") or {}
    trainer_type = raw.get("trainerType") or raw.get("trainer_type")
    stage = raw.get("stage") or ""
    trainer_kind = _trainer_kind(name, stage, category, trainer_type)
    if category.lower() == "trainer" and not stage:
        stage = (trainer_kind or "item").title()

    evolves = raw.get("evolveFrom") or raw.get("evolvesFrom") or raw.get("evolves_from")
    return Card(
        catalog_id=str(raw.get("id") or name),
        name=name,
        category=category,
        stage=stage,
        types=types,
        hp=int(raw.get("hp") or 0),
        attacks=attacks,
        abilities=abilities,
        weaknesses=list(raw.get("weaknesses") or []),
        resistances=list(raw.get("resistances") or []),
        retreat=int(raw.get("retreat") or 0),
        evolves_from=evolves,
        trainer_kind=trainer_kind,
        energy_type=energy_type,
        image=_image_url(raw),
        set_name=set_info.get("name") if isinstance(set_info, dict) else None,
        text=raw.get("effect") or raw.get("description") or "",
        dex_id=(raw.get("dexId") or [None])[0] if isinstance(raw.get("dexId"), list) else raw.get("dexId"),
    )


def _norm_alnum(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def _score_candidate(brief: dict[str, Any], name: str, prefer: list[str]) -> float:
    score = 0.0
    cid = str(brief.get("id") or "")
    cname = brief.get("name") or ""
    if cname.lower() == name.lower():
        score += 50
    elif name.lower() in cname.lower():
        score += 10
    else:
        score -= 20
    if "tcgp" in cid or (cid[:1] in {"A", "B"} and "-" in cid):
        score -= 25
    if any(cid.startswith(prefix) for prefix in ("sv", "swsh")):
        score += 10
    elif any(cid.startswith(prefix) for prefix in ("sm", "xy")):
        score += 4
    if prefer:
        blob = json.dumps(brief).lower()
        score += 5 * sum(1 for p in prefer if p.lower() in blob)
    return score


def _score_print(
    card: Card,
    prefer: list[str],
    ocr_text: str,
    preferred_id: str | None,
    art: float = 0.0,
    best_art: float = 0.0,
    crop_yellow: float = 0.0,
    wanted_name: str = "",
) -> float:
    """Rank a fully fetched printing. Coverage beats first-match on a shared attack name."""
    if wanted_name and not _names_match(card.name, wanted_name):
        return -100.0
    blob = json.dumps(card.to_dict()).lower()
    attack_blob = " ".join(f"{a.name} {a.damage} {a.text}" for a in card.attacks).lower()
    ocr = _norm_alnum(ocr_text)
    ocr_compact = ocr.replace(" ", "")
    score = 0.0
    pin_ok = True
    if best_art >= 0.28 and art + 0.04 < best_art:
        pin_ok = False
    if preferred_id and card.catalog_id == preferred_id and pin_ok:
        score += 40
    cid = card.catalog_id
    if cid.startswith(("A", "B")) or "tcgp" in cid.lower():
        score -= 30
    elif cid.startswith(("sv", "swsh")):
        score += 4
    prefix = cid.split("-")[0].lower()
    if (art > 0 or best_art > 0) and prefix.startswith(
        ("pop", "ex", "ecard", "neo", "base", "dp", "col", "pl", "hgss", "bw", "lc")
    ):
        # Carpet photos are SWSH/SV-era paper; vintage color collisions (POP Gible) lose.
        score -= 28
    if crop_yellow >= 0.70:
        # Visible yellow English frame → SWSH/SM, not SV silver (TWM Tangela vs CZ).
        if prefix.startswith("sv"):
            score -= 18
        elif prefix.startswith(("swsh", "sm")):
            score += 10
    hits = 0
    for phrase in prefer:
        pl = phrase.lower().strip()
        if not pl:
            continue
        if pl in attack_blob:
            hits += 1
            score += 12
        elif pl in blob:
            hits += 1
            score += 5
    if prefer:
        score += 18 * (hits / len(prefer))
    if ocr:
        for attack in card.attacks:
            an = _norm_alnum(attack.name)
            if len(an) < 5:
                continue
            if an in ocr:
                score += 20
            elif an.replace(" ", "") in ocr_compact:
                score += 16
    if art > 0:
        score += 70 * art
    return score


def _load_catalog_image(url: str | None):
    if not url:
        return None
    try:
        from PIL import Image
    except Exception:
        return None
    folder = CACHE_DIR / "img"
    folder.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", url)[:180]
    path = folder / safe
    try:
        if path.exists() and path.stat().st_size > 200:
            return Image.open(path).convert("RGB")
        response = _CLIENT.get(url)
        response.raise_for_status()
        path.write_bytes(response.content)
        return Image.open(path).convert("RGB")
    except Exception:
        return None


def resolve_name(name: str, prefer: list[str] | None = None, ocr_text: str | None = None, crop_image=None) -> Card:
    name = name.strip()
    energy = ENERGY_NAME_TO_TYPE.get(name.lower())
    if energy and name.lower() not in {"boomerang energy", "double colorless energy"}:
        return energy_card(energy)

    prefer = list(prefer or []) or list(PRINT_PREFER.get(name) or [])
    preferred_id = PREFERRED_IDS.get(name)

    try:
        briefs = search_briefs(name)
    except Exception:
        briefs = []
    exact = [b for b in briefs if (b.get("name") or "").lower() == name.lower()]
    pool = exact or briefs
    ranked = sorted(pool, key=lambda b: _score_candidate(b, name, prefer), reverse=True)

    candidates: list[Card] = []
    seen: set[str] = set()

    def _add(card_id: str | None) -> None:
        if not card_id or card_id in seen:
            return
        seen.add(card_id)
        try:
            card = normalize_card(fetch_full(card_id))
        except Exception:
            return
        if not _names_match(card.name, name):
            return
        candidates.append(card)

    _add(preferred_id)
    for extra_id in EXTRA_PRINT_IDS.get(name) or ():
        _add(extra_id)
    for brief in ranked[:16]:
        _add(brief.get("id"))
    for brief in exact:
        cid = str(brief.get("id") or "")
        if cid.startswith(("sv", "swsh", "sm")):
            _add(cid)

    if not candidates:
        seed = lookup_seed_card(name)
        if seed:
            return seed
        return fallback_card(name)

    art_scores: dict[str, float] = {}
    crop_yellow = 0.0
    if crop_image is not None:
        from app.recognition.images import art_similarity, frame_yellow_frac

        crop_yellow = frame_yellow_frac(crop_image)
        for card in candidates:
            img = _load_catalog_image(card.image)
            if img is not None:
                art_scores[card.catalog_id] = art_similarity(crop_image, img)
    best_art = max(art_scores.values(), default=0.0)

    def _key(card: Card) -> float:
        return _score_print(
            card,
            prefer,
            ocr_text or "",
            preferred_id,
            art_scores.get(card.catalog_id, 0.0),
            best_art,
            crop_yellow,
            wanted_name=name,
        )

    best = max(candidates, key=_key)
    if prefer and _key(best) <= 0:
        if preferred_id:
            _add(preferred_id)
            pinned = next((c for c in candidates if c.catalog_id == preferred_id), None)
            if pinned:
                return pinned
    return best


# Crown Zenith basic energy — one print per type, with TCGDex art.
ENERGY_PRINTS = {
    "Grass": "swsh12.5-152",
    "Fire": "swsh12.5-153",
    "Water": "swsh12.5-154",
    "Lightning": "swsh12.5-155",
    "Psychic": "swsh12.5-156",
    "Fighting": "swsh12.5-157",
    "Darkness": "swsh12.5-158",
    "Metal": "swsh12.5-159",
}

# Keep fallback attack text, overlay this catalog art (wrong print would break Set S OHKO).
ART_ONLY_IDS = {
    "Floragato": "sv01-014",
}


def _looks_like_tcgdex_id(card_id: str) -> bool:
    if not card_id or not isinstance(card_id, str) or card_id.startswith("fallback"):
        return False
    if "-" not in card_id:
        return False
    series = card_id.split("-", 1)[0].lower()
    return series.startswith(("sv", "swsh", "sm", "xy", "me", "base", "pl", "dp", "30th"))


def _tcgdex_low(card_id: str) -> str:
    series, number = card_id.split("-", 1)
    if series.startswith("swsh"):
        folder = "swsh"
    elif series.startswith("sv"):
        folder = "sv"
    elif series.startswith("sm"):
        folder = "sm"
    elif series.startswith("me") or series.startswith("30th"):
        folder = "me"
    elif series.startswith("pl"):
        folder = "pl"
    elif series.startswith("dp"):
        folder = "dp"
    elif series.startswith("xy"):
        folder = "xy"
    else:
        folder = series
    return f"https://assets.tcgdex.net/en/{folder}/{series}/{number}/low.webp"


def _is_tcgdex_asset_url(url: str) -> bool:
    return "assets.tcgdex.net/" in url


def _seeker_shows_slowking(name: str, cid: str, image: str) -> bool:
    """Saved C60 copies pinned Seeker to TCGdex hgss3-85, which is Slowking Prime."""
    if name != "Seeker":
        return False
    if SLOWKING_PRIME_ART in image:
        return True
    return cid == "hgss3-85" and (not image or _is_tcgdex_asset_url(image))


def fill_missing_card_image(card: dict[str, Any]) -> dict[str, Any]:
    """Fill missing TCGDex art, and rewrite stale TCGDex asset URLs for the same print."""
    cid = str(card.get("catalog_id") or card.get("id") or "").strip()
    name = str(card.get("name") or "").strip()
    image = str(card.get("image") or "").strip()
    if _seeker_shows_slowking(name, cid, image):
        patched = dict(card)
        patched["catalog_id"] = PREFERRED_IDS["Seeker"]
        patched["image"] = SEEKER_ART
        return patched
    fixed = WRONG_PRINT_IDS.get((name, cid))
    if fixed and _looks_like_tcgdex_id(fixed):
        patched = dict(card)
        patched["catalog_id"] = fixed
        patched["image"] = _tcgdex_low(fixed)
        return patched
    pinned = PRINT_ART_URLS.get(cid)
    if pinned:
        if not image or (_is_tcgdex_asset_url(image) and image != pinned):
            patched = dict(card)
            patched["image"] = pinned
            return patched
        return card
    if _looks_like_tcgdex_id(cid):
        want = _tcgdex_low(cid)
        if not image or (_is_tcgdex_asset_url(image) and image != want):
            patched = dict(card)
            patched["image"] = want
            return patched
        return card
    if image:
        return card
    if cid and "-" in cid:
        return card
    pin = PREFERRED_IDS.get(name) or ""
    if not _looks_like_tcgdex_id(pin):
        return card
    patched = dict(card)
    patched["image"] = _tcgdex_low(pin)
    return patched


def fill_missing_card_images(cards: list[dict] | None) -> list[dict]:
    return [fill_missing_card_image(card) for card in (cards or [])]


def energy_card(energy_type: str) -> Card:
    print_id = ENERGY_PRINTS.get(energy_type)
    return Card(
        catalog_id=print_id or f"energy-{energy_type.lower()}",
        name=f"{energy_type} Energy",
        category="Energy",
        stage="Basic",
        types=[energy_type],
        energy_type=energy_type,
        image=_tcgdex_low(print_id) if print_id else None,
        set_name="Crown Zenith" if print_id else None,
        retreat=0,
    )


def lookup_seed_card(name: str = "", catalog_id: str = "") -> Card | None:
    """Household prints from seed_data — used when TCGDex is down or skipped."""
    try:
        from app.seed_data import FALLBACK_BY_NAME
    except Exception:
        return None
    cid = str(catalog_id or "").strip()
    if cid:
        for card in FALLBACK_BY_NAME.values():
            if (card.catalog_id or "") == cid:
                return Card.from_dict(card.to_dict())
    raw = FALLBACK_BY_NAME.get(_fold_name(name)) or FALLBACK_BY_NAME.get(str(name or "").lower())
    if raw:
        return Card.from_dict(raw.to_dict())
    return None


def fallback_card(name: str) -> Card:
    seed = lookup_seed_card(name)
    if seed:
        return seed
    lower = name.lower()
    if lower in TRAINER_KIND_HINTS:
        kind = TRAINER_KIND_HINTS[lower]
        return Card(
            catalog_id=f"fallback-{lower.replace(' ', '-')}",
            name=name,
            category="Trainer",
            stage=kind.title(),
            trainer_kind=kind,
            text=f"Family-rules approximation of {name}.",
        )
    if "energy" in lower:
        etype = ENERGY_NAME_TO_TYPE.get(lower, "Colorless")
        return energy_card(etype)
    return Card(
        catalog_id=f"fallback-{lower.replace(' ', '-')}",
        name=name,
        category="Pokemon",
        stage="Basic",
        types=["Colorless"],
        hp=70,
        attacks=[parse_attack({"name": "Tackle", "cost": ["Colorless"], "damage": 20})],
        retreat=1,
    )


def resolve_many(names: list[str], prefer_map: dict[str, list[str]] | None = None) -> list[Card]:
    prefer_map = prefer_map or {}
    return [resolve_name(n, prefer_map.get(n)) for n in names]


@lru_cache(maxsize=1)
def popular_names() -> list[str]:
    path = CACHE_DIR / "popular_names.json"
    if path.exists():
        return json.loads(path.read_text())
    return []


def _fold_name(text: str) -> str:
    return unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii").lower().strip()


def _pretty_catalog_name(raw: str) -> str:
    if raw[:1].isupper():
        return raw
    return " ".join(part.capitalize() for part in raw.replace("_", " ").split())


@lru_cache(maxsize=1)
def _local_name_catalog() -> tuple[tuple[str, str, str], ...]:
    rows: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str]] = set()

    def add(name: str, cid: str = "") -> None:
        fold = _fold_name(name)
        key = (fold, cid or "")
        if not fold or key in seen:
            return
        if not cid and any(_fold_name(existing) == fold and existing_cid for existing_cid, existing, _img in rows):
            return
        seen.add(key)
        image = PRINT_ART_URLS.get(cid) or ""
        if not image and _looks_like_tcgdex_id(cid):
            try:
                image = _tcgdex_low(cid)
            except Exception:
                image = ""
        rows.append((cid, name.strip(), image))

    for name, cid in PREFERRED_IDS.items():
        add(name, cid)
        for extra in EXTRA_PRINT_IDS.get(name) or ():
            add(name, extra)
    for name, extras in EXTRA_PRINT_IDS.items():
        for extra in extras:
            add(name, extra)
    for name in PRINT_PREFER:
        add(name, PREFERRED_IDS.get(name, ""))
    for raw in ENERGY_NAME_TO_TYPE:
        if raw.startswith("basic "):
            continue
        add(_pretty_catalog_name(raw))
    for raw in TRAINER_KIND_HINTS:
        add(_pretty_catalog_name(raw), PREFERRED_IDS.get(_pretty_catalog_name(raw), ""))
    for name in popular_names():
        add(name, PREFERRED_IDS.get(name, ""))
    try:
        from app.seed_data import (
            SET_A_NAMES,
            SET_B_NAMES,
            SET_C_NAMES,
            SET_D_NAMES,
            SET_E_NAMES,
            SET_F_NAMES,
            SET_S_NAMES,
            SET_T_NAMES,
            SET_SPARE_NAMES,
        )

        for group in (
            SET_A_NAMES,
            SET_B_NAMES,
            SET_C_NAMES,
            SET_D_NAMES,
            SET_E_NAMES,
            SET_F_NAMES,
            SET_S_NAMES,
            SET_T_NAMES,
            SET_SPARE_NAMES,
        ):
            for name in group:
                add(name, PREFERRED_IDS.get(name, ""))
        from app.seed_data import FALLBACK_BY_NAME

        for card in FALLBACK_BY_NAME.values():
            cid = card.catalog_id or ""
            if not _looks_like_tcgdex_id(cid):
                cid = PREFERRED_IDS.get(card.name, "")
            add(card.name, cid)
    except Exception:
        pass
    return tuple(rows)


_COLLECTOR_RE = re.compile(r"\b(\d{1,3})\s*/\s*(\d{2,3})\b")
_HP_RE = re.compile(r"\b(\d{2,3})\s*hp\b", re.I)
_CATALOG_TOKEN_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9.]*-\d+[A-Za-z0-9]*)\b")
# Pikachu-class names have 100+ English printings. Cap after ranking exact names,
# never by raw TCGDex list order (oldest ids first — drops Silver Tempest Raichu).
_PRINTING_HIT_CAP = 250
_NAME_STAGE_SUFFIXES = {"ex", "v", "vmax", "vstar", "gx", "tag team"}


def _local_id_from_catalog_id(cid: str) -> str:
    if not cid or "-" not in str(cid):
        return ""
    return str(cid).split("-", 1)[1]


def _norm_local_id(value: str) -> str:
    text = str(value or "").strip()
    if text.isdigit():
        return str(int(text))
    return text.lower()


def _local_ids_equal(left: str, right: str) -> bool:
    a, b = _norm_local_id(left), _norm_local_id(right)
    return bool(a) and a == b


def _hit_local_id(hit: dict[str, Any]) -> str:
    return str(hit.get("local_id") or hit.get("localId") or _local_id_from_catalog_id(str(hit.get("id") or "")))


def _set_size_from_brief(brief: dict[str, Any]) -> str:
    set_info = brief.get("set") if isinstance(brief, dict) else None
    if not isinstance(set_info, dict):
        return ""
    counts = set_info.get("cardCount") if isinstance(set_info.get("cardCount"), dict) else {}
    for key in ("official", "total", "printed"):
        raw = counts.get(key)
        if raw:
            return str(raw)
    return ""


def _hit_code(local_id: str, set_size: str = "") -> str:
    if local_id and set_size:
        return f"{local_id}/{set_size}"
    return local_id or ""


def _leftover_is_name_suffix(leftover: str) -> bool:
    fold = _fold_name(leftover)
    if not fold:
        return False
    first = fold.split()[0]
    return first in _NAME_STAGE_SUFFIXES or fold in _NAME_STAGE_SUFFIXES


def _looks_like_hp(value: str) -> bool:
    text = str(value or "").strip()
    if not text.isdigit():
        return False
    n = int(text)
    return 30 <= n <= 400 and n % 10 == 0


def _split_trailing_number(text: str) -> tuple[str, str]:
    rest = (text or "").strip()
    match = re.search(r"^(.*?)(?:\s+(\d{1,3}))$", rest)
    if not match or not match.group(1).strip():
        return rest, ""
    return match.group(1).strip(), match.group(2)


_SET_OFFICIAL_COUNTS: dict[str, str] | None = None


def _set_official_counts() -> dict[str, str]:
    global _SET_OFFICIAL_COUNTS
    if _SET_OFFICIAL_COUNTS:
        return _SET_OFFICIAL_COUNTS
    path = _cache_path("http", "sets-en")
    data: Any = []
    if path.exists():
        try:
            data = json.loads(path.read_text())
        except Exception:
            data = []
    if not data:
        try:
            response = _CLIENT.get(f"{TCGDEX_BASE}/sets")
            response.raise_for_status()
            data = response.json()
            path.write_text(json.dumps(data))
        except Exception:
            return {}
    if not isinstance(data, list):
        data = data.get("data") or []
    out: dict[str, str] = {}
    for row in data:
        sid = str(row.get("id") or "")
        counts = row.get("cardCount") if isinstance(row.get("cardCount"), dict) else {}
        official = counts.get("official") or counts.get("total")
        if sid and official:
            out[sid] = str(official)
    if out:
        _SET_OFFICIAL_COUNTS = out
    return out


def _hit_set_size(hit: dict[str, Any]) -> str:
    code = str(hit.get("code") or "")
    if "/" in code:
        return code.split("/", 1)[1]
    cid = str(hit.get("id") or "")
    set_id = cid.split("-", 1)[0] if "-" in cid else ""
    if not set_id:
        return ""
    counts = _SET_OFFICIAL_COUNTS
    if not counts:
        path = _cache_path("http", "sets-en")
        if not path.exists():
            return ""
        counts = _set_official_counts()
    return str(counts.get(set_id) or "")


def _hit_matches_set_size(hit: dict[str, Any], set_size: str) -> bool:
    if not set_size:
        return False
    got = _hit_set_size(hit)
    return bool(got) and str(got) == str(set_size)


def _parse_search_query(query: str) -> dict[str, str]:
    rest = (query or "").strip()
    catalog_id = ""
    local_id = ""
    set_size = ""
    hp = ""
    name = ""
    attack = ""

    cat = _CATALOG_TOKEN_RE.search(rest)
    if cat and _looks_like_tcgdex_id(cat.group(1)):
        catalog_id = cat.group(1)
        rest = f"{rest[: cat.start()]} {rest[cat.end() :]}".strip()

    col = _COLLECTOR_RE.search(rest)
    if col:
        local_id = col.group(1)
        set_size = col.group(2)
        rest = f"{rest[: col.start()]} {rest[col.end() :]}".strip()

    hp_m = _HP_RE.search(rest)
    if hp_m:
        hp = hp_m.group(1)
        rest = f"{rest[: hp_m.start()]} {rest[hp_m.end() :]}".strip()

    folded_rest = _fold_name(rest)
    best = ""
    for _cid, catalog_name, _image in _local_name_catalog():
        folded_name = _fold_name(catalog_name)
        if not folded_name:
            continue
        if folded_rest == folded_name or folded_rest.startswith(f"{folded_name} "):
            if len(folded_name) >= len(best):
                best = folded_name
                name = catalog_name
                leftover = folded_rest[len(folded_name) :].strip()
                if leftover.isdigit() and 1 <= len(leftover) <= 3 and not local_id:
                    local_id = leftover
                    attack = ""
                    # "Raichu 120" is HP 120, not collector #120. Keep collector too so
                    # "Starly 117" and "Raichu 50" still match local ids (OR'd remotely).
                    if not hp and _looks_like_hp(leftover):
                        hp = leftover
                elif _leftover_is_name_suffix(leftover):
                    name = rest
                    attack = ""
                else:
                    attack = re.sub(r"\s+\d{1,3}$", "", leftover).strip()
    if not best:
        name = rest
        if not local_id and re.fullmatch(r"\d{1,3}", rest.strip() or ""):
            local_id = rest.strip()
            name = ""
        elif not local_id:
            peeled, num = _split_trailing_number(name)
            if num:
                name = peeled
                local_id = num
                if not hp and _looks_like_hp(num):
                    hp = num

    return {
        "raw": (query or "").strip(),
        "name": name.strip(),
        "local_id": local_id,
        "set_size": set_size,
        "catalog_id": catalog_id,
        "hp": hp,
        "attack": attack,
    }


def _name_match_rank(name: str, query: str) -> int:
    n = _fold_name(name)
    q = _fold_name(query)
    if not q:
        return 9
    if n == q:
        return 0
    if n.startswith(q):
        return 1
    if f" {q}" in f" {n}":
        return 2
    if q in n:
        return 3
    return 9


def _brief_as_hit(brief: dict[str, Any]) -> dict[str, str]:
    name = (brief.get("name") or "").strip()
    cid = str(brief.get("id") or "")
    local_id = str(brief.get("localId") or brief.get("local_id") or _local_id_from_catalog_id(cid))
    set_size = _set_size_from_brief(brief)
    hp = str(brief.get("hp") or "").strip()
    hit = {
        "id": cid,
        "name": name,
        "image": _image_url(brief) or "",
        "local_id": local_id,
        "code": _hit_code(local_id, set_size),
    }
    if hp:
        hit["hp"] = hp
    return hit


def _catalog_row_hit(cid: str, name: str, image: str) -> dict[str, str]:
    local_id = _local_id_from_catalog_id(cid)
    return {"id": cid, "name": name, "image": image, "local_id": local_id, "code": local_id}


def _read_json_list(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text())
    except Exception:
        return []
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        inner = data.get("data") or []
        return inner if isinstance(inner, list) else []
    return []


def _search_cache_paths(params: list[tuple[str, str]]) -> list[Path]:
    """New param keys plus the pre-collector-search `search-{name}` files."""
    joined = "search-" + "&".join(f"{key}={value}" for key, value in params)
    paths = [_cache_path("http", joined)]
    seen = {paths[0]}
    if len(params) == 1 and params[0][0] == "name":
        raw = (params[0][1] or "").strip()
        for key in (f"search-{raw.lower()}", f"search-{raw}"):
            path = _cache_path("http", key)
            if path not in seen:
                paths.append(path)
                seen.add(path)
    return paths


def _hits_from_briefs(briefs: list[dict[str, Any]], limit: int) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for brief in briefs:
        name = (brief.get("name") or "").strip()
        cid = str(brief.get("id") or "")
        key = cid or f"name:{_fold_name(name)}"
        if not name or key in seen:
            continue
        seen.add(key)
        out.append(_brief_as_hit(brief))
        if len(out) >= limit:
            break
    return out


def _tcgdex_list_cards(params: list[tuple[str, str]]) -> list[dict[str, Any]]:
    exact_id = any(key == "localId" and str(value).startswith("eq:") for key, value in params)
    paginate = any(key == "localId" for key, _value in params) and not exact_id
    pages = 3 if paginate else 1
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for page in range(1, pages + 1):
        page_params = list(params)
        if paginate:
            page_params.extend(
                [("pagination:itemsPerPage", "100"), ("pagination:page", str(page))]
            )
        data: list[dict[str, Any]] = []
        cache_paths = _search_cache_paths(page_params)
        saw_cache = False
        for path in cache_paths:
            if not path.exists():
                continue
            saw_cache = True
            loaded = _read_json_list(path)
            if loaded:
                data = loaded
                break
        if not saw_cache:
            url = f"{TCGDEX_BASE}/cards?{urlencode(page_params)}"
            try:
                response = _SEARCH_CLIENT.get(url)
                response.raise_for_status()
                data = response.json()
                cache_paths[0].write_text(json.dumps(data))
            except Exception:
                break
        if not isinstance(data, list):
            data = (data.get("data") or []) if isinstance(data, dict) else []
        if not isinstance(data, list) or not data:
            break
        for brief in data:
            cid = str(brief.get("id") or "")
            key = cid or f"name:{_fold_name(str(brief.get('name') or ''))}"
            if key in seen:
                continue
            seen.add(key)
            rows.append(brief)
        if len(data) < 100:
            break
    return rows


def _remote_search_briefs(query: str, parsed: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """TCGDex lookup by name, HP, collector number, or catalog id.

    HP and collector number are fetched as separate queries (OR), never AND'd.
    """
    parsed = parsed or _parse_search_query(query)
    name = parsed["name"]
    local_id = parsed["local_id"]
    hp = parsed["hp"]

    briefs: list[dict[str, Any]] = []
    seen: set[str] = set()
    tried: set[tuple[tuple[str, str], ...]] = set()

    def _absorb(rows: list[dict[str, Any]], inject_hp: str = "") -> None:
        for brief in rows:
            cid = str(brief.get("id") or "")
            key = cid or f"name:{_fold_name(str(brief.get('name') or ''))}"
            if key in seen:
                continue
            seen.add(key)
            row = dict(brief)
            if inject_hp and not row.get("hp"):
                row["hp"] = inject_hp
            briefs.append(row)

    def _fetch(page_params: list[tuple[str, str]], inject_hp: str = "") -> None:
        key = tuple(page_params)
        if not page_params or key in tried:
            return
        tried.add(key)
        _absorb(_tcgdex_list_cards(page_params), inject_hp=inject_hp)

    # HP and collector number must not be AND'd — "Raichu 120" is HP 120, SIT 50/195.
    if name and hp:
        _fetch([("name", name), ("hp", f"eq:{hp}")], inject_hp=hp)
    if name and local_id:
        _fetch([("name", name), ("localId", f"eq:{local_id}")])
    elif local_id and not name:
        _fetch([("localId", f"eq:{local_id}")])
    if name:
        _fetch([("name", name)])
    if not briefs and name and local_id:
        _fetch([("name", name)])
        _fetch([("localId", f"eq:{local_id}")])
    raw_name = query.strip()
    if not briefs and raw_name and raw_name != name and not parsed["catalog_id"]:
        _fetch([("name", raw_name)])
    if not name and not local_id and not parsed["catalog_id"] and raw_name:
        _fetch([("name", raw_name)])

    if parsed["catalog_id"] and parsed["catalog_id"] not in seen:
        cid = parsed["catalog_id"]
        briefs.insert(
            0,
            {
                "id": cid,
                "name": parsed["name"] or cid,
                "localId": _local_id_from_catalog_id(cid),
                "image": PRINT_ART_URLS.get(cid) or (_tcgdex_low(cid) if _looks_like_tcgdex_id(cid) else ""),
            },
        )
    return briefs


def _merge_search_hits(
    local: list[dict[str, str]],
    remote: list[dict[str, str]],
    query: str,
    limit: int,
    parsed: dict[str, str] | None = None,
) -> list[dict[str, str]]:
    parsed = parsed or _parse_search_query(query)
    name_q = parsed["name"] or query
    merged: dict[str, dict[str, str]] = {}
    for hit in local + remote:
        name = hit.get("name") or ""
        cid = str(hit.get("id") or "").strip()
        key = f"id:{cid}" if cid else f"name:{_fold_name(name)}"
        if not _fold_name(name) and not cid:
            continue
        prev = merged.get(key)
        if not prev:
            merged[key] = hit
            continue
        richer_code = hit.get("code") or ""
        prev_code = prev.get("code") or ""
        code = richer_code if "/" in richer_code and "/" not in prev_code else prev_code or richer_code
        hp = hit.get("hp") or prev.get("hp") or ""
        if not prev.get("id") and hit.get("id"):
            merged[key] = {**prev, **hit, "code": code}
        elif not prev.get("image") and hit.get("image"):
            merged[key] = {**prev, "image": hit["image"], "id": hit.get("id") or prev.get("id"), "code": code}
        else:
            merged[key] = {
                **hit,
                **prev,
                "local_id": prev.get("local_id") or hit.get("local_id") or "",
                "code": code,
            }
        if hp:
            merged[key]["hp"] = hp
    ranked = sorted(
        merged.values(),
        key=lambda hit: (
            0 if parsed["catalog_id"] and (hit.get("id") or "") == parsed["catalog_id"] else 1,
            0 if parsed["set_size"] and _hit_matches_set_size(hit, parsed["set_size"]) else 1,
            0 if parsed["hp"] and str(hit.get("hp") or "") == parsed["hp"] else 1,
            0 if parsed["local_id"] and _local_ids_equal(_hit_local_id(hit), parsed["local_id"]) else 1,
            _name_match_rank(hit.get("name") or "", name_q) if name_q else 9,
            0 if (hit.get("id") or "") == (PREFERRED_IDS.get(hit.get("name") or "") or "") else 1,
            _fold_name(hit.get("name") or ""),
            hit.get("id") or "",
        ),
    )
    cap = _PRINTING_HIT_CAP
    exact = [hit for hit in ranked if name_q and _name_match_rank(hit.get("name") or "", name_q) == 0]
    number_hits = [
        hit for hit in ranked if parsed["local_id"] and _local_ids_equal(_hit_local_id(hit), parsed["local_id"])
    ]
    hp_hits = [hit for hit in ranked if parsed["hp"] and str(hit.get("hp") or "") == parsed["hp"]]

    def _keep_exact_then_related(pinned: list[dict[str, str]]) -> list[dict[str, str]]:
        rest = [hit for hit in ranked if hit not in pinned]
        extra = [hit for hit in rest if name_q and _name_match_rank(hit.get("name") or "", name_q) == 0]
        related = [hit for hit in rest if hit not in extra]
        return pinned[:cap] + extra[:cap] + related[:limit]

    if hp_hits:
        return _keep_exact_then_related(hp_hits)
    if number_hits:
        return _keep_exact_then_related(number_hits)
    if exact:
        others = [hit for hit in ranked if hit not in exact]
        extra = exact[:cap]
        # Keep every exact-name printing; only related names (Raichu ex, …) use `limit`.
        return extra[:8] + others[:limit] + extra[8:]
    return ranked[:limit]


def search_local(query: str, limit: int = 12, remote: bool = True) -> list[dict[str, str]]:
    q = query.strip()
    if len(q) < 2:
        return []
    parsed = _parse_search_query(q)
    name_q = parsed["name"] or (q if not parsed["local_id"] else "")
    local = []
    for cid, name, image in _local_name_catalog():
        name_hit = bool(name_q) and _name_match_rank(name, name_q) < 9
        number_hit = bool(parsed["local_id"]) and _local_ids_equal(_local_id_from_catalog_id(cid), parsed["local_id"])
        id_hit = bool(parsed["catalog_id"]) and cid == parsed["catalog_id"]
        if name_hit or number_hit or id_hit:
            local.append(_catalog_row_hit(cid, name, image))
    if parsed["catalog_id"] and not any(hit.get("id") == parsed["catalog_id"] for hit in local):
        cid = parsed["catalog_id"]
        image = _tcgdex_low(cid) if _looks_like_tcgdex_id(cid) else ""
        local.insert(0, _catalog_row_hit(cid, parsed["name"] or cid, image))
    local.sort(
        key=lambda hit: (
            0 if parsed["local_id"] and _local_ids_equal(_hit_local_id(hit), parsed["local_id"]) else 1,
            _name_match_rank(hit["name"], name_q) if name_q else 9,
            _fold_name(hit["name"]),
        )
    )
    local = local[: max(limit, 12, _PRINTING_HIT_CAP)]
    extra: list[dict[str, str]] = []
    if remote:
        extra = _hits_from_briefs(_remote_search_briefs(q), _PRINTING_HIT_CAP)
    merged = _merge_search_hits(local, extra, q, limit, parsed)
    if merged:
        return merged
    return [{"id": "", "name": q, "image": "", "local_id": parsed["local_id"], "code": _hit_code(parsed["local_id"], parsed["set_size"])}]


def pick_search_hit(typed: str, hits: list[dict[str, str]] | None) -> dict[str, str] | None:
    """What Add to set should resolve: numbered print, exact typed name, else the top hit."""
    q = (typed or "").strip()
    rows = [h for h in (hits or []) if (h.get("name") or "").strip()]
    parsed = _parse_search_query(q)
    if parsed["catalog_id"]:
        for hit in rows:
            if (hit.get("id") or "") == parsed["catalog_id"]:
                return hit
    if parsed["hp"]:
        hp_hits = [h for h in rows if str(h.get("hp") or "") == parsed["hp"]]
        if parsed["name"]:
            named_hp = [h for h in hp_hits if _name_match_rank(h.get("name") or "", parsed["name"]) <= 1]
            if named_hp:
                return named_hp[0]
        elif hp_hits:
            return hp_hits[0]
    if parsed["local_id"]:
        numbered = [h for h in rows if _local_ids_equal(_hit_local_id(h), parsed["local_id"])]
        if parsed["set_size"]:
            sized = [h for h in numbered if _hit_matches_set_size(h, parsed["set_size"])]
            if sized:
                numbered = sized
        if parsed["name"]:
            named = [h for h in numbered if _name_match_rank(h.get("name") or "", parsed["name"]) <= 1]
            if named:
                return named[0]
        elif numbered:
            return numbered[0]
    folded = _fold_name(parsed["name"] or q)
    if folded:
        matches = [h for h in rows if _fold_name(h.get("name") or "") == folded]
        if matches:
            pin = PREFERRED_IDS.get(matches[0].get("name") or "")
            for hit in matches:
                if pin and (hit.get("id") or "") == pin:
                    return hit
            return matches[0]
        if parsed["name"] and parsed["local_id"]:
            return {"id": "", "name": parsed["name"], "image": ""}
    if rows:
        return rows[0]
    if q:
        return {"id": "", "name": q, "image": ""}
    return None
