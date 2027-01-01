from __future__ import annotations

from app.engine.effects import parse_attack
from app.engine.models import Ability, Card

# Carpet Set A — 30 from the Aug 22 beige-carpet photo (not data/samples/set-a.jpg).
# Paldea Evolved Starly line + Twilight Masquerade Boomerang Energy. Ghosts / Clefairy / Trekking out.
# Two Psychic Energy complete the 30; the layout photo was counted as 28.
SET_A_NAMES = [
    "Lake Acuity",
    "Tulip",
    "Ultra Ball",
    "Energy Switch",
    "Poké Ball",
    "Flutter Mane",
    "Gligar",
    "Staraptor",
    "Orthworm",
    "Dondozo",
    "Carbink",
    "Oddish",
    "Staravia",
    "Bronzor",
    "Water Energy",
    "Psychic Energy",
    "Psychic Energy",
    "Baltoy",
    "Roselia",
    "Starly",
    "Metang",
    "Poliwhirl",
    "Rockruff",
    "Aipom",
    "Metal Energy",
    "Corphish",
    "Boomerang Energy",
    "Aron",
    "Ferroseed",
    "Galarian Meowth",
]

# Carpet Set B — 30 from the Aug 22 beige-carpet photo (not data/samples/set-b.jpg).
# Surging Sparks Spheal / Sealeo / Walrein + two Pikachu prints. Fire / Darkness / Gimmighoul out.
# 4 Lightning, 3 Grass, 2 Water. Trekking Shoes in. Gimmighoul sits in spare.
SET_B_NAMES = [
    "Trekking Shoes",
    "Plusle",
    "Emolga",
    "Pikachu",  # Cosmic Eclipse Nuzzle / Volt Tackle, received from Set A for Tulip
    "Electrike",
    "Pikachu",  # Burning Shadows Tail Whap / Thunder Shock
    "Lightning Energy",
    "Lightning Energy",
    "Lightning Energy",
    "Lightning Energy",
    "Energy Retrieval",
    "Gible",
    "Rockruff",
    "Sudowoodo",
    "Relicanth",
    "Energy Search",
    "Roselia",
    "Grass Energy",
    "Ivysaur",
    "Tangela",
    "Grass Energy",
    "Grass Energy",
    "Spheal",
    "Sealeo",
    "Walrein",
    "Water Energy",
    "Seel",
    "Wailmer",
    "Water Energy",
    "Corphish",
]

# Set C — Clefairy / Mewtwo vs Charm Ogerpon. 30: 4 Rebel Clash Clefable (name cap) + 4th Mega
# + Boss's Orders. No dedicated Energy; Rule B treats the line as Psychic. Clefable / Clefable ex /
# Mega Clefable ex are different names (4 each). TWM/CLC share the Clefable name. Maximum Belt is ACE SPEC.
# Tool Box tutors it from the top 7; Arven is the full-deck Tool + Item search.
# Moon-Watching Party is LOR 62 full-deck search. 2 Hop + 1 SM Lillie (UPR first-turn 8).
SET_C_NAMES = (
    ["Clefairy"] * 4
    + ["Mewtwo ex"] * 2
    + ["Clefable"] * 4
    + ["Clefable ex"] * 4
    + ["Mega Clefable ex"] * 4
    + ["Hop"] * 2
    + ["Lillie"]
    + ["Nest Ball"] * 2
    + ["Energy Search"] * 3
    + ["Maximum Belt"]
    + ["Tool Box"]
    + ["Arven"]
    + ["Boss's Orders"]
)

# Set C → Standard 60 (preset s60). Pokémon are not energy, so the 30-card
# Clefable pile is thinned and 14 Psychic Energy + 2 Telepathic Psychic Energy
# pay Party / Photon / Zone. Telepathic attaches from hand onto a Psychic
# Pokémon, then benches up to 2 Basic Psychic; Party cannot search it from the deck.
# Arven still tutors Maximum Belt; Tool Box (top 7) lost the 1-for-1 to a 14th Psychic.
# Keep LOR 62 Clefairy as the engine; add Switch so Party can fire from Active;
# Poffin benches 60 HP Clefairy; more Boss for a 6-prize race.
# 3 Battle Cage (both benches ignore opp counter placement; damage still taken)
# for -Jacq -Energy Retrieval -1 Iono: T60 51.3 -> 69.1, Hedrick 59.0 -> 64.6,
# UNL 82.8 -> 89.5, D60 holds 76.1. Rabsca 1-1 does nothing (+0-1, fragile 1-1);
# Shaymin blocks damage only, not Dive counters. See set-c60-bench-shield.md.
# Bounce-slot matrix (2026-09-22, seed 20260922, 3,000/cell): Penny, Turo,
# Briney, Seeker, AZ, and Cheren's Care in these five slots all lose to this
# list. The live 2/1/1/1 package, with Seeker's one-bench KO line, is T60 58.3 /
# D60 62.2 against this list's 68.8 / 75.8. See data/lab/set-c60-bounce-combo.md.
# The cards stay in the engine; they are not in the 60.
# Frozen cage 60 (2 Rebel Clash Prankish, 2 Mega, 0 Pad) for historical bakeoffs.
C60_CAGE_LOCK_NAMES = (
    ["Clefairy"] * 4
    + ["Mewtwo ex"] * 3
    + ["Clefable"] * 2
    + ["Clefable ex"] * 3
    + ["Mega Clefable ex"] * 2
    + ["Nest Ball"] * 4
    + ["Buddy-Buddy Poffin"] * 4
    + ["Ultra Ball"] * 2
    + ["Hop"] * 2
    + ["Lillie"] * 2
    + ["Lillie's Determination"] * 2
    + ["Arven"]
    + ["Boss's Orders"] * 3
    + ["Iono"]
    + ["Switch"] * 2
    + ["Energy Switch"] * 2
    + ["Night Stretcher"]
    + ["Maximum Belt"]
    + ["Battle Cage"] * 3
    + ["Telepathic Psychic Energy"] * 2
    + ["Psychic Energy"] * 14
)

# Live lock (2026-09-22, seed 20260922): 1 Rebel Clash Prankish + 1 CLC 014
# Metronome + 1 Poké Pad (ME02.5 198, no Rule Box), paid by cutting the second
# Prankish and the second Mega. Cut matrix wComp: mega 69.6, pad-only 69.3,
# 2-Prankish 68.5. See data/lab/set-c60-pad-clc-cuts.md.
# Seeker-for-Iono retest (2026-09-26, seed 20260926, 3,000) after scripting
# save-ex, full-bench reline, bench double Prankish, one-bench KO, and
# Shooting Moons fuel: wComp 68.9 vs this list's 68.5. Hedrick +2.0, G +3.2,
# D60 -2.2. One Clefable ex → Seeker, Iono kept: wComp 68.4, D60 +1.8,
# T60 -1.0, Hedrick -0.7. Not locked. See data/lab/set-c60-seeker-lines.md.
# Every distinct card → one Seeker (same seed, 3,000): Mega wComp 71.5
# (G 61.0), Ultra Ball 71.1, Metronome Clefable 70.8.
# Locked 2026-09-26: the one Mega Clefable ex becomes Seeker.
# See data/lab/set-c60-seeker-cuts.md.
# Locked 2026-09-28: one Ultra Ball becomes Great Encounters Moonlight Stadium
# (dp4-100, Psychic and Darkness Pokémon retreat for 0). wComp 72.7 vs 72.0
# on seed 20260926, 3,000 games. See data/lab/set-c60-moonlight-stadium.md.
# Locked 2026-09-28: the remaining Ultra Ball becomes the second copy.
# wComp 73.7 vs the one-stadium list's 72.7. See data/lab/set-c60-moonlight-second.md.
# Locked 2026-09-30: those two Moonlight Stadium become one Surging Sparks
# Latias ex and one Ultra Ball. Seed 20260926, 3,000 games: wComp 76.9,
# wAll 78.1. See data/lab/set-c60-latias-ex.md.
# Locked 2026-10-04: one Wondrous Patch (ME02 94) for one Boss's Orders.
# Seed 20261002, 1,000 games. Loss-weighted win rate 77.6% → 79.1%.
# The second swap (Clefable CLC, 79.3%) is not locked. CLC stays.
# See data/lab/set-c60-wondrous-patch.md.
# Locked 2026-10-11: one Rebel Clash Prankish Clefable becomes one Mega
# Clefable ex (me03-031). Seed 20261011, 1,000 games. Loss-weighted win rate
# 78.4% → 79.5%. Seeker stays so Shooting Moons can discard Energy returned
# from a loaded Bench Pokémon. Ultra Ball tied the old lock at 78.4% and
# is not taken. See data/lab/set-c60-mega-seeker.md.
SET_C60_NAMES = (
    ["Clefairy"] * 4
    + ["Mewtwo ex"] * 3
    + ["Clefable CLC"]
    + ["Clefable ex"] * 3
    + ["Seeker"]
    + ["Nest Ball"] * 4
    + ["Buddy-Buddy Poffin"] * 4
    + ["Latias ex"]
    + ["Ultra Ball"]
    + ["Hop"] * 2
    + ["Lillie"] * 2
    + ["Lillie's Determination"] * 2
    + ["Arven"]
    + ["Boss's Orders"] * 2
    + ["Iono"]
    + ["Switch"] * 2
    + ["Energy Switch"] * 2
    + ["Night Stretcher"]
    + ["Maximum Belt"]
    + ["Battle Cage"] * 3
    + ["Telepathic Psychic Energy"] * 2
    + ["Psychic Energy"] * 14
    + ["Poké Pad"]
    + ["Wondrous Patch"]
    + ["Mega Clefable ex"]
)


def c60_names_before_mega() -> list[str]:
    """The Patch lock: one Rebel Clash Prankish Clefable, zero Mega Clefable ex."""
    names = list(SET_C60_NAMES)
    if (
        names.count("Mega Clefable ex") != 1
        or names[-1] != "Mega Clefable ex"
        or names.count("Clefable") != 0
        or names.count("Clefable CLC") != 1
        or names.count("Seeker") != 1
    ):
        raise RuntimeError(
            "expected one trailing Mega Clefable ex, no Rebel Clash Clefable, "
            "one Clefable CLC, and one Seeker in SET_C60_NAMES, found "
            f"{names.count('Mega Clefable ex')} Mega, {names.count('Clefable')} Clefable, "
            f"{names.count('Clefable CLC')} CLC, {names.count('Seeker')} Seeker"
        )
    names = names[:-1]
    names.insert(names.index("Clefable CLC"), "Clefable")
    return names


def c60_names_before_patch() -> list[str]:
    """The Latias lock: three Boss's Orders, one CLC Metronome Clefable, no Patch."""
    names = c60_names_before_mega()
    boss = "Boss's Orders"
    if (
        names.count("Wondrous Patch") != 1
        or names.count(boss) != 2
        or names.count("Clefable CLC") != 1
        or names[-1] != "Wondrous Patch"
    ):
        raise RuntimeError(
            "expected one trailing Wondrous Patch, two Boss's Orders, and one "
            "Clefable CLC in SET_C60_NAMES, found "
            f"{names.count('Wondrous Patch')} Patch, {names.count(boss)} Boss, "
            f"{names.count('Clefable CLC')} CLC"
        )
    names = names[:-1]
    names.insert(names.index(boss), boss)
    return names


def c60_names_before_latias() -> list[str]:
    """The 60 after the second stadium lock: two Moonlight Stadium, no Ultra Ball."""
    names = c60_names_before_patch()
    if (
        names.count("Latias ex") != 1
        or names.count("Ultra Ball") != 1
        or names.count("Moonlight Stadium") != 0
    ):
        raise RuntimeError(
            "expected one Latias ex, one Ultra Ball, and no Moonlight Stadium "
            f"in SET_C60_NAMES, found {names.count('Latias ex')} Latias ex, "
            f"{names.count('Ultra Ball')} Ultra Ball, "
            f"{names.count('Moonlight Stadium')} Moonlight Stadium"
        )
    names[names.index("Latias ex")] = "Moonlight Stadium"
    names[names.index("Ultra Ball")] = "Moonlight Stadium"
    return names


def c60_names_before_second_moonlight() -> list[str]:
    """The 60 after the first stadium lock: one Ultra Ball, one Moonlight Stadium."""
    names = c60_names_before_latias()
    found = names.count("Moonlight Stadium")
    if found != 2 or names.count("Ultra Ball") != 0:
        raise RuntimeError(
            f"expected two Moonlight Stadium and no Ultra Ball before Latias ex, "
            f"found {found} stadium and {names.count('Ultra Ball')} Ultra Ball"
        )
    names[names.index("Moonlight Stadium")] = "Ultra Ball"
    return names


def c60_names_before_moonlight() -> list[str]:
    """The 60 measured before either Ultra Ball became Moonlight Stadium."""
    names = c60_names_before_second_moonlight()
    found = names.count("Moonlight Stadium")
    if found != 1:
        raise RuntimeError(f"expected one Moonlight Stadium before the second lock, found {found}")
    names[names.index("Moonlight Stadium")] = "Ultra Ball"
    if names.count("Ultra Ball") != 2 or names.count("Moonlight Stadium") != 0:
        raise RuntimeError("walking back both stadiums did not restore two Ultra Ball")
    return names


def c60_names_before_seeker() -> tuple[str, ...]:
    """The measured 60 before Mega Clefable ex became Seeker, same card order."""
    names = c60_names_before_moonlight()
    names[names.index("Seeker")] = "Mega Clefable ex"
    return tuple(names)


def c60_names_before_bounce() -> list[str]:
    """Cage-lock C60 (2 Prankish, 2 Mega, 0 Pad). Frozen for historical bakeoffs."""
    return list(C60_CAGE_LOCK_NAMES)

SET_D_NAMES = (  # 30: Fighting Energy 6 → 8
    ["Cornerstone Mask Ogerpon ex"] * 4
    + ["Fighting Energy"] * 8
    + ["Double Colorless Energy"] * 4
    + ["Energy Search"] * 4
    + ["Nest Ball"] * 4
    + ["Bravery Charm"] * 2
    + ["Acerola"] * 2
    + ["Switch"] * 2
)

# Set S — Grass hunter vs Charm Ogerpon. 30.
# Floragato Slashing Claw 90 + Maximum Belt 50 = 140, Grass Weakness ×2 = 280.
# Wo-Chien ex (Grass, no Ability, HP 230) is the Demolish sponge; Forest Blast 220
# also hits through Stance (×2 = 440). Paradox Rift Mewtwo is Lightning and cannot
# pay Photon in a Grass list.
SET_S_NAMES = (
    ["Sprigatito"] * 4
    + ["Floragato"] * 4
    + ["Wo-Chien ex"] * 3
    + ["Nest Ball"] * 4
    + ["Energy Search"] * 3
    + ["Switch"] * 3
    + ["Jacq"]
    + ["Maximum Belt"]
    + ["Tool Box"]
    + ["Arven"]
    + ["Hop"]
    + ["Tangela"] * 2
    + ["Grass Energy"] * 2
)

# Set D / S / T stretched to Standard 60 for s60 bakeoffs (Pokémon are not energy).
SET_D60_NAMES = (
    ["Cornerstone Mask Ogerpon ex"] * 4
    + ["Nest Ball"] * 4
    + ["Energy Search"] * 4
    + ["Ultra Ball"] * 4
    + ["Switch"] * 4
    + ["Bravery Charm"] * 4
    + ["Boss's Orders"] * 4
    + ["Iono"] * 4
    + ["Acerola"] * 2
    + ["Hop"] * 2
    + ["Lillie"] * 2
    + ["Night Stretcher"] * 2
    + ["Energy Retrieval"] * 2
    + ["Fighting Energy"] * 14
    + ["Double Colorless Energy"] * 4
)

SET_S60_NAMES = (
    ["Sprigatito"] * 4
    + ["Floragato"] * 4
    + ["Wo-Chien ex"] * 3
    + ["Tangela"] * 2
    + ["Nest Ball"] * 4
    + ["Energy Search"] * 4
    + ["Switch"] * 4
    + ["Ultra Ball"] * 4
    + ["Iono"] * 4
    + ["Boss's Orders"] * 2
    + ["Hop"] * 2
    + ["Night Stretcher"] * 2
    + ["Jacq"]
    + ["Maximum Belt"]
    + ["Tool Box"]
    + ["Arven"]
    + ["Grass Energy"] * 17
)

# Set T — official 30-card constructed (max 2 copies except basic Energy, 3 prizes).
# Compressed August 2026 Standard Dragapult ex (Phantom Dive) half-deck.
SET_T_NAMES = (
    ["Dreepy"] * 2
    + ["Drakloak"] * 2
    + ["Dragapult ex"] * 2
    + ["Fezandipiti ex"]
    + ["Budew"]
    + ["Lillie's Determination"] * 2
    + ["Boss's Orders"] * 2
    + ["Crispin"]
    + ["Ultra Ball"] * 2
    + ["Buddy-Buddy Poffin"] * 2
    + ["Poké Pad"] * 2
    + ["Crushing Hammer"] * 2
    + ["Night Stretcher"]
    + ["Rare Candy"]
    + ["Unfair Stamp"]
    + ["Judge"]
    + ["Psychic Energy"] * 2
    + ["Fire Energy"] * 2
    + ["Darkness Energy"]
)

SET_T60_NAMES = (
    ["Dreepy"] * 4
    + ["Drakloak"] * 3
    + ["Dragapult ex"] * 3
    + ["Fezandipiti ex"] * 2
    + ["Budew"] * 2
    + ["Buddy-Buddy Poffin"] * 4
    + ["Ultra Ball"] * 4
    + ["Rare Candy"] * 4
    + ["Lillie's Determination"] * 4
    + ["Boss's Orders"] * 4
    + ["Iono"] * 2
    + ["Judge"] * 2
    + ["Crispin"] * 2
    + ["Night Stretcher"] * 2
    + ["Poké Pad"] * 2
    + ["Crushing Hammer"] * 2
    + ["Nest Ball"]
    + ["Energy Search"]
    + ["Unfair Stamp"]
    + ["Fire Energy"] * 5
    + ["Psychic Energy"] * 4
    + ["Darkness Energy"] * 2
)

# Worlds 2026 Andrew Hedrick Dragapult (Limitless #28752). Printed 60.
SET_T_META_NAMES = (
    ["Dreepy"] * 4
    + ["Drakloak"] * 4
    + ["Dragapult ex"] * 3
    + ["Munkidori"] * 2
    + ["Budew"] * 2
    + ["Dunsparce"]
    + ["Dudunsparce"]
    + ["Meowth ex"]
    + ["Fezandipiti ex"]
    + ["Lillie's Determination"] * 4
    + ["Boss's Orders"] * 3
    + ["Crispin"] * 2
    + ["Rosa's Encouragement"]
    + ["Poké Pad"] * 4
    + ["Crushing Hammer"] * 4
    + ["Buddy-Buddy Poffin"] * 4
    + ["Night Stretcher"] * 3
    + ["Ultra Ball"] * 3
    + ["Unfair Stamp"]
    + ["Special Red Card"]
    + ["Risky Ruins"] * 2
    + ["Fire Energy"] * 3
    + ["Darkness Energy"] * 3
    + ["Psychic Energy"] * 3
)

# Unlimited Dragapult extras (Pidgeot / Rotom V / Counter Catcher package). Printed 60.
SET_T_UNL_NAMES = (
    ["Dreepy"] * 4
    + ["Drakloak"] * 2
    + ["Dragapult ex"] * 3
    + ["Pidgey"] * 2
    + ["Pidgeotto"]
    + ["Pidgeot ex"] * 2
    + ["Rotom V"]
    + ["Fezandipiti ex"]
    + ["Lumineon V"]
    + ["Manaphy"]
    + ["Arven"] * 4
    + ["Iono"] * 4
    + ["Boss's Orders"] * 2
    + ["Crispin"]
    + ["Nest Ball"] * 4
    + ["Buddy-Buddy Poffin"] * 4
    + ["Rare Candy"] * 4
    + ["Ultra Ball"] * 4
    + ["Counter Catcher"] * 2
    + ["Night Stretcher"]
    + ["Earthen Vessel"]
    + ["Switch"]
    + ["Forest Seal Stone"]
    + ["Super Rod"]
    + ["Professor Turo's Scenario"]
    + ["Collapsed Stadium"]
    + ["Fire Energy"] * 3
    + ["Psychic Energy"] * 3
)

# Set M Standard 60: Mew ex & Igglybuff Baby Box.
# Greedy Max Potion, seed 20260929, 1000 games.
# Decision score is the loss-weighted win rate. Weights are frozen from the
# 0-potion list: Hedrick 33.4%, C60 32.0%, T60 30.3%, D60 4.3%.
# Weighted 79.2% → 81.0% → 81.9% → 85.1% → 86.5%. Still rising at 4, the copy cap.
# Cuts, in order: Cleffa, Cleffa, Maximum Belt, Ultra Ball.
# One Hero's Cape on that list (ACE SPEC). Weights frozen from the 4-potion
# list: Hedrick 38.4%, C60 31.1%, T60 25.5%, D60 5.0%. Lock 86.3% → Budew 88.4%.
# Cut: one Budew (3 → 2).
# Bursting Balloon on that cape list, with Crushing Thorn in the weight.
# Seed 20260929, 1000 games. Weights frozen from the 0-balloon cape list:
# Thorns 38.4%, Hedrick 27.0%, T60 17.8%, C60 14.8%, D60 1.9%.
# Weighted 81.5% → 87.9% → 92.8%. The next cut (Switch, 91.7%) does not rise.
# Cuts: Budew, Budew (2 → 0). Two Bursting Balloon. Ultra Ball stays at 3.
# The four-foe 87.2% Ultra Ball cut omitted Iron Thorns.
# Spiky Energy on that balloon list. Seed 20260929, 1000 games.
# Weights frozen from the 0-spike list: Hedrick 44.0%, T60 28.1%, C60 19.7%, D60 4.2%, Thorns 4.0%.
# Weighted 86.6% → 88.4% → 89.1%. The next cut (Crushing Hammer, 88.8%) does not rise.
# Cuts: Switch, Boss's Orders (3 → 2). Two Spiky Energy. Each copy's counters stack.
# Penny on that two-Spiky list. Seed 20260929, 1000 games.
# Weights frozen from the 0-Penny list: Hedrick 50.0%, T60 28.4%, C60 13.2%, D60 5.1%, Thorns 3.2%.
# Weighted 87.0% → 88.2% → 88.3%. The next cut (Iono, 88.0%) does not rise.
# Cuts: Ultra Ball (3 → 2), Mew ex (4 → 3). Two Penny.
# One Mew ex in play on that Penny list. Seed 20260929, 1000 games.
# Weights frozen from the old board: Hedrick 50.5%, T60 27.6%, C60 14.3%, D60 4.9%, Thorns 2.7%.
# Weighted 86.9% → 87.1%. A second Mew ex stays in hand.
# One Budew on that board. Weights frozen from the one-Mew list:
# Hedrick 45.6%, T60 28.5%, C60 20.8%, D60 2.9%, Thorns 2.1%.
# Weighted 87.3% → 87.9%. Cut: Bravery Charm (4 → 3).
# Manaphy on that list once Mega Starmie is in the field. Seed 20261007, 1000 games.
# Weights frozen from the no-Manaphy list, including Kudo's Starmie (Limitless 29462):
# Starmie 41.8%, C60 23.4%, Hedrick 14.5%, T60 9.7%, Thorns 9.0%, D60 1.6%.
# Weighted 78.2% → 86.5%. Charm, Ultra Ball, and Research in that slot stay near 79–80%.
# Cut: Budew (1 → 0). One Manaphy.
# Rescue Carrier on that Manaphy list. Seed 20261007, 1000 games.
# Weights frozen from the 0-carrier list, including Kudo's Starmie:
# Starmie 30.9%, Hedrick 23.6%, C60 23.3%, T60 18.2%, Thorns 2.1%, D60 1.9%.
# Weighted 86.4% → 87.3% → 88.2%. The next copy (Boss's Orders, 88.17%) does not rise.
# Cuts: Boss's Orders (2 → 1), Max Potion (4 → 3). Two Rescue Carrier.
# Night Stretcher stays at 4. The printed sentence stops at 90 HP, so Mew ex stays in the discard.
# Eco Arm on that two Rescue Carrier list. Seed 20261007, 1000 games.
# Weights frozen from the 2-carrier list, including Kudo's Starmie:
# Starmie 29.8%, Hedrick 24.3%, C60 23.1%, T60 16.7%, D60 3.6%, Thorns 2.6%.
# Weighted 88.39%. The next copy (Boss's Orders, 87.93%) does not rise.
# Zero Eco Arm. Spiky Energy stays at 2.
# Rescue Carrier already returns the 30 HP babies that Bouncy Circle counts.
# Eco Arm only shuffles 3 Pokémon Tools into the deck, in about 6% of games.
# That recycle does not pay for the second Spiky Energy.
# Team Rocket's Petrel on the fresh-seed best of set-m-gust-search (four Sky Field, four Budew).
# Selection seed 20261007, holdout 20261015, 1000 games per foe.
# Weights frozen from that 0-Petrel list. The search kept four copies.
# Holdout 90.0% → 91.8% (+1.73 pp, 2.73 standard errors). One, two, and three stay under 2.
# Four against three is 1.29 standard errors. Cuts: Ultra Ball (2 → 1), Penny (2 → 0), Sky Field (4 → 3).
# Junk Arm on that four-Petrel list. Seed 20261007, holdout 20261015, 1000 games per foe.
# Weights frozen from the 0-Junk-Arm list: Hedrick 31.1%, Starmie 27.1%, T60 23.4%, C60 15.2%, D60 2.9%, Thorns 0.3%.
# Selection 90.64% → 91.89% (+1.25 pp, 1.93 standard errors). The next copy (Budew, 91.54%) does not rise.
# Holdout 91.10% → 91.22% (+0.12 pp, 0.19 standard errors). One copy is locked.
# Cut: Ultra Ball (1 → 0). One Junk Arm.
# Elekid on that list. Paradox Rift 59. Crackling Shot is an extreme finisher only.
# Search set-m-elekid. Selection seed 20261007, 1000 games per foe.
# Fresh seeds 20261105 (2000) and 20261112 (3000), pooled. Clean seed 20261029, 8000.
# Weights frozen from the 0-Elekid list:
# Hedrick 37.7%, Starmie 23.3%, T60 20.3%, C60 16.0%, D60 1.9%, Thorns 0.8%.
# One copy, cutting Manaphy, is +0.85 pp on the fresh seeds (+2.7 standard errors).
# That cut is not the lock. Starmie falls, and the same games scored with the new
# list's loss weights also prefer the list that still has Manaphy.
# Two copies, cutting Counter Catcher, do not separate from one (+1.4 standard errors).
# The lock is one Elekid for one Battle Cage (4 → 3). Manaphy stays. Counter Catcher stays.
# Colress on that Elekid list. Plasma Storm 118.
# Search set-m-colress. Selection seed 20261007, holdout 20261015, 1000 games per foe.
# The measured 60 was the pre-Elekid list: zero Elekid, four Battle Cage, three Crushing Hammer.
# The selection seed kept three copies. The first cut was Crushing Hammer
# (92.07% → 92.37%, +0.29 pp, 0.48 standard errors), then Sky Field, then Bravery Charm.
# Holdout of three against zero is +0.74 pp (1.26 standard errors). One copy on that
# holdout is -1.00 pp (-1.60 standard errors).
# The lock is one Colress for one Crushing Hammer (3 → 2). The list already wins about
# nine games in ten, so the per-game standard deviation barely moves. Sky Field,
# Bravery Charm, Elekid, Battle Cage, Manaphy, and Counter Catcher stay.
# Trainer lock: one Penny for one Crushing Hammer (2 → 1).
# Printed Penny: Put 1 of your Basic Pokémon and all attached cards into your hand.
# Team Rocket's Petrel stays at four.
# Sky Field, Budew, Junk Arm, Elekid, Battle Cage, Manaphy, Counter Catcher,
# and Colress stay.
SET_M60_NAMES = (
    ["Mew ex"] * 3
    + ["Mime Jr."] * 2
    + ["Igglybuff"] * 4
    + ["Budew"] * 4
    + ["Elekid"]
    + ["Manaphy"]
    + ["Buddy-Buddy Poffin"] * 4
    + ["Nest Ball"] * 4
    + ["Junk Arm"]
    + ["Night Stretcher"]
    + ["Rescue Carrier"] * 2
    + ["Battle Cage"] * 3
    + ["Sky Field"] * 3
    + ["Bravery Charm"] * 2
    + ["Bursting Balloon"]
    + ["Hero's Cape"]
    + ["Max Potion"] * 3
    + ["Arven"] * 4
    + ["Iono"] * 4
    + ["Professor's Research"] * 2
    + ["Team Rocket's Petrel"] * 4
    + ["Colress"]
    + ["Crushing Hammer"]
    + ["Penny"]
    + ["Counter Catcher"]
    + ["Spiky Energy"] * 2
)
SET_M_NAMES = SET_M60_NAMES
SET_MEW_BABY_60_NAMES = SET_M60_NAMES

# Riku Kudo, 19th Champions League Yokohama (Limitless 29462).
# Mega Starmie ex Jetting Blow: 1 Water, 120, and 50 damage to 1 Benched Pokémon.
SET_STARMIE60_NAMES = (
    ["Snorunt"] * 3
    + ["Mega Froslass ex"] * 2
    + ["Froslass"] * 2
    + ["Staryu"] * 2
    + ["Mega Starmie ex"] * 2
    + ["Dunsparce"] * 2
    + ["Dudunsparce ex"] * 2
    + ["Dudunsparce"]
    + ["Munkidori"] * 2
    + ["Budew"]
    + ["Yveltal"]
    + ["Meowth ex"]
    + ["Lillie's Clefairy ex"]
    + ["Lillie's Determination"] * 4
    + ["Hilda"] * 4
    + ["Boss's Orders"] * 3
    + ["Lucian"] * 2
    + ["Crispin"]
    + ["Buddy-Buddy Poffin"] * 4
    + ["Poké Pad"] * 4
    + ["Ultra Ball"] * 3
    + ["Night Stretcher"]
    + ["Gravity Mountain"]
    + ["Surfing Beach"]
    + ["Water Energy"] * 4
    + ["Prism Energy"] * 2
    + ["Legacy Energy"]
    + ["Bubbly Water Energy"]
    + ["Darkness Energy"]
    + ["Psychic Energy"]
)

# Chris Brewer Lucario Hariyama. Public 60 under his name on Limitless
# (Surge's TCG Vault). Baltimore Regional 2026 lists him on Lucario Hariyama
# without publishing counts. Mega Lucario ex MEG 77, Solrock/Lunatone draw,
# Hariyama gust. 16 Pokémon / 33 trainers / 11 Fighting Energy.
SET_L60_NAMES = (
    ["Riolu"] * 3
    + ["Mega Lucario ex"] * 3
    + ["Solrock"] * 3
    + ["Makuhita"] * 2
    + ["Hariyama"] * 2
    + ["Lunatone"] * 2
    + ["Meowth ex"]
    + ["Lillie's Determination"] * 4
    + ["Judge"] * 2
    + ["Boss's Orders"] * 2
    + ["Team Rocket's Petrel"]
    + ["Wally's Compassion"]
    + ["Fighting Gong"] * 4
    + ["Poké Pad"] * 4
    + ["Premium Power Pro"] * 4
    + ["Ultra Ball"] * 4
    + ["Unfair Stamp"]
    + ["Switch"]
    + ["Air Balloon"] * 2
    + ["Gravity Mountain"] * 3
    + ["Fighting Energy"] * 11
)

# Mill lock (2026-10-24, seed 20261023, 1000 games each seat, both seats).
# One Lillie's Poké Doll replaces the one Switch on the 2026-10-22 sleep wall.
# Weighted 37.867% → 38.774% (+0.907, difference ±0.405). Mean 54.065% → 54.777%.
# A second copy's best cut was Counter Catcher at 38.641% and was not kept.
# Buddy-Buddy Poffin was +0.090 on this sample. See data/lab/set-mill-lillie-long.md.
# Prior sleep wall (2026-10-22, seed 20261022, 250 games each seat, both seats):
# Sisters shell plus one Playground Pichu, one Call of Legends Mime Jr.,
# one Slumbering Forest, and one Switch. Cuts from that shell: Fighting Energy
# 2, Water Energy 1, Rescue Carrier 1. Undersea Tunnel is colorless.
# Field mean 53.4% vs the frozen Sisters 60 at 49.5% (+3.9). Weighted
# 32.9% → 37.0% (+4.1). Head to head 44.6%. See data/lab/set-mill-sleep.md.
# Neutralization Zone stays the one ACE SPEC. Against Phantom Dive, Starmie,
# and spread, the 30 HP cards stay in the deck.
# Rabsca 1-1 is outside this lock. On the C60 bakeoff (seed 20260911, 3000
# games) that line was 51.4–52.5% vs T60 against a 51.3% base, while one
# Battle Cage was 62.0%. Rellor is 50 HP until it evolves, so Dive's 6
# counters take it before Spherical Shield exists.
# Battle Cage is outside this lock. Its printed text stops bench counters
# and replaces whichever Stadium is in play, including Neutralization Zone.
# This 60 was not remeasured with that swap.
# Doll lock (2026-10-28). One Black Market replaces one Switch.
# Confirm seed 20261028, 200 games each seat: sisters-weighted 27.6% → 29.4%.
# See data/lab/set-doll-black-market.md and data/lab/set-doll-losses.md.
# The same day, two Cleffa are cut for one Arven and one Team Rocket's Petrel.
# Confirm seed 20261029, 200 games each seat. Arven: 29.5% → 31.2% (+1.7, gap SE 0.84).
# Petrel, on that list: 31.2% → 33.8% (+2.6, gap SE 0.86).
# Lillie's Poké Doll and Robo Substitute stay at four. See data/lab/set-doll-arven-petrel.md.
# The 1000-game holdout in data/lab/set-doll.json is the earlier two-Switch list.
# Item dolls are Trainers. A Pokémon search does not find them.
# Level Ball's sentence takes a Pokémon of at most the printed HP, so Shedinja qualifies.
# Sleepy Voice Igglybuff (Cosmic Eclipse 168). Seed 20261029, 400 games each seat.
# The coin replaces an attack only when the hit ignores effects on the Active.
# Three copies, each above that step's own baseline: Black Market 53.0% → 57.7%,
# Rescue Carrier 57.7% → 58.2%, Battle Cage 58.2% → 59.6%.
# The fourth confirm cut Smoochum and was 59.6% → 59.7% (gap 0.05, about 0.07 SE).
# That cut stayed out of the lock at the time. See data/lab/set-doll-igglybuff.md.
# Darkness Energy (2026-12-08). Seed 20261207, 400 games each seat, both seats.
# Weights are that one-Darkness lock's own losses. Copies run through 6.
# The path cuts Smoochum, one Crushing Hammer, the other Crushing Hammer, and Cleffa.
# From one Darkness through six: 39.59%, 43.75%, 44.18%, 45.34%, 46.49%, 46.39%.
# Count 5 is +6.89 points over the one-Darkness lock, 12.09 combined standard errors.
# Count 6 cuts one Slumbering Forest and is 0.10 points under count 5, so it stays out.
# Cleffa, Smoochum, and both Crushing Hammer leave. Darkness Energy is five.
# Energy Search (2026-12-09). Seed 20261209, 400 games each seat, both seats.
# Weights are this five-Darkness list's own losses. Nincada is Dragons Exalted Dig.
# Copies run through 2. Count 1 cuts one Slumbering Forest: 45.15% → 45.96%
# (+0.81 points, 1.43 combined standard errors).
# Count 2's best cut is one Snorlax Doll at 45.73%, 0.23 points under count 1,
# so the second Energy Search stays out. Slumbering Forest is one. Energy Search is one.
# See data/lab/set-doll-energy-search.md.
# Slumbering Forest (2026-12-11). Seed 20261210, 400 games each seat, both seats.
# Weights are this one-Forest lock's own losses. The engine refills with Iono when
# 5 or fewer cards remain in the deck and the hand is larger than the Prize draw,
# and a Puzzle of Time pair takes Forest back when the opponent's Stadium is up.
# Copies run through 4. Count 2 cuts one Darkness Energy: 43.73% → 44.62%
# (+0.89 points, 1.58 combined standard errors).
# Count 3 cuts Nincada at 44.41%. Count 4 cuts Energy Search at 43.80%.
# Both sit under count 2. Darkness Energy is four. Slumbering Forest is two.
# Putting the Darkness Energy back is not a 悖论提升. See data/lab/set-doll-forest.md.
# Gladion (2026-12-18). Seed 20261217, 400 games each seat, both seats.
# Weights are this zero-Gladion lock's own losses. One copy cuts one Igglybuff:
# 45.04% → 45.94% (+0.90 points, 1.58 combined standard errors).
# Putting that Igglybuff back drops the rate 0.82 points, so the cut is not a 悖论提升.
# It is the first finished cut that is not one, and copies 2–4 were not played.
# Battle Cage, Energy Search, Shedinja, Manaphy, and Slumbering Forest did not finish:
# each reverse vector pulled Set C into the 90% prefix, and Set C had no cell on that list.
# Igglybuff is two. Gladion is one. See data/lab/set-doll-gladion.md.
SET_DOLL_NAMES = (
    ["Igglybuff"] * 2
    + ["Gladion"]
    + ["Mime Jr."] * 2
    + ["Slumbering Forest"] * 2
    + ["Battle Cage"] * 3
    + ["Manaphy"]
    + ["Switch"]
    + ["Sableye"] * 2
    + ["Darkness Energy"] * 4
    + ["Energy Search"]
    + ["Puzzle of Time"] * 4
    + ["VS Seeker"] * 4
    + ["Team Rocket's Handiwork"] * 4
    + ["Rescue Carrier"] * 2
    + ["Robo Substitute Team Flare Gear"] * 4
    + ["Lillie's Poké Doll"] * 4
    + ["Snorlax Doll"] * 2
    + ["Cursed Shovel"] * 3
    + ["Life Dew"]
    + ["Nincada"]
    + ["Shedinja"]
    + ["Field Blower"]
    + ["Level Ball"] * 2
    + ["Buddy-Buddy Poffin"] * 2
    + ["Arven"]
    + ["Team Rocket's Petrel"]
    + ["Lillie's Determination"] * 4
)
# Mill lock (2026-10-27). Manaphy and HGSS Cleffa: seed 20261029, 400 games
# each seat. Weighted 38.729% → 41.719% (+2.990, difference ±0.654, 4.57 SE).
# See data/lab/set-mill-veil.md. The remaining Nest Ball was then replaced by a
# fourth Level Ball without another paired run. Level Ball finds Wugtrio.
# Poffin stays ×4 and benches Manaphy, then Cleffa.
# Sleepy Voice Igglybuff (Cosmic Eclipse 168). Seed 20261029, 400 games each
# seat. The highest row replaced Manaphy: 41.4% → 44.9% (+3.4, about 5.0 SE)
# and took Mega Starmie from 36.4% to 32.0%. This lock keeps Manaphy and
# replaces Boss's Orders: 41.4% → 44.6% (+3.1, gap SE 0.69, about 4.5 SE).
# Starmie on that cut is 36.4% → 40.8%. A second copy was not measured on
# the Boss's Orders list. See data/lab/set-mill-igglybuff.md.
# Hilda (2026-11-06). Seed 20261106, 400 games each seat, both seats.
# Greedy one-card swaps from that zero-Hilda 60. Every other card was the cut.
# The path is 43.4189%, 46.6368%, 47.7980%, 49.0443%, 50.0806%.
# Cuts are Manaphy, one Wally (3 → 2), one Counter Catcher (2 → 1), and one
# Ignition Energy (4 → 3). The search stopped at four because four is the cap.
# Step 1 is +3.22 points, 4.60 combined standard errors. Steps 2 to 4 each
# gain about 1.0 to 1.2 points, 1.45 to 1.74 combined standard errors, and
# each of those is the best of about twenty cuts. See data/lab/set-mill-hilda.md.
# On step 1, Double Turbo Energy is 46.5943% beside Manaphy at 46.6368%.
# The search kept Manaphy. That single cut takes Mega Starmie from 34.625%
# to 33.125% and Set M from 26.750% to 25.250%. The four-Hilda list is
# Mega Starmie 34.375% (−0.25) and Set M 32.250% (+5.50) against the
# zero-Hilda list.
# Lillie's Determination (2026-11-17). Seed 20261116, 400 games each seat,
# both seats. Weights are that zero-Determination 60's own losses. The path
# is 49.50%, 51.57%, 52.89%, 55.00%, 55.29%. Cuts on the path are one
# Ignition Energy (3 → 2), Pichu, Counter Catcher, and one Wugtrio (4 → 3).
# The first three steps are +2.08, +1.32, and +2.10 points, 2.02 to 3.20
# combined standard errors. The fourth step is +0.29 points, 0.44 combined
# standard errors, so Wugtrio stays at four. See data/lab/set-mill-determination.md.
# Playtest (2026-11-18). That three-copy list was easy to wipe, so Pichu
# returns and Lillie's Determination goes from three to two. Ignition Energy
# stays at two, Counter Catcher stays out, and Wugtrio stays at four.
# Cursed Shovel (2026-11-19). Seed 20261118, 400 games each seat, both seats.
# Weights are that zero-Shovel 60's own losses. One copy, cutting one
# Buddy-Buddy Poffin, is 52.47% against the start at 50.65% (+1.82 points,
# 2.74 combined standard errors). Copies 2 and 3 dip. Copy 4 prints the same
# 52.47% and leads the one-copy list by 0.0048 points, inside the gap
# standard error. The lock is that one copy. See data/lab/set-mill-shovel.md.
SET_MILL_NAMES = (
    ["Pichu"]
    + ["Mime Jr."]
    + ["Cleffa"]
    + ["Wiglett"] * 4
    + ["Wugtrio"] * 4
    + ["Victini"]
    + ["Slumbering Forest"]
    + ["Neutralization Zone"]
    + ["Cursed Shovel"]
    + ["Buddy-Buddy Poffin"] * 3
    + ["Level Ball"] * 4
    + ["Rescue Carrier"] * 3
    + ["Lillie's Poké Doll"]
    + ["Crushing Hammer"] * 4
    + ["Miss Fortune Sisters"] * 2
    + ["Wally"] * 2
    + ["Igglybuff"]
    + ["Team Rocket's Handiwork"] * 2
    + ["Colress's Tenacity"] * 4
    + ["Double Turbo Energy"] * 4
    + ["Water Energy"] * 3
    + ["Ignition Energy"] * 2
    + ["Reversal Energy"] * 4
    + ["Hilda"] * 4
    + ["Lillie's Determination"] * 2
)

# Celebi ◇ Time Distortion + Lost Origin Chandelure. Lampent is Plasma Storm
# Freefloating. Mountain Roasting mills 3 only when Chandelure is played from
# the hand. Dawn searches the deck for a Basic Pokémon, a Stage 1 Pokémon, and
# a Stage 2 Pokémon. Broken Time-Space lets that Litwick become Lampent and then
# Chandelure the same turn. Level Ball finds
# Lampent (70) and Celebi ◇ (90); it does not find Chandelure (150). When
# Playground is certain this turn, that search takes a Stage 1 so the Basics
# stay in the deck. One Hisuian Heavy Ball replaces one Switch. The copy count
# is the greedy search in data/lab/set-mill-roast-heavy.md: every other card
# was tried as the cut, and a second copy did not raise the weighted win rate.
# Jacq was searched the same way on that list and kept at zero copies.
# See data/lab/set-mill-roast-jacq.md. Three Evolution Incense replace one
# Level Ball and both Cleffa. A fourth copy did not raise the weighted win
# rate. See data/lab/set-mill-roast-incense.md. One Hyper Aroma replaces the
# Ultra Ball. The printed sentence searches the deck for up to 3 Stage 1
# Pokémon. 400 games per seat, and every other card was the cut. See
# data/lab/set-mill-roast-aroma.md. Cleffa was searched on this list at the
# same depth and kept at zero. See data/lab/set-mill-roast-cleffa.md.
# Jacq was searched again on this list at 400 games per seat. Three copies
# replace one Switch, one Energy Retrieval, and one Buddy-Buddy Poffin.
# A fourth copy did not raise the weighted win rate. See
# data/lab/set-mill-roast-jacq.md.
# Hop was searched on that list at the same depth. Four copies replace one
# Jacq, one Energy Search, Slumbering Forest, and one Team Rocket's Petrel.
# The path is 41.1%, 42.0%, 42.6%, 43.3%, 45.1%. The second and third copies
# each gain about one combined standard error. On the second copy, Energy
# Search is 42.632% and Broken Time-Space is 42.613%. The fourth copy gains
# about 2.9 combined standard errors, and cutting Petrel leads Energy
# Retrieval at 43.944% by about 1.2 points. The search stopped at four
# because four is the copy cap. The best of about twenty cuts sits a little
# high. See data/lab/set-mill-roast-hop.md.
# Devolution Spray was searched on that list at 400 games per seat, seed
# 20261031. The printed sentence devolves 1 evolved Pokémon and puts the
# highest Stage Evolution card into the hand. That Pokémon can't evolve this
# turn. Four copies replace one Broken Time-Space, one Team Rocket's Petrel,
# one Jacq, and Energy Retrieval. The path is 44.7%, 45.5%, 45.5%, 45.9%,
# 46.2%. The second copy gains 0.08 points. The third and fourth each gain
# about 0.3 points, inside one standard error of that step. The four-copy
# list is 46.2% against the 44.7% list. The search stopped at four because
# four is the copy cap. See data/lab/set-mill-roast-spray.md.
# Roast Litwick is Guardians Rising 11, Flickering Flames. The printed sentence
# is "Your opponent's Active Pokémon is now Asleep." fallback_named("Litwick")
# stays Lost Origin Kindling Panic. This list stays zero Slumbering Forest.
# 二森林 is the independent seed seed-two-forest.
# See data/lab/set-mill-roast-two-forest.md.
SET_ROAST_NAMES = (
    ["Litwick"] * 4
    + ["Lampent"] * 4
    + ["Chandelure"] * 4
    + ["Celebi ◇"]
    + ["Pichu"] * 3
    + ["Arven"] * 4
    + ["Team Rocket's Petrel"] * 2
    + ["Buddy-Buddy Poffin"] * 2
    + ["Energy Search"] * 3
    + ["Rescue Scarf"] * 4
    + ["Dawn"] * 4
    + ["Level Ball"] * 2
    + ["Broken Time-Space"] * 2
    + ["Fire Energy"] * 7
    + ["Hisuian Heavy Ball"]
    + ["Evolution Incense"] * 3
    + ["Hyper Aroma"]
    + ["Jacq"]
    + ["Hop"] * 4
    + ["Devolution Spray"] * 4
)

# 二森林. Independent seed seed-two-forest. The pilot is strategy roast.
# The deck does not select that spec by itself. This is the 2-Slumbering-Forest
# list kept by data/lab/set-mill-roast-forest.json: one Rescue Scarf and one
# Evolution Incense from Celebi Mill, replaced by Slumbering Forest. Litwick is
# Flickering Flames. Lampent is Plasma Storm Freefloating. Holdout seed
# 20261102, 400 games per seat, both seats, weighted 0.4530442942942943.
# Forest search seed 20261101 is 0.4627802802802803.
# See data/lab/set-mill-roast-two-forest.md.
SET_ROAST_TWO_FOREST_NAMES = (
    ["Litwick"] * 4
    + ["Lampent"] * 4
    + ["Chandelure"] * 4
    + ["Celebi ◇"]
    + ["Pichu"] * 3
    + ["Arven"] * 4
    + ["Team Rocket's Petrel"] * 2
    + ["Buddy-Buddy Poffin"] * 2
    + ["Energy Search"] * 3
    + ["Rescue Scarf"] * 3
    + ["Dawn"] * 4
    + ["Level Ball"] * 2
    + ["Broken Time-Space"] * 2
    + ["Fire Energy"] * 7
    + ["Hisuian Heavy Ball"]
    + ["Evolution Incense"] * 2
    + ["Hyper Aroma"]
    + ["Jacq"]
    + ["Hop"] * 4
    + ["Devolution Spray"] * 4
    + ["Slumbering Forest"] * 2
)

# Unlimited 60: Ambipom PAR Hand Fling, Lopunny FLF Big Jump recycle,
# Raikou V Fleet-Footed + Forest Seal Stone Star Alchemy, Draw Energy, Rare Candy.
# 4/4 Aipom–Ambipom is the 2-for-1 prize race (100 HP / 1 prize vs household 2-prizers).
SET_G30_NAMES = (
    ["Buneary"] * 3
    + ["Lopunny"] * 2
    + ["Porygon"] * 3
    + ["Porygon-Z"] * 2
    + ["Aipom"] * 4
    + ["Ambipom"] * 4
    + ["Raikou V"]
    + ["Puzzle of Time"] * 4
    + ["Scoop Up Net"] * 2
    + ["Broken Time-Space"] * 3
    + ["Nest Ball"]
    + ["Buddy-Buddy Poffin"] * 3
    + ["Ultra Ball"] * 3
    + ["VS Seeker"] * 3
    + ["Wally"] * 2
    + ["Professor's Research"]
    + ["Battle Compressor"]
    + ["Switch"]
    + ["Rare Candy"] * 4
    + ["Forest Seal Stone"]
    + ["Enriching Energy"]
    + ["Speed Lightning Energy"] * 4
    + ["Lightning Energy"] * 3
    + ["Draw Energy"] * 4
)

# Carpet Set E — new beige-carpet photo (data/samples/set-e-carpet.jpg).
# Dual Pikachu + Surging Sparks Spheal line. Trainers: Surfer + Iris's Fighting Spirit.
SET_E_NAMES = [
    "Trekking Shoes",
    "Energy Search",
    "Energy Retrieval",
    "Surfer",
    "Lake Acuity",
    "Iris's Fighting Spirit",
    "Pikachu",
    "Pikachu",
    "Emolga",
    "Plusle",
    "Electrike",
    "Lightning Energy",
    "Lightning Energy",
    "Lightning Energy",
    "Lightning Energy",
    "Spheal",
    "Sealeo",
    "Walrein",
    "Wailmer",
    "Water Energy",
    "Water Energy",
    "Water Energy",
    "Water Energy",
    "Water Energy",
    "Sudowoodo",
    "Hippopotas",
    "Gengar",
    "Fighting Energy",
    "Fighting Energy",
    "Fighting Energy",
]

# Carpet Set F — second beige-carpet photo (data/samples/set-f-carpet.jpg).
# Staraptor line + ghost line; dedicated Water / Psychic / Metal Energy (no Pokémon-as-energy).
SET_F_NAMES = [
    "Iono",
    "Ultra Ball",
    "Nest Ball",
    "Switch Cart",
    "Energy Search",
    "Wailmer",
    "Water Energy",
    "Water Energy",
    "Water Energy",
    "Gastly",
    "Haunter",
    "Haunter",
    "Gengar",
    "Scream Tail",
    "Psychic Energy",
    "Psychic Energy",
    "Psychic Energy",
    "Psychic Energy",
    "Psychic Energy",
    "Psychic Energy",
    "Orthworm",
    "Metal Energy",
    "Metal Energy",
    "Metal Energy",
    "Starly",
    "Starly",
    "Staravia",
    "Staraptor",
    "Staraptor",
    "Skwovet",
]

# Carpet Set G — Friday lock (historical). Base for the boss-friday and poffin
# labs. Clefairy is still LOR 62. Mega Clefable ex evolves from Clefairy (was
# Emolga); Tornadus was Mewtwo. Three Boss's Orders replace Potion / Poké Ball
# / Plusle. Indeedee, Relicanth, Hop's Cramorant, Kecleon, Iris's Fighting
# Spirit, Energy Retrieval, Trekking Shoes stay.
SET_G_FRIDAY_NAMES = (
    ["Clefairy"] * 4
    + ["Ledyba"] * 4
    + ["Ledian"] * 4
    + ["Starly"] * 2
    + ["Staravia"] * 2
    + ["Staraptor"] * 2
    + ["Munkidori"] * 2
    + ["Tornadus"]
    + ["Flutter Mane"]
    + ["Indeedee"]
    + ["Relicanth"]
    + ["Mega Clefable ex"]
    + ["Hop's Cramorant"]
    + ["Kecleon"]
    + ["Tulip"]
    + ["Surfer"]
    + ["Drayton"]
    + ["Iris's Fighting Spirit"]
    + ["Energy Retrieval"]
    + ["Trekking Shoes"]
    + ["Energy Search"]
    + ["Energy Switch"]
    + ["Ultra Ball"]
    + ["Boss's Orders"] * 3
    + ["Psychic Energy"] * 17
    + ["Darkness Energy"] * 3
    + ["Boomerang Energy"]
)

# Carpet Set G — Poffin lock. Friday list minus Tornadus / Hop's Cramorant /
# Relicanth / Indeedee, plus the 4 Buddy-Buddy Poffin playset (C60 staple).
# Keeps Kecleon as the 11th Poffin target, the bird line, 4/4 Ledian,
# 3 Darkness, 17 Psychic, Mega, Ultra Ball, Energy Switch, all 4 supporters.
# Frozen so the poffin lab stays reproducible after later arrivals.
# See data/lab/set-g-poffin-c60.md.
SET_G_POFFIN_NAMES = (
    ["Clefairy"] * 4
    + ["Ledyba"] * 4
    + ["Ledian"] * 4
    + ["Starly"] * 2
    + ["Staravia"] * 2
    + ["Staraptor"] * 2
    + ["Munkidori"] * 2
    + ["Flutter Mane"]
    + ["Mega Clefable ex"]
    + ["Kecleon"]
    + ["Tulip"]
    + ["Surfer"]
    + ["Drayton"]
    + ["Iris's Fighting Spirit"]
    + ["Energy Retrieval"]
    + ["Trekking Shoes"]
    + ["Energy Search"]
    + ["Energy Switch"]
    + ["Ultra Ball"]
    + ["Buddy-Buddy Poffin"] * 4
    + ["Boss's Orders"] * 3
    + ["Psychic Energy"] * 17
    + ["Darkness Energy"] * 3
    + ["Boomerang Energy"]
)
# Carpet Set G — Nest / Zone lock. Poffin list minus one Starly, one Staravia,
# one Staraptor, Surfer, Kecleon, Boomerang Energy, Flutter Mane, Energy Search,
# Trekking Shoes, and Tulip. In: 4 Nest Ball, 3 Clefable ex, a second Energy
# Switch, 2 Switch. Bird line stays 1-1-1; Ledian stays 4/4.
# Confirm 3000 games, seed 20260921: t60 20.9→23.9, Hedrick 29.8→34.6,
# D60 5.6→5.4, UNL 44.5→49.3, C60 21.7→22.2, S60 69.8→74.8, H 95.8→96.4.
# Frozen so later Telepathic arrivals stay reproducible.
# See data/lab/set-g-nest-zone.md.
SET_G_NEST_ZONE_NAMES = (
    ["Clefairy"] * 4
    + ["Ledyba"] * 4
    + ["Ledian"] * 4
    + ["Starly"]
    + ["Staravia"]
    + ["Staraptor"]
    + ["Munkidori"] * 2
    + ["Mega Clefable ex"]
    + ["Clefable ex"] * 3
    + ["Drayton"]
    + ["Iris's Fighting Spirit"]
    + ["Energy Retrieval"]
    + ["Energy Switch"] * 2
    + ["Ultra Ball"]
    + ["Nest Ball"] * 4
    + ["Switch"] * 2
    + ["Buddy-Buddy Poffin"] * 4
    + ["Boss's Orders"] * 3
    + ["Psychic Energy"] * 17
    + ["Darkness Energy"] * 3
)


def _replace_n(names: tuple[str, ...], old: str, new: str, n: int) -> tuple[str, ...]:
    out = list(names)
    for _ in range(n):
        out[out.index(old)] = new
    return tuple(out)


def _set_g_names() -> tuple[str, ...]:
    """Telepathic list, then five Psychic paid by Ledian, Ledyba, Munkidori."""
    names = _replace_n(SET_G_NEST_ZONE_NAMES, "Psychic Energy", "Telepathic Psychic Energy", 2)
    names = _replace_n(names, "Ledian", "Psychic Energy", 2)
    names = _replace_n(names, "Ledyba", "Psychic Energy", 2)
    names = _replace_n(names, "Munkidori", "Psychic Energy", 1)
    return names


# Carpet Set G — five Psychic on the Telepathic list.
# Nest/Zone minus 2 Psychic plus 2 Telepathic (copies 3 and 4 lose; see
# data/lab/set-g-c60-telepathic.md). Then 2 Ledian, 2 Ledyba, and 1 Munkidori
# become Psychic Energy. The four-Psychic step is data/lab/set-g-four-psychic.md.
# Seeds 20260928 and 20260929, 6000 games per cell: one more Ledyba → Psychic
# is +1.11 wComp over that list (z +2.8). Iris → Lillie in the same 60 is
# −0.55 under the Ledyba cut (z −1.4), so Iris's Fighting Spirit stays.
# See data/lab/set-g-ledyba-lillie.md.
SET_G_NAMES = _set_g_names()

# Carpet Set H — 60-card beige-carpet photo (data/samples/set-h-carpet.jpg), Standard s60.
# Destined Rivals Team Rocket's Zapdos (not Roaring Skies Zapdos). Two Pikachu prints.
# One Paradox Rift Zekrom (Hidden Fates sm3.5-35 has no TCGDex art). Photo extras were
# Plusle / Ledyba-Ledian / Minun / Kecleon / Zoroark, not Helioptile / Grookey / Tynamo.
# Six TR Zapdos on the carpet; 4-of keeps four. Energy fills the rest to 60.
SET_H_NAMES = (
    ["Team Rocket's Zapdos"] * 4
    + ["Pikachu"] * 2
    + ["Zekrom"]
    + ["Wattrel"]
    + ["Raichu"]
    + ["Jolteon"]
    + ["Emolga"]
    + ["Shinx"]
    + ["Electrike"]
    + ["Pawmi"]
    + ["Rotom"]
    + ["Plusle"] * 2
    + ["Ledyba"]
    + ["Ledian"]
    + ["Minun"]
    + ["Kecleon"]
    + ["Zoroark"] * 3
    + ["Hisuian Voltorb"]
    + ["Drifblim"]
    + ["Sandygast"]
    + ["Skiddo"]
    + ["Lechonk"]
    + ["Oranguru"]
    + ["Surfer"]
    + ["Iris's Fighting Spirit"]
    + ["Energy Retrieval"]
    + ["Nest Ball"]
    + ["Double Colorless Energy"]
    + ["Lightning Energy"] * 25
)

# Fernando Cifuentes, 1st Worlds 2024. Limitless deck list 12238, Crushing Thorn.
# Historical 2024 list: several of these cards are not in 2026 Standard.
IRON_THORNS_NAMES = (
    ["Iron Thorns ex"] * 4
    + ["Arven"] * 4
    + ["Professor's Research"] * 3
    + ["Judge"] * 3
    + ["Boss's Orders"] * 3
    + ["Colress's Tenacity"] * 2
    + ["Iono"]
    + ["Penny"]
    + ["Giovanni's Charisma"]
    + ["Pokégear 3.0"] * 4
    + ["Crushing Hammer"] * 4
    + ["Pokémon Catcher"] * 4
    + ["Techno Radar"] * 2
    + ["Canceling Cologne"] * 2
    + ["Prime Catcher"]
    + ["Earthen Vessel"]
    + ["Energy Loto"]
    + ["Lost Vacuum"]
    + ["Future Booster Energy Capsule"] * 3
    + ["Technical Machine: Turbo Energize"]
    + ["Lost City"] * 3
    + ["Lightning Energy"] * 7
    + ["Double Turbo Energy"] * 4
)

# Spare Cards — leftover pile, not a 30-card Family Cup list.
# Aipom returned to Carpet Set A with the Starly line.
SET_SPARE_NAMES = [
    "Tool Box",
    "Lickilicky",
    "Fighting Energy",
    "Gimmighoul",
]


def _atk(name, cost, damage=0, text=""):
    return parse_attack({"name": name, "cost": cost, "damage": damage, "effect": text})


def _pkm(name, stage, types, hp, attacks, evolves_from=None, retreat=1, catalog_id=None, abilities=None, weakness=None, image=None, set_name=None, resistances=None, traits=None):
    from app.catalog import _looks_like_tcgdex_id, _tcgdex_low

    cid = catalog_id or name.lower().replace(" ", "-")
    art = image
    if not art and _looks_like_tcgdex_id(str(cid or "")):
        try:
            art = _tcgdex_low(cid)
        except Exception:
            art = None
    return Card(
        catalog_id=cid,
        name=name,
        category="Pokemon",
        stage=stage,
        types=types,
        hp=hp,
        attacks=attacks,
        abilities=abilities or [],
        weaknesses=[{"type": weakness, "value": "×2"}] if weakness else [],
        resistances=list(resistances) if resistances else [],
        retreat=retreat,
        evolves_from=evolves_from,
        image=art,
        set_name=set_name,
        traits=list(traits or []),
    )


def _trn(name, kind, text="", catalog_id=None, image=None, traits=None):
    from app.catalog import PREFERRED_IDS, _looks_like_tcgdex_id, _tcgdex_low

    cid = catalog_id or PREFERRED_IDS.get(name) or name.lower().replace(" ", "-")
    art = image
    if not art and _looks_like_tcgdex_id(str(cid or "")):
        try:
            art = _tcgdex_low(cid)
        except Exception:
            art = None
    return Card(
        catalog_id=cid,
        name=name,
        category="Trainer",
        stage=kind.title(),
        trainer_kind=kind,
        text=text,
        image=art,
        retreat=0,
        traits=list(traits or []),
    )


def _nrg(energy_type: str) -> Card:
    from app.catalog import energy_card

    return energy_card(energy_type)


FALLBACK_BY_NAME: dict[str, Card] = {}


def _register(card: Card) -> Card:
    FALLBACK_BY_NAME[card.name.lower()] = card
    return card


_register(_trn("Hop", "supporter", "Draw 3 cards."))
_register(
    _trn(
        "Lillie",
        "supporter",
        "Draw cards until you have 6 cards in your hand. If it's your first turn, draw cards until you have 8 cards in your hand.",
    )
)
_register(_trn("Youngster", "supporter", "Shuffle your hand into your deck and draw 5 cards."))
_register(_trn("Shauna", "supporter", "Shuffle your hand into your deck and draw 5 cards."))
_register(
    _trn(
        "Professor's Research",
        "supporter",
        "Discard your hand and draw 7 cards.",
        catalog_id="sv01-189",
        image="https://assets.tcgdex.net/en/sv/sv01/189/low.webp",
    )
)
# Plasma Storm 118. Pokémon.com prints the curly apostrophe.
_COLRESS = (
    "Shuffle your hand into your deck. Then, draw a number of cards equal to the number of "
    "Benched Pokémon (both yours and your opponent\u2019s)."
)
_register(_trn("Colress", "supporter", _COLRESS, catalog_id="bw8-118"))
_RARE_CANDY_TEXT = (
    "Choose 1 of your Basic Pokémon in play. If you have a Stage 2 card that evolves "
    "from that Pokémon in your hand, put that card onto the Basic Pokémon to evolve it, "
    "skipping the Stage 1. You can't use this card during your first turn or on a Basic "
    "Pokémon that was put into play this turn."
)
_register(_trn("Rare Candy", "item", _RARE_CANDY_TEXT))
_register(_trn("Quick Ball", "item", "Search your deck for a Pokémon."))
_register(_trn("Great Ball", "item", "Search your deck for a Pokémon."))
_register(_trn("Nest Ball", "item", "Search your deck for a Basic Pokémon and put it onto your Bench. Then, shuffle your deck."))
_register(_trn("Picnic Basket", "item", "Heal 30 damage from each of your Pokémon."))
_register(
    _trn(
        "Energy Search",
        "item",
        "Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.",
    )
)
_register(_trn("Switch", "item", "Switch your Active Pokémon with 1 of your Benched Pokémon."))
_register(
    _trn(
        "Buddy-Buddy Poffin",
        "item",
        "Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.",
    )
)
_register(
    _trn(
        "Maximum Belt",
        "item",
        "Attacks used by the Pokémon this card is attached to do 50 more damage to your opponent's Active Pokémon ex (before applying Weakness and Resistance).",
    )
)
_register(
    _trn(
        "Muscle Band",
        "item",
        "The attacks of the Pokémon this card is attached to do 20 more damage to your opponent's Active Pokémon (before applying Weakness and Resistance).",
    )
)
_register(_trn("Bravery Charm", "item", "The Basic Pokémon this card is attached to gets +50 HP."))
# Temporal Forces ACE SPEC. One copy per deck.
_HEROS_CAPE_TEXT = (
    "The Pokémon this card is attached to gets +100 HP, and can't be affected by any Special Conditions."
)
_register(_trn("Hero's Cape", "item", _HEROS_CAPE_TEXT, catalog_id="sv05-152"))
# Twilight Masquerade 164. One ACE SPEC Pokémon Tool.
_SURVIVAL_BRACE_TEXT = (
    "You can't have more than 1 ACE SPEC card in your deck.\n\n"
    "If the Pokémon this card is attached to has full HP and would be Knocked Out by damage "
    "from an attack from your opponent's Pokémon, it is not Knocked Out, and its remaining HP "
    "becomes 10. Then, discard this card."
)
_register(
    _trn(
        "Survival Brace",
        "item",
        _SURVIVAL_BRACE_TEXT,
        catalog_id="sv06-164",
        traits=["ace spec"],
    )
)
# XY—BREAKpoint 97. Pokémon.com prints the curly apostrophes.
_BURSTING_BALLOON_TEXT = (
    "If this card is attached to 1 of your Pokémon, discard it at the end of your opponent’s turn.\n\n"
    "If the Pokémon this card is attached to is your Active Pokémon and is damaged by an opponent’s attack "
    "(even if that Pokémon is Knocked Out), put 6 damage counters on the Attacking Pokémon."
)
_register(
    _trn(
        "Bursting Balloon",
        "tool",
        _BURSTING_BALLOON_TEXT,
        catalog_id="xy9-97",
        image="https://assets.tcgdex.net/en/xy/xy9/97/low.webp",
    )
)
_register(_trn("Beach Court", "stadium", "The Retreat Cost of each Basic Pokémon in play (both yours and your opponent's) is Colorless less."))
_register(_trn("Arven", "supporter", "Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck."))
# Crimson Invasion 95. The last sentence blanks the effect unless this Supporter was played from the hand.
_register(
    _trn(
        "Gladion",
        "supporter",
        "Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.",
        catalog_id="sm4-95",
    )
)
_register(
    _trn(
        "Acerola",
        "supporter",
        "Put 1 of your Pokémon that has any damage counters on it and all cards attached to it into your hand.",
    )
)
_register(_trn("Energy Retrieval", "item", "Put up to 2 Basic Energy cards from your discard pile into your hand."))
_register(
    _trn(
        "Potion",
        "item",
        "Remove 2 damage counters from 1 of your Pokémon (remove 1 damage counter if that Pokémon has only 1).",
        catalog_id="dp7-92",
    )
)
# Current errata (Guardians Rising). Older prints say "Then, discard all Energy attached".
_MAX_POTION_TEXT = (
    "Heal all damage from 1 of your Pokémon. If you do, discard all Energy from that Pokémon."
)
_register(_trn("Max Potion", "item", _MAX_POTION_TEXT, catalog_id="sm2-128"))
_register(_trn("Energy Switch", "item", "Move a Basic Energy from 1 of your Pokémon to another of your Pokémon."))
# Phantasmal Flames 94. Item. Basic Psychic only, and only onto a Benched Psychic.
_register(
    _trn(
        "Wondrous Patch",
        "item",
        "Attach a Basic Psychic Energy card from your discard pile to 1 of your Benched Psychic Pokémon.",
        catalog_id="me02-094",
    )
)
_register(
    _trn(
        "Super Rod",
        "item",
        "Shuffle up to 3 in any combination of Pokémon and Basic Energy cards from your discard pile into your deck.",
    )
)
_register(
    Card(
        catalog_id="sv08-187",
        name="Surfer",
        category="Trainer",
        stage="Supporter",
        trainer_kind="supporter",
        text="Switch your Active Pokémon with 1 of your Benched Pokémon. If you do, draw cards until you have 5 cards in your hand.",
        image="https://assets.tcgdex.net/en/sv/sv08/187/low.webp",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv09-149",
        name="Iris's Fighting Spirit",
        category="Trainer",
        stage="Supporter",
        trainer_kind="supporter",
        text="You can use this card only if you discard another card from your hand. Draw cards until you have 6 cards in your hand.",
        image="https://assets.tcgdex.net/en/sv/sv09/149/low.webp",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv02-185",
        name="Iono",
        category="Trainer",
        stage="Supporter",
        trainer_kind="supporter",
        text="Each player shuffles their hand into their deck. Then, you draw a card for each of your remaining Prize cards, and your opponent does the same.",
        image="https://assets.tcgdex.net/en/sv/sv02/185/low.webp",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv02-178",
        name="Switch Cart",
        category="Trainer",
        stage="Item",
        trainer_kind="item",
        text="Switch your Active Pokémon with 1 of your Benched Pokémon. If you do, put this Pokémon on the bottom of your deck.",
        image="https://assets.tcgdex.net/en/sv/sv02/178/low.webp",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv07-139",
        name="Lacey",
        category="Trainer",
        stage="Supporter",
        trainer_kind="supporter",
        text="Shuffle your hand into your deck. Then, draw 4 cards. If your opponent has 3 or fewer Prize cards remaining, draw 8 cards instead.",
        image="https://assets.tcgdex.net/en/sv/sv07/139/low.webp",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv08-174",
        name="Drayton",
        category="Trainer",
        stage="Supporter",
        trainer_kind="supporter",
        text="Look at the top 7 cards of your deck. You may reveal a Pokémon and a Trainer card you find there and put them into your hand. Shuffle the other cards back into your deck.",
        image="https://assets.tcgdex.net/en/sv/sv08/174/low.webp",
        retreat=0,
    )
)
_register(
    _trn(
        "Earthen Vessel",
        "item",
        "Search your deck for up to 2 Basic Energy cards, reveal them, and put them into your hand. Then, shuffle your deck. You must discard a card from your hand in order to use this.",
    )
)
_register(_trn("Poké Ball", "item", "Flip a coin. If heads, search your deck for a Pokémon.", catalog_id="swsh3.5-59", image="https://assets.tcgdex.net/en/swsh/swsh3.5/59/low.webp"))
_register(_trn("Ultra Ball", "item", "Discard 2 cards from your hand. Search your deck for a Pokémon."))
_register(_trn("Tool Box", "item", "Look at the top 7 cards of your deck. You may put any Pokémon Tool cards you find there into your hand."))
_register(_trn("Trekking Shoes", "item", "Look at the top card of your deck. You may put it into your hand, or discard it and draw a card."))
_register(_trn("Lake Acuity", "stadium", "Water and Fighting Pokémon take 20 less damage from attacks."))
_register(
    _trn(
        "Jacq",
        "supporter",
        "Search your deck for up to 2 Evolution Pokémon, reveal them, and put them into your hand. Then, shuffle your deck.",
        catalog_id="sv01-175",
    )
)
_register(
    _trn(
        "Dawn",
        "supporter",
        "Search your deck for a Basic Pokémon, a Stage 1 Pokémon, and a Stage 2 Pokémon, reveal them, and put them into your hand. Then, shuffle your deck.",
        catalog_id="me02-087",
    )
)
_register(
    _trn(
        "Evolution Incense",
        "item",
        "Search your deck for an Evolution Pokémon, reveal it, and put it into your hand. Then, shuffle your deck.",
        catalog_id="swsh1-163",
    )
)
_register(
    _trn(
        "Hisuian Heavy Ball",
        "item",
        "Look at your face-down Prize cards. You may reveal a Basic Pokémon you find there, put it into your hand, and put this Hisuian Heavy Ball in its place as a face-down Prize card. (If you don't reveal a Basic Pokémon, put this card in the discard pile.) Then, shuffle your face-down Prize cards.",
        catalog_id="swsh10-146",
    )
)
_register(
    _trn(
        "Lillie's Determination",
        "supporter",
        "Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.",
    )
)
_register(_trn("Boss's Orders", "supporter", "Switch in 1 of your opponent's Benched Pokémon to the Active Spot."))
_register(
    _trn(
        "Crispin",
        "supporter",
        "Search your deck for up to 2 Basic Energy cards of different types, reveal them, and put 1 of them into your hand. Attach the other to 1 of your Pokémon. Then, shuffle your deck.",
    )
)
_register(
    _trn(
        "Poké Pad",
        "item",
        "Search your deck for a Pokémon that doesn't have a Rule Box, reveal it, and put it into your hand. Then, shuffle your deck. (Pokémon ex, Pokémon V, etc. have Rule Boxes.)",
    )
)
_register(
    _trn(
        "Crushing Hammer",
        "item",
        "Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.",
    )
)
_register(
    _trn(
        "Night Stretcher",
        "item",
        "Put a Pokémon or a Basic Energy card from your discard pile into your hand.",
    )
)
# EX Delta Species 89. Two coins. Each heads is one Basic Pokémon into the hand.
_DUAL_BALL_TEXT = (
    "Flip 2 coins. For each head, search your deck for a Basic Pokémon card, "
    "show it to your opponent, and put it into your hand. Shuffle your deck afterward."
)
_register(
    _trn(
        "Dual Ball",
        "item",
        _DUAL_BALL_TEXT,
        catalog_id="ex11-89",
        image="https://assets.tcgdex.net/en/ex/ex11/89/low.webp",
    )
)
# Stormfront 86. One Pokémon into the hand. LV.X is excluded. A second copy
# cannot be played once any Luxury Ball is in the discard pile.
_LUXURY_BALL_TEXT = (
    "Search your deck for a Pokémon (excluding Pokémon LV.X), show it to your opponent, "
    "and put it into your hand. Shuffle your deck afterward. "
    "If any Luxury Ball is in your discard pile, you can't play this card."
)
_register(
    _trn(
        "Luxury Ball",
        "item",
        _LUXURY_BALL_TEXT,
        catalog_id="dp7-86",
        image="https://assets.tcgdex.net/en/dp/dp7/86/low.webp",
    )
)
# Evolving Skies 154. Printed HP, not remaining HP. Mew ex is 160 and stays in the discard.
_RESCUE_CARRIER_TEXT = (
    "Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand."
)
_register(_trn("Rescue Carrier", "item", _RESCUE_CARRIER_TEXT, catalog_id="swsh7-154"))
# Scarlet & Violet 055. Twisting Strike prevents damage and effects next turn on heads.
_register(
    _pkm(
        "Wiglett",
        "Basic",
        ["Water"],
        50,
        [
            _atk(
                "Twisting Strike",
                ["Water"],
                10,
                "Flip a coin. If heads, during your opponent's next turn, prevent all damage from and effects of attacks done to this Pokémon.",
            )
        ],
        retreat=1,
        catalog_id="sv01-055",
        weakness="Lightning",
        set_name="Scarlet & Violet",
    )
)
# Scarlet & Violet 057. Undersea Tunnel mills 3 per heads of 3 coins.
_register(
    _pkm(
        "Wugtrio",
        "Stage1",
        ["Water"],
        90,
        [
            _atk("Headbutt", ["Water"], 30),
            _atk(
                "Undersea Tunnel",
                ["Colorless", "Colorless", "Colorless"],
                0,
                "Flip 3 coins. For each heads, discard the top 3 cards of your opponent's deck.",
            ),
        ],
        evolves_from="Wiglett",
        retreat=2,
        catalog_id="sv01-057",
        weakness="Lightning",
        set_name="Scarlet & Violet",
    )
)
# Emerging Powers 14. Victory Star reflips one attack's coins, once per turn.
_VICTORY_STAR_TEXT = (
    "Once during your turn, after you flip any coins for an attack, you may ignore all effects "
    "of those coin flips and begin flipping those coins again. You can\u2019t use more than 1 Victory Star Ability each turn."
)
_register(
    _pkm(
        "Victini",
        "Basic",
        ["Fire"],
        60,
        [
            _atk(
                "Stored Power",
                ["Fire", "Colorless"],
                30,
                "Move all Energy attached to this Pokémon to 1 of your Benched Pokémon.",
            )
        ],
        retreat=1,
        catalog_id="bw3-14",
        weakness="Water",
        abilities=[Ability(name="Victory Star", text=_VICTORY_STAR_TEXT)],
        image="https://assets.tcgdex.net/en/bw/bw3/14/low.webp",
        set_name="Emerging Powers",
    )
)
_register(
    _trn(
        "Level Ball",
        "item",
        "Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.",
        catalog_id="swsh5-129",
    )
)
_register(
    _trn(
        "Miss Fortune Sisters",
        "supporter",
        "Look at the top 5 cards of your opponent's deck and discard any number of Item cards you find there. Your opponent shuffles the other cards back into their deck.",
        catalog_id="swsh11-164",
    )
)
_register(
    _trn(
        "Team Rocket's Handiwork",
        "supporter",
        "Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.",
        catalog_id="xy10-112",
    )
)
_register(
    _trn(
        "Slumbering Forest",
        "stadium",
        "If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.",
        catalog_id="sm11-207",
        image="https://assets.tcgdex.net/en/sm/sm11/207/low.webp",
    )
)
_register(
    _trn(
        "Glimwood Tangle",
        "stadium",
        "Once during each player's turn, after that player flips any coins for an attack, they may ignore all results of those coin flips and begin flipping those coins again.",
        catalog_id="swsh3-162",
    )
)
# Shrouded Fable 060. One ACE SPEC. Non-Rule-Box Pokémon are protected from the opponent's Pokémon ex and Pokémon V.
_NEUTRALIZATION_ZONE_TEXT = (
    "You can't have more than 1 ACE SPEC card in your deck.\n\n"
    "Prevent all damage done to Pokémon that don't have a Rule Box (both yours and your opponent's) "
    "by attacks from the opponent's Pokémon ex and Pokémon V. (Pokémon ex, Pokémon V, etc. have Rule Boxes.)\n\n"
    "This card can't be put into your hand or deck from the discard pile."
)
_register(
    _trn(
        "Neutralization Zone",
        "stadium",
        _NEUTRALIZATION_ZONE_TEXT,
        catalog_id="sv06.5-060",
        traits=["ace spec"],
    )
)
_register(
    _trn(
        "Pokémon League Headquarters",
        "stadium",
        "Attacks used by each Basic Pokémon in play (both yours and your opponent's) cost {C} more.",
        catalog_id="sv03-192",
    )
)
# Ancient Origins 71. Shuffle exactly 3 Tools. The sentence does not say "up to".
_ECO_ARM_TEXT = "Shuffle 3 Pokémon Tool cards from your discard pile into your deck."
_register(_trn("Eco Arm", "item", _ECO_ARM_TEXT, catalog_id="xy7-71"))
_register(
    _trn(
        "Unfair Stamp",
        "item",
        "You can use this card only if any of your Pokémon were Knocked Out during your opponent's last turn.\n\nEach player shuffles their hand into their deck. Then, you draw 5 cards, and your opponent draws 2 cards.",
    )
)
_register(
    _trn(
        "Judge",
        "supporter",
        "Each player shuffles their hand into their deck and draws 4 cards.",
    )
)
_register(
    _trn(
        "Rosa's Encouragement",
        "supporter",
        "You can use this card only if you have more Prize cards remaining than your opponent. Attach up to 2 Basic Energy cards from your discard pile to 1 of your Stage 2 Pokémon.",
        catalog_id="me03-084",
        image="https://assets.tcgdex.net/en/me/me03/084/low.webp",
    )
)
_register(
    _trn(
        "Special Red Card",
        "item",
        "You can use this card only if your opponent has 3 or fewer Prize cards remaining. Your opponent shuffles their hand and puts it on the bottom of their deck. If they put any cards on the bottom of their deck in this way, they draw 3 cards.",
        catalog_id="me04-082",
        image="https://assets.tcgdex.net/en/me/me04/082/low.webp",
    )
)
_register(
    _trn(
        "Risky Ruins",
        "stadium",
        "Whenever any player puts a Basic non-Darkness Pokémon onto their Bench during their turn, place 2 damage counters on that Pokémon.",
        catalog_id="me01-127",
        image="https://assets.tcgdex.net/en/me/me01/127/low.webp",
    )
)
_register(
    _trn(
        "Counter Catcher",
        "item",
        "You can use this card only if you have more Prize cards remaining than your opponent.\n\n"
        "Switch in 1 of your opponent's Benched Pokémon to the Active Spot.",
        catalog_id="sv04-160",
        image="https://assets.tcgdex.net/en/sv/sv04/160/low.webp",
    )
)
_register(
    _trn(
        "Forest Seal Stone",
        "item",
        "The Pokémon V this card is attached to can use the VSTAR Power on this card.\n\n"
        "Star Alchemy: During your turn, you may search your deck for a card and put it "
        "into your hand. Then, shuffle your deck. (You can't use more than 1 VSTAR Power in a game.)",
        catalog_id="swsh12-156",
        image="https://assets.tcgdex.net/en/swsh/swsh12/156/low.webp",
    )
)
_register(
    _trn(
        "Professor Turo's Scenario",
        "supporter",
        "Put 1 of your Pokémon into your hand. (Discard all attached cards.)",
        catalog_id="sv04-171",
        image="https://assets.tcgdex.net/en/sv/sv04/171/low.webp",
    )
)
_register(
    _trn(
        "Penny",
        "supporter",
        "Put 1 of your Basic Pokémon and all attached cards into your hand.",
        catalog_id="sv01-183",
        image="https://assets.tcgdex.net/en/sv/sv01/183/low.webp",
    )
)
_register(
    _trn(
        "Scoop Up Cyclone",
        "item",
        "You can't have more than 1 ACE SPEC card in your deck.\n\n"
        "Put 1 of your Pokémon and all attached cards into your hand.",
        catalog_id="sv06-162",
        image="https://assets.tcgdex.net/en/sv/sv06/162/low.webp",
        traits=["ace spec"],
    )
)
_register(
    _trn(
        "Pokégear 3.0",
        "item",
        "Look at the top 7 cards of your deck. You may reveal a Supporter card you find there and put it into your hand. Shuffle the other cards back into your deck.",
        catalog_id="sv01-186",
    )
)
_register(
    _trn(
        "Pokémon Catcher",
        "item",
        "Flip a coin. If heads, switch in 1 of your opponent's Benched Pokémon to the Active Spot.",
        catalog_id="sv05-160",
    )
)
_register(
    _trn(
        "Techno Radar",
        "item",
        "You must discard a card from your hand in order to use this card. Search your deck for up to 2 Future cards, reveal them, and put them into your hand. Then, shuffle your deck.",
        catalog_id="sv04-180",
        traits=["Future"],
    )
)
_register(
    _trn(
        "Canceling Cologne",
        "item",
        "Until the end of your turn, your opponent's Active Pokémon has no Abilities.",
        catalog_id="sv05-141",
    )
)
_register(
    _trn(
        "Prime Catcher",
        "item",
        "Switch in 1 of your opponent's Benched Pokémon to the Active Spot. If you do, switch your Active Pokémon with 1 of your Benched Pokémon.",
        catalog_id="sv05-157",
    )
)
_register(
    _trn(
        "Hyper Aroma",
        "item",
        "You can't have more than 1 ACE SPEC card in your deck. Search your deck for up to 3 Stage 1 Pokémon, reveal them, and put them into your hand. Then, shuffle your deck.",
        catalog_id="sv06-152",
        traits=["ace spec"],
    )
)
_register(
    _trn(
        "Energy Loto",
        "item",
        "Look at the top 7 cards of your deck. You may reveal an Energy card you find there and put it into your hand. Shuffle the other cards back into your deck.",
        catalog_id="swsh10-140",
    )
)
_register(
    _trn(
        "Lost Vacuum",
        "item",
        "You may put up to 1 Pokémon Tool card from your discard pile into the Lost Zone. If you do, choose a Pokémon Tool attached to any Pokémon, or any Stadium in play, and put it into the Lost Zone.",
        catalog_id="sv02-162",
    )
)
_register(
    _trn(
        "Future Booster Energy Capsule",
        "tool",
        "The Future Pokémon this card is attached to has no Retreat Cost, and the attacks it uses do 20 more damage to your opponent's Active Pokémon (before applying Weakness and Resistance).",
        catalog_id="sv05-149",
        traits=["Future"],
    )
)
_turbo = _trn(
    "Technical Machine: Turbo Energize",
    "tool",
    "The Pokémon this card is attached to can use the attack on this card. (You still need the necessary Energy to use this attack.) If this card is attached to 1 of your Pokémon, discard it at the end of your turn.",
    catalog_id="sv04-179",
    traits=["Future"],
)
_turbo.attacks = [
    _atk(
        "Turbo Energize",
        ["Colorless"],
        0,
        "Search your deck for up to 2 Basic Energy cards and attach them to your Benched Pokémon in any way you like. Then, shuffle your deck.",
    )
]
_register(_turbo)
_register(
    _trn(
        "Lost City",
        "stadium",
        "Whenever a Pokémon (either yours or your opponent's) is Knocked Out, put that Pokémon in the Lost Zone instead of the discard pile. (Discard all attached cards.)",
        catalog_id="sv02-161",
    )
)
# Shrouded Fable 057. sv01-084 is Ralts, so that id showed the wrong picture.
_register(
    _trn(
        "Colress's Tenacity",
        "supporter",
        "Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.",
        catalog_id="sv06.5-057",
    )
)
_register(
    _trn(
        "Giovanni's Charisma",
        "supporter",
        "Put an Energy attached to your opponent's Active Pokémon into their hand. If you do, attach an Energy card from your hand to your Active Pokémon.",
        catalog_id="sv3pt5-161",
    )
)
_register(
    _trn(
        "AZ",
        "supporter",
        "Put 1 of your Pokémon into your hand. (Discard all cards attached to that Pokémon.)",
        catalog_id="xy4-91",
        image="https://assets.tcgdex.net/en/xy/xy4/91/low.webp",
    )
)
_register(
    _trn(
        "Cheren's Care",
        "supporter",
        "Put 1 of your Colorless Pokémon that has any damage counters on it and all attached cards into your hand.",
        catalog_id="swsh9-134",
        image="https://assets.tcgdex.net/en/swsh/swsh9/134/low.webp",
    )
)
_register(
    _trn(
        "Mr. Briney's Compassion",
        "supporter",
        "Choose 1 of your Pokémon in play (excluding Pokémon-ex). Return that Pokémon and all cards attached to it to your hand.",
        catalog_id="ex3-87",
        image="https://assets.tcgdex.net/en/ex/ex3/87/low.webp",
    )
)
_register(
    _trn(
        "Seeker",
        "supporter",
        "Each player returns 1 of his or her Benched Pokémon and all cards attached to it to his or her hand. (You return your Pokémon first.)",
        catalog_id="hgss4-88",
        image="https://assets.tcgdex.net/en/hgss/hgss4/88/low.webp",
    )
)
_register(
    _trn(
        "Collapsed Stadium",
        "stadium",
        "Each player can't have more than 4 Benched Pokémon. If a player has 5 or more "
        "Benched Pokémon, they discard Benched Pokémon until they have 4 Pokémon on the Bench. "
        "Your opponent discards first.",
        catalog_id="swsh9-137",
        image="https://assets.tcgdex.net/en/swsh/swsh9/137/low.webp",
    )
)
_register(
    _trn(
        "Lively Stadium",
        "stadium",
        "Each Basic Pokémon in play (both yours and your opponent's) gets +30 HP.",
        catalog_id="sv08-180",
    )
)
_register(
    _trn(
        "Parallel City",
        "stadium",
        "Choose which way this card faces before you play it. One player can't have more than "
        "3 Benched Pokémon and discards down to 3 when this Stadium enters play. Damage from the "
        "other player's Grass, Fire, or Water Pokémon's attacks is reduced by 20 before Weakness and Resistance.",
        catalog_id="xy8-145",
    )
)
_register(
    _trn(
        "Town Store",
        "stadium",
        "Once during each player's turn, they may search their deck for a Pokémon Tool, reveal it, "
        "put it into their hand, and shuffle their deck.",
        catalog_id="sv03-196",
    )
)
_register(
    _trn(
        "Tulip",
        "supporter",
        "Put up to 4 in any combination of Psychic Pokémon and Basic Psychic Energy cards from your discard pile into your hand.",
    )
)
_register(_nrg("Psychic"))
_register(_nrg("Grass"))
_register(_nrg("Fighting"))
_register(_nrg("Darkness"))
_register(_nrg("Metal"))
_register(_nrg("Water"))
_register(_nrg("Lightning"))
_register(_nrg("Fire"))
_register(
    Card(
        catalog_id="sm1-136",
        name="Double Colorless Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text="Double Colorless Energy provides ColorlessColorless Energy.",
        image="https://assets.tcgdex.net/en/sm/sm1/136/low.webp",
        set_name="Sun & Moon",
        retreat=0,
    )
)
_IGNITION_ENERGY = (
    "If this card is attached to 1 of your Pokémon, discard it at the end of your turn. "
    "As long as this card is attached to a Pokémon, it provides Colorless Energy. "
    "If this card is attached to an Evolution Pokémon, it provides Colorless Colorless Colorless Energy instead."
)
_register(
    Card(
        catalog_id="me02-124",
        name="Ignition Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_IGNITION_ENERGY,
        image="https://assets.tcgdex.net/en/me/me02/124/low.webp",
        set_name="Phantasmal Flames",
        retreat=0,
    )
)
# Brilliant Stars 151. sv04-163 is Earthen Vessel, so that id showed the wrong picture.
_register(
    Card(
        catalog_id="swsh9-151",
        name="Double Turbo Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=(
            "As long as this card is attached to a Pokémon, it provides Colorless Colorless Energy. "
            "The attacks of the Pokémon this card is attached to do 20 less damage to your opponent's "
            "Active Pokémon (before applying Weakness and Resistance)."
        ),
        image="https://assets.tcgdex.net/en/swsh/swsh9/151/low.webp",
        set_name="Brilliant Stars",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv06-166",
        name="Boomerang Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=(
            "As long as this card is attached to a Pokémon, it provides Colorless Energy. "
            "If this card is discarded by an effect of an attack used by the Pokémon this card "
            "is attached to, attach this card from your discard pile to that Pokémon after attacking."
        ),
        image="https://assets.tcgdex.net/en/sv/sv06/166/low.webp",
        set_name="Twilight Masquerade",
        retreat=0,
    )
)
_TELEPATHIC = _register(
    Card(
        catalog_id="me03-088",
        name="Telepathic Psychic Energy",
        category="Energy",
        stage="Special",
        types=["Psychic"],
        energy_type="Psychic",
        text=(
            "As long as this card is attached to a Pokémon, it provides Psychic Energy. "
            "When you attach this card from your hand to a Psychic Pokémon, search your deck "
            "for up to 2 Basic Psychic Pokémon and put them onto your Bench. Then, shuffle your deck."
        ),
        image="https://assets.tcgdex.net/en/me/me03/088/low.webp",
        set_name="Perfect Order",
        retreat=0,
    )
)
FALLBACK_BY_NAME["telepathic energy"] = _TELEPATHIC
FALLBACK_BY_NAME["telepathic psychic energy"] = _TELEPATHIC

# Journey Together 159. No Pokémon Tool clause. Each attached copy places its own counters.
_SPIKY_ENERGY_TEXT = (
    "As long as this card is attached to a Pokémon, it provides Colorless Energy.\n\n"
    "If the Pokémon this card is attached to is in the Active Spot and is damaged by an attack "
    "from your opponent's Pokémon (even if this Pokémon is Knocked Out), put 2 damage counters "
    "on the Attacking Pokémon."
)
_SPIKY = _register(
    Card(
        catalog_id="sv09-159",
        name="Spiky Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_SPIKY_ENERGY_TEXT,
        image="https://assets.tcgdex.net/en/sv/sv09/159/low.webp",
        set_name="Journey Together",
        retreat=0,
    )
)
FALLBACK_BY_NAME["spike energy"] = _SPIKY

for card in [
    _pkm("Sobble", "Basic", ["Water"], 60, [_atk("Water Gun", ["Water"], 20)], weakness="Lightning"),
    _pkm("Snom", "Basic", ["Water"], 50, [_atk("Powder Snow", ["Water"], 10)], weakness="Metal"),
    _pkm("Seel", "Basic", ["Water"], 70, [
        _atk("Headbutt", ["Water"], 10),
        _atk("Rain Splash", ["Water", "Colorless"], 20),
    ], catalog_id="swsh12.5-029", weakness="Lightning"),
    _pkm("Wingull", "Basic", ["Water"], 70, [_atk("Gust", ["Colorless"], 10)], weakness="Lightning"),
    _pkm("Marill", "Basic", ["Water"], 70, [_atk("Bubble Drain", ["Water", "Colorless"], 20, "Heal 20 damage from this Pokémon.")], weakness="Lightning"),
    _pkm("Dondozo", "Basic", ["Water"], 160, [
        _atk(
            "Supplemental Swallow-Up",
            ["Colorless"],
            0,
            "Look at the top 5 cards of your deck. You may attach any number of Basic Energy cards you find there to this Pokémon. Shuffle the other cards back into your deck.",
        ),
        _atk("Hydro Splash", ["Water", "Colorless", "Colorless", "Colorless", "Colorless"], 180),
    ], retreat=4, catalog_id="sv04-055", weakness="Lightning"),
    _pkm("Litten", "Basic", ["Fire"], 60, [_atk("Ember", ["Fire"], 20)], weakness="Water"),
    _pkm("Torracat", "Stage1", ["Fire"], 90, [_atk("Slash", ["Fire", "Colorless"], 50)], evolves_from="Litten", weakness="Water"),
    _pkm("Purrloin", "Basic", ["Darkness"], 60, [_atk("Scratch", ["Darkness"], 20)], weakness="Grass"),
    _pkm("Nickit", "Basic", ["Darkness"], 70, [_atk("Tail Whip", ["Darkness"], 10)], weakness="Grass"),
    _pkm("Maschiff", "Basic", ["Darkness"], 70, [_atk("Bite", ["Darkness"], 20)], weakness="Grass"),
    _pkm("Mabosstiff", "Stage1", ["Darkness"], 130, [_atk("Crunch", ["Darkness", "Darkness", "Colorless"], 100)], evolves_from="Maschiff", weakness="Grass"),
    _pkm("Bounsweet", "Basic", ["Grass"], 60, [_atk("Splash", ["Grass"], 10)], weakness="Fire"),
    _pkm("Steenee", "Stage1", ["Grass"], 90, [_atk("Razor Leaf", ["Grass", "Colorless"], 40)], evolves_from="Bounsweet", weakness="Fire"),
    _pkm("Tsareena", "Stage2", ["Grass"], 140, [_atk("Trop Kick", ["Grass", "Grass", "Colorless"], 120)], evolves_from="Steenee", weakness="Fire"),
    _pkm("Toxel", "Basic", ["Lightning"], 70, [_atk("Nuzzle", ["Lightning"], 10, "Flip a coin. If heads, your opponent's Active Pokémon is now Paralyzed.")], weakness="Fighting"),
    _pkm("Tinkatink", "Basic", ["Psychic"], 70, [_atk("Smithereen", ["Colorless"], 10)], weakness="Metal"),
    _pkm("Tinkatuff", "Stage1", ["Psychic"], 90, [_atk("Heavy Smash", ["Psychic", "Colorless"], 40)], evolves_from="Tinkatink", weakness="Metal"),
    _pkm("Tinkaton", "Stage2", ["Psychic"], 140, [_atk("Hammer Launch", ["Psychic", "Psychic", "Colorless"], 120)], evolves_from="Tinkatuff", weakness="Metal"),
    _pkm("Ivysaur", "Stage1", ["Grass"], 100, [
        _atk("Leech Seed", ["Grass", "Colorless"], 30, "Heal 20 damage from this Pokémon."),
        _atk("Vine Whip", ["Grass", "Grass", "Colorless"], 80),
    ], evolves_from="Bulbasaur", weakness="Fire", catalog_id="sv03.5-002"),
    _pkm(
        "Sprigatito",
        "Basic",
        ["Grass"],
        60,
        [_atk("Scratch", ["Colorless"], 10), _atk("Leafage", ["Grass"], 20)],
        weakness="Fire",
        catalog_id="sv01-013",
        image="https://assets.tcgdex.net/en/sv/sv01/013/low.webp",
        set_name="Paldea Evolved",
    ),
    _pkm(
        "Floragato",
        "Stage1",
        ["Grass"],
        90,
        [_atk("Slashing Claw", ["Grass", "Colorless"], 90)],
        evolves_from="Sprigatito",
        weakness="Fire",
        catalog_id="sv01-014",
        image="https://assets.tcgdex.net/en/sv/sv01/014/low.webp",
        set_name="Paldea Evolved",
    ),
    _pkm("Roselia", "Basic", ["Grass"], 70, [
        _atk("Soothing Scent", ["Grass"], 0, "Your opponent's Active Pokémon is now Asleep."),
    ], weakness="Fire"),
    _pkm("Cubone", "Basic", ["Fighting"], 70, [_atk("Headbutt", ["Fighting"], 30)], weakness="Grass"),
    _pkm("Graveler", "Stage1", ["Fighting"], 110, [_atk("Rollout", ["Fighting"], 40), _atk("Rock Slide", ["Fighting", "Colorless", "Colorless"], 80)], evolves_from="Geodude", weakness="Grass"),
    _pkm("Rockruff", "Basic", ["Fighting"], 60, [
        _atk("Invite Out", ["Colorless"], 0, "Flip a coin. If heads, switch 1 of your opponent's Benched Pokémon with their Active Pokémon."),
        _atk("Smash Kick", ["Fighting", "Colorless"], 20),
    ], weakness="Grass", catalog_id="swsh12.5-073"),
    _pkm("Salazzle", "Stage1", ["Fire"], 120, [
        _atk("Tail Trickery", ["Colorless"], 20, "Your opponent's Active Pokémon is now Confused."),
        _atk("Super Singe", ["Fire", "Colorless"], 60, "Your opponent's Active Pokémon is now Burned."),
    ], evolves_from="Salandit", weakness="Water"),
    _pkm("Combusken", "Stage1", ["Fire"], 90, [_atk("Rolling Fireball", ["Fire", "Colorless"], 60)], evolves_from="Torchic", weakness="Water"),
    _pkm("Crocalor", "Stage1", ["Fire"], 100, [_atk("Rolling Fireball", ["Fire", "Fire"], 90, "Put an Energy attached to this Pokémon into your hand.")], evolves_from="Fuecoco", weakness="Water"),
    _pkm("Bronzor", "Basic", ["Metal"], 70, [_atk("Spinning Attack", ["Colorless"], 10)], retreat=2, catalog_id="swsh11-125", weakness="Fire"),
    _pkm("Metang", "Stage1", ["Metal"], 100, [
        _atk("Bullet Punch", ["Metal", "Colorless"], 30, "Flip 2 coins. This attack does 30 more damage for each heads."),
    ], evolves_from="Beldum", retreat=2, catalog_id="swsh12.5-090", weakness="Fire"),
    _pkm("Orthworm", "Basic", ["Metal"], 140, [
        _atk("Punch and Draw", ["Metal"], 20, "Draw 2 cards."),
        _atk(
            "Crunch-Time Rush",
            ["Metal", "Colorless", "Colorless"],
            90,
            "If there are 3 or fewer cards in your deck, this attack does 150 more damage.",
        ),
    ], retreat=3, catalog_id="sv04-138", weakness="Fire"),
    _pkm("Baltoy", "Basic", ["Fighting"], 60, [_atk("Smack", ["Fighting"], 20)], weakness="Grass", catalog_id="swsh12.5-070"),
    _pkm("Carbink", "Basic", ["Fighting"], 90, [
        _atk(
            "Lucky Find",
            ["Colorless"],
            0,
            "Search your deck for up to 2 Item cards, reveal them, and put them into your hand. Then, shuffle your deck.",
        ),
        _atk("Power Gem", ["Fighting", "Fighting", "Colorless"], 80),
    ], weakness="Grass", catalog_id="swsh11-108"),
    _pkm("Poliwhirl", "Stage1", ["Water"], 90, [
        _atk("Light Punch", ["Colorless", "Colorless"], 30),
        _atk("Double Smash", ["Water", "Colorless", "Colorless"], 50, "Flip 2 coins. This attack does 50 damage for each heads."),
    ], evolves_from="Poliwag", retreat=2, catalog_id="swsh11-031", weakness="Lightning"),
    _pkm("Phantump", "Basic", ["Grass"], 70, [_atk("Hook", ["Colorless"], 10)], retreat=2, catalog_id="swsh11-016", weakness="Fire"),
    _pkm("Gloom", "Stage1", ["Grass"], 80, [
        _atk("Absorb", ["Grass", "Colorless"], 30, "Heal 30 damage from this Pokémon."),
    ], evolves_from="Oddish", retreat=2, catalog_id="swsh11-002", weakness="Fire"),
    _pkm("Oddish", "Basic", ["Grass"], 50, [_atk("Leaf Boomerang", ["Grass"], 10)], weakness="Fire"),
    _pkm("Dusclops", "Stage1", ["Psychic"], 90, [_atk("Fade to Black", ["Psychic"], 30, "Your opponent's Active Pokémon is now Confused.")], evolves_from="Duskull", retreat=2, catalog_id="swsh12.5-063", weakness="Darkness"),
    _pkm("Pumpkaboo", "Basic", ["Psychic"], 60, [
        _atk("Seed Bomb", ["Psychic"], 10),
        _atk("Reckless Charge", ["Colorless", "Colorless"], 40, "This Pokémon also does 20 damage to itself."),
    ], retreat=2, catalog_id="sv04-077", weakness="Darkness"),
    _pkm("Kadabra", "Stage1", ["Psychic"], 80, [_atk("Teleportation Attack", ["Psychic"], 30, "Switch this Pokémon with 1 of your Benched Pokémon.")], evolves_from="Abra", weakness="Darkness"),
    _pkm(
        "Clefairy",
        "Basic",
        ["Psychic"],
        60,
        [
            _atk(
                "Wonder Storm",
                ["Colorless", "Colorless", "Colorless"],
                20,
                "This attack does 20 damage for each Psychic Energy attached to all of your Pokémon.",
            )
        ],
        catalog_id="swsh11-062",
        weakness="Metal",
        retreat=2,
        abilities=[
            Ability(
                name="Moon-Watching Party",
                text=(
                    "Once during your turn, if this Pokémon is in the Active Spot, for each of your Benched "
                    "Clefairy, you may search your deck for a Psychic Energy card and attach it to that "
                    "Clefairy. Then, shuffle your deck."
                ),
            )
        ],
    ),
    _pkm(
        "Clefable",
        "Stage1",
        ["Psychic"],
        110,
        [_atk("Moon Kick", ["Psychic", "Colorless"], 60)],
        evolves_from="Clefairy",
        catalog_id="swsh2-75",
        weakness="Metal",
        retreat=2,
        abilities=[
            Ability(
                name="Prankish",
                text=(
                    "When you play this Pokémon from your hand to evolve 1 of your Pokémon during your turn, "
                    "you may put an Energy attached to your opponent's Active Pokémon on top of their deck."
                ),
            )
        ],
    ),
    _pkm(
        "Clefable ex",
        "Stage1",
        ["Psychic"],
        260,
        [
            _atk(
                "Wondrous Moon",
                ["Psychic", "Psychic", "Psychic"],
                170,
                "You may move any amount of Psychic Energy from your Pokémon to your other Pokémon in any way you like.",
            )
        ],
        evolves_from="Clefairy",
        catalog_id="sv03-082",
        weakness="Metal",
        retreat=2,
        abilities=[
            Ability(
                name="Lunar Zone",
                text="All of your Pokémon that have Psychic Energy attached have no Retreat Cost.",
            )
        ],
    ),
    _pkm(
        "Mega Clefable ex",
        "Stage1",
        ["Psychic"],
        320,
        [
            _atk(
                "Shooting Moons",
                ["Psychic", "Psychic"],
                120,
                "You may discard up to 4 Energy cards from your hand, and this attack does 40 more damage for each card you discarded in this way.",
            )
        ],
        evolves_from="Clefairy",
        catalog_id="me03-031",
        weakness="Metal",
        retreat=1,
        abilities=[
            Ability(
                name="Luminous Wing",
                text="Prevent all effects of your opponent's Pokémon's Abilities done to this Pokémon.",
            )
        ],
    ),
    _pkm(
        "Lillie's Clefairy ex",
        "Basic",
        ["Psychic"],
        190,
        [
            _atk(
                "Full Moon Rondo",
                ["Psychic", "Colorless"],
                20,
                "This attack does 20 more damage for each Benched Pokémon (both yours and your opponent's).",
            )
        ],
        catalog_id="sv09-056",
        weakness="Metal",
        retreat=1,
        abilities=[
            Ability(
                name="Fairy Zone",
                text=(
                    "The Weakness of each of your opponent's Dragon Pokémon in play is now Psychic. "
                    "(Apply Weakness as ×2.)"
                ),
            )
        ],
    ),
    _pkm(
        "Mewtwo ex",
        "Basic",
        ["Lightning"],
        230,
        [
            _atk(
                "Transfer Charge",
                ["Psychic"],
                0,
                "Attach up to 2 Basic Psychic Energy cards from your discard pile to your Pokémon in any way you like.",
            ),
            _atk(
                "Photon Kinesis",
                ["Psychic", "Psychic"],
                10,
                "This attack does 30 more damage for each Psychic Energy attached to all of your Pokémon.",
            ),
        ],
        catalog_id="sv04-058",
        weakness="Fighting",
        retreat=2,
    ),
    _pkm(
        "Wo-Chien ex",
        "Basic",
        ["Grass"],
        230,
        [
            _atk(
                "Covetous Ivy",
                ["Grass", "Grass", "Colorless"],
                0,
                "This attack does 60 damage to 1 of your opponent's Benched Pokémon for each Prize card your opponent has taken. (Don't apply Weakness and Resistance for Benched Pokémon.)",
            ),
            _atk(
                "Forest Blast",
                ["Grass", "Grass", "Grass", "Colorless"],
                220,
            ),
        ],
        catalog_id="sv02-027",
        weakness="Fire",
        retreat=4,
        image="https://assets.tcgdex.net/en/sv/sv02/027/low.webp",
        set_name="Paldea Evolved",
    ),
    _pkm(
        "Cornerstone Mask Ogerpon ex",
        "Basic",
        ["Fighting"],
        210,
        [
            _atk(
                "Demolish",
                ["Fighting", "Colorless", "Colorless"],
                140,
                "This attack's damage isn't affected by Weakness or Resistance, or by any effects on your opponent's Active Pokémon.",
            )
        ],
        catalog_id="sv06-112",
        weakness="Grass",
        retreat=1,
        abilities=[
            Ability(
                name="Cornerstone Stance",
                text="Prevent all damage from attacks done to this Pokémon by your opponent's Pokémon that have an Ability.",
            )
        ],
    ),
    _pkm(
        "Mr. Mime",
        "Basic",
        ["Psychic"],
        40,
        [
            _atk(
                "Meditate",
                ["Psychic", "Colorless"],
                10,
                "Does 10 damage plus 10 more damage for each damage counter on the Defending Pokémon.",
            )
        ],
        catalog_id="base2-6",
        weakness="Psychic",
        retreat=1,
        abilities=[
            Ability(
                name="Invisible Wall",
                text=(
                    "Whenever an attack (including your own) does 30 or more damage to Mr. Mime "
                    "(after applying Weakness and Resistance), prevent that damage. "
                    "(Any other effects of attacks still happen.) This power can't be used if "
                    "Mr. Mime is Asleep, Confused, or Paralyzed."
                ),
            )
        ],
    ),
    _pkm(
        "Flutter Mane",
        "Basic",
        ["Psychic"],
        90,
        [
            _atk(
                "Hex Hurl",
                ["Colorless", "Colorless", "Colorless"],
                90,
                "Put 2 damage counters on your opponent's Benched Pokémon in any way you like.",
            )
        ],
        catalog_id="sv05-078",
        weakness="Metal",
        abilities=[
            Ability(
                name="Midnight Fluttering",
                text=(
                    "As long as this Pokémon is in the Active Spot, your opponent's Active Pokémon "
                    "has no Abilities, except for Midnight Fluttering."
                ),
            )
        ],
    ),
    _pkm("Hisuian Sliggoo", "Stage1", ["Dragon"], 90, [_atk("Rigidify", ["Colorless"], 0), _atk("Gentle Slap", ["Water", "Metal"], 40)], evolves_from="Goomy", weakness="Dragon"),
    _pkm("Sudowoodo", "Basic", ["Fighting"], 110, [
        _atk("Joust", ["Fighting"], 20),
        _atk("Impound", ["Fighting", "Colorless"], 50, "During your opponent's next turn, the Defending Pokémon can't retreat."),
    ], weakness="Water", catalog_id="swsh11-094"),
    _pkm("Gible", "Basic", ["Fighting"], 70, [_atk("Bite", ["Fighting"], 20)], weakness="Grass", catalog_id="sv04-094"),
    _pkm("Relicanth", "Basic", ["Fighting"], 90, [
        _atk(
            "Into the Deep",
            ["Colorless"],
            0,
            "Put up to 2 basic Energy cards from your discard pile into your hand.",
        ),
        _atk("Tackle", ["Colorless", "Colorless", "Colorless"], 80),
    ], weakness="Grass", catalog_id="swsh11-101"),
    _pkm(
        "Indeedee",
        "Basic",
        ["Colorless"],
        90,
        [
            _atk(
                "Expert Nurturer",
                ["Colorless"],
                0,
                "Search your deck for a card that evolves from 1 of your Pokémon and put it onto that "
                "Pokémon to evolve it. Then, shuffle your deck.",
            ),
            _atk(
                "Hypnoblast",
                ["Colorless", "Colorless"],
                30,
                "Your opponent's Active Pokémon is now Asleep.",
            ),
        ],
        weakness="Fighting",
        catalog_id="sv01-153",
    ),
    _pkm(
        "Trapinch",
        "Basic",
        ["Fighting"],
        60,
        [
            _atk(
                "Call for Family",
                ["Colorless"],
                0,
                "Search your deck for up to 2 Basic Pokémon and put them onto your Bench. Then, shuffle your deck.",
            ),
            _atk("Bite", ["Fighting", "Colorless"], 20),
        ],
        weakness="Grass",
        catalog_id="sv08-104",
    ),
    _pkm(
        "Kecleon",
        "Basic",
        ["Colorless"],
        70,
        [
            _atk(
                "Lick Whip",
                ["Colorless", "Colorless"],
                0,
                "This attack does 30 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)",
            )
        ],
        weakness="Fighting",
        catalog_id="sv08-150",
        abilities=[
            Ability(
                name="Expert Hider",
                text="If any damage is done to this Pokémon by attacks, flip a coin. If heads, prevent that damage.",
            )
        ],
    ),
    _pkm(
        "Hop's Cramorant",
        "Basic",
        ["Colorless"],
        110,
        [
            _atk(
                "Fickle Spitting",
                ["Colorless"],
                120,
                "If your opponent doesn't have exactly 3 or 4 Prize cards remaining, this attack does nothing.",
            )
        ],
        weakness="Lightning",
        catalog_id="me02.5-177",
    ),
    _pkm("Tangela", "Basic", ["Grass"], 80, [
        _atk("Beat", ["Colorless"], 10),
        _atk("Vine Whip", ["Grass", "Grass", "Colorless"], 60),
    ], retreat=2, weakness="Fire", catalog_id="swsh12.5-004"),
    _pkm(
        "Gimmighoul",
        "Basic",
        ["Psychic"],
        50,
        [
            _atk(
                "Call for Family",
                ["Colorless"],
                0,
                "Search your deck for a Basic Pokémon and put it onto your Bench. Then, shuffle your deck.",
            ),
            _atk("Corkscrew Punch", ["Colorless", "Colorless"], 20),
        ],
        weakness="Darkness",
        catalog_id="sv04-087",
        image="https://assets.tcgdex.net/en/sv/sv04/087/low.webp",
    ),
    _pkm("Plusle", "Basic", ["Lightning"], 70, [_atk(
        "Plus Damage",
        ["Colorless", "Colorless"],
        10,
        "This attack does 10 more damage for each damage counter on your opponent's Active Pokémon.",
    )], weakness="Fighting", catalog_id="sv04-060"),
    _pkm("Lickilicky", "Stage1", ["Colorless"], 140, [_atk("Tongue Slap", ["Colorless"], 40), _atk("Heavy Impact", ["Colorless", "Colorless", "Colorless"], 90)], evolves_from="Lickitung", weakness="Fighting"),
    _pkm("Slugma", "Basic", ["Fire"], 70, [
        _atk("Draw In", ["Fire"], 0, "Attach a Fire Energy card from your discard pile to this Pokémon."),
        _atk("Combustion", ["Fire", "Fire", "Colorless"], 50),
    ], retreat=2, weakness="Water", catalog_id="swsh11-021"),
    _pkm(
        "Litwick",
        "Basic",
        ["Fire"],
        60,
        [
            _atk(
                "Kindling Panic",
                ["Fire"],
                0,
                "Discard the top card of your opponent's deck.",
            )
        ],
        weakness="Water",
        catalog_id="swsh11-024",
    ),
    _pkm("Ferroseed", "Basic", ["Metal"], 70, [_atk("Spike Sting", ["Metal", "Colorless"], 30)], retreat=2, weakness="Fire", catalog_id="sv04-127"),
    _pkm("Galarian Meowth", "Basic", ["Metal"], 70, [
        _atk("Fasten Claws", ["Metal"], 10, "Flip a coin. If heads, this attack does 20 more damage."),
    ], weakness="Fire", catalog_id="swsh12.5-084"),
    _pkm("Aron", "Basic", ["Metal"], 70, [
        _atk("Ram", ["Metal"], 10),
        _atk("Slight Intrusion", ["Colorless", "Colorless"], 30, "This Pokémon also does 10 damage to itself."),
    ], retreat=2, weakness="Fire", catalog_id="swsh12.5-087"),
    _pkm("Electrike", "Basic", ["Lightning"], 60, [
        _atk("Zap Kick", ["Lightning"], 10),
        _atk("Thunder Fang", ["Colorless", "Colorless"], 20, "Flip a coin. If heads, your opponent's Active Pokémon is now Paralyzed."),
    ], weakness="Fighting", catalog_id="swsh11-054"),
    _pkm(
        "Pichu",
        "Basic",
        ["Lightning"],
        30,
        [
            _atk(
                "Playground",
                [],
                0,
                "Each player may search his or her deck for as many Basic Pokémon as he or she likes, "
                "put them onto his or her Bench, and shuffle his or her deck afterward. "
                "(You put your Pokémon on the Bench first.) Pichu is now Asleep.",
            )
        ],
        retreat=0,
        catalog_id="hgss1-28",
        image="https://assets.tcgdex.net/en/hgss/hgss1/28/low.webp",
        set_name="HeartGold & SoulSilver",
        abilities=[
            Ability(
                name="Sweet Sleeping Face",
                text="As long as Pichu is Asleep, prevent all damage done to Pichu by attacks.",
            )
        ],
    ),
    _pkm(
        "Smoochum",
        "Basic",
        ["Psychic"],
        30,
        [
            _atk(
                "Energy Antics",
                [],
                0,
                "Move an Energy card attached to 1 of your opponent's Pokémon to another of "
                "your opponent's Pokémon. Smoochum is now Asleep.",
            )
        ],
        retreat=0,
        catalog_id="hgss1-30",
        image="https://assets.tcgdex.net/en/hgss/hgss1/30/low.webp",
        set_name="HeartGold & SoulSilver",
        abilities=[
            Ability(
                name="Sweet Sleeping Face",
                text="As long as Smoochum is Asleep, prevent all damage done to Smoochum by attacks.",
            )
        ],
    ),
    _pkm(
        "Emolga",
        "Basic",
        ["Lightning"],
        70,
        [
            _atk(
                "Call for Family",
                ["Colorless"],
                0,
                "Search your deck for up to 2 Basic Pokémon and put them onto your Bench. Then, shuffle your deck.",
            ),
            _atk("Static Shock", ["Lightning"], 40),
        ],
        weakness="Fighting",
        catalog_id="sv10.5b-029",
    ),
    _pkm(
        "Dedenne",
        "Basic",
        ["Psychic"],
        70,
        [
            _atk(
                "Dede-Flash",
                ["Psychic"],
                20,
                "If your opponent has exactly 1 Prize card remaining, this attack does 60 more damage, and your opponent's Active Pokémon is now Confused.",
            )
        ],
        weakness="Metal",
        catalog_id="swsh9-067",
        image="https://assets.tcgdex.net/en/swsh/swsh9/067/low.webp",
    ),
    _pkm(
        "Gligar",
        "Basic",
        ["Fighting"],
        70,
        [
            _atk(
                "Toxic",
                ["Colorless"],
                0,
                "Flip a coin. If heads, your opponent's Active Pokémon is now Poisoned. During Pokémon Checkup, put 2 damage counters on that Pokémon instead of 1.",
            )
        ],
        weakness="Grass",
        catalog_id="sv04-091",
    ),
    _pkm(
        "Ledyba",
        "Basic",
        ["Grass"],
        60,
        [_atk("Headbutt Bounce", ["Colorless", "Colorless"], 30)],
        weakness="Fire",
        catalog_id="sv07-002",
        image="https://assets.tcgdex.net/en/sv/sv07/002/low.webp",
    ),
    _pkm(
        "Ledian",
        "Stage1",
        ["Grass"],
        90,
        [
            _atk(
                "Swift",
                ["Colorless", "Colorless"],
                70,
                "This attack's damage isn't affected by Weakness or Resistance, or by any effects on your opponent's Active Pokémon.",
            )
        ],
        evolves_from="Ledyba",
        retreat=0,
        weakness="Fire",
        catalog_id="sv07-003",
        image="https://assets.tcgdex.net/en/sv/sv07/003/low.webp",
        abilities=[
            Ability(
                name="Glittering Star Pattern",
                text=(
                    "When you play this Pokémon from your hand to evolve 1 of your Pokémon during your turn, "
                    "you may switch in 1 of your opponent's Benched Pokémon that has 90 HP or less remaining "
                    "to the Active Spot."
                ),
            )
        ],
    ),
    _pkm(
        "Misdreavus",
        "Basic",
        ["Psychic"],
        50,
        [
            _atk(
                "Take Back",
                [],
                0,
                "Flip a coin. If heads, search your discard pile for a Trainer card, show it to your opponent, and put it into your hand.",
            ),
            _atk("Tackle", ["Colorless"], 10),
        ],
        weakness="Darkness",
        resistances=[{"type": "Colorless", "value": "-20"}],
        catalog_id="pl1-83",
        image="https://assets.tcgdex.net/en/pl/pl1/83/low.webp",
        set_name="Platinum",
    ),
    _pkm(
        "Mismagius",
        "Stage1",
        ["Psychic"],
        90,
        [
            _atk(
                "Upper Hand",
                ["Psychic"],
                30,
                "Choose 1 of the Defending Pokémon's attacks. That Pokémon can't use that attack during your opponent's next turn.",
            ),
            _atk(
                "Psybeam",
                ["Psychic", "Colorless", "Colorless"],
                60,
                "Flip a coin. If heads, the Defending Pokémon is now Confused.",
            ),
        ],
        evolves_from="Misdreavus",
        weakness="Darkness",
        resistances=[{"type": "Colorless", "value": "-20"}],
        catalog_id="pl1-55",
        image="https://assets.tcgdex.net/en/pl/pl1/55/low.webp",
        set_name="Platinum",
    ),
    _pkm(
        "Munkidori",
        "Basic",
        ["Psychic"],
        110,
        [
            _atk(
                "Mind Bend",
                ["Psychic", "Colorless"],
                60,
                "Your opponent's Active Pokémon is now Confused.",
            )
        ],
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv06-095",
        image="https://assets.tcgdex.net/en/sv/sv06/095/low.webp",
        abilities=[
            Ability(
                name="Adrena-Brain",
                text=(
                    "Once during your turn, if this Pokémon has any {D} Energy attached, "
                    "you may move up to 3 damage counters from 1 of your Pokémon to 1 of your opponent's Pokémon."
                ),
            )
        ],
    ),
    _pkm(
        "Scatterbug",
        "Basic",
        ["Grass"],
        40,
        [
            _atk(
                "Call for Family",
                ["Colorless"],
                0,
                "Search your deck for a Basic Pokémon and put it onto your Bench. Then, shuffle your deck.",
            )
        ],
        weakness="Fire",
        catalog_id="sv08-005",
        image="https://assets.tcgdex.net/en/sv/sv08/005/low.webp",
    ),
    _pkm(
        "Drifloon",
        "Basic",
        ["Psychic"],
        60,
        [
            _atk(
                "Triple Spin",
                ["Psychic"],
                10,
                "Flip 3 coins. This attack does 10 damage for each heads.",
            )
        ],
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="swsh10-063",
        image="https://assets.tcgdex.net/en/swsh/swsh10/063/low.webp",
    ),
    _pkm(
        "Drifblim",
        "Stage1",
        ["Psychic"],
        110,
        [
            _atk(
                "Spooky Balloon",
                ["Psychic"],
                50,
                "Put 2 damage counters on 1 of your opponent's Benched Pokémon.",
            )
        ],
        evolves_from="Drifloon",
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="swsh10-064",
        image="https://assets.tcgdex.net/en/swsh/swsh10/064/low.webp",
    ),
    _pkm(
        "Iron Boulder",
        "Basic",
        ["Psychic"],
        140,
        [
            _atk(
                "Adjusted Horn",
                ["Psychic", "Colorless"],
                170,
                "If you don't have the same number of cards in your hand as your opponent, this attack does nothing.",
            )
        ],
        retreat=3,
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv07-071",
        image="https://assets.tcgdex.net/en/sv/sv07/071/low.webp",
    ),
    _pkm(
        "Iron Thorns ex",
        "Basic",
        ["Lightning"],
        230,
        [
            _atk(
                "Volt Cyclone",
                ["Lightning", "Lightning", "Colorless"],
                140,
                "Move an Energy from this Pokémon to 1 of your Benched Pokémon.",
            )
        ],
        retreat=4,
        weakness="Fighting",
        catalog_id="sv05-077",
        set_name="Temporal Forces",
        traits=["Future"],
        abilities=[
            Ability(
                name="Initialization",
                text=(
                    "As long as this Pokémon is in the Active Spot, Pokémon with a Rule Box in play "
                    "(both yours and your opponent's) have no Abilities, except for Future Pokémon. "
                    "(Pokémon ex, Pokémon V, etc. have Rule Boxes.)"
                ),
            )
        ],
    ),
    _pkm(
        "Mewtwo",
        "Basic",
        ["Psychic"],
        130,
        [_atk("Super Psy Bolt", ["Psychic", "Psychic", "Colorless"], 100)],
        retreat=2,
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv07-059",
        image="https://assets.tcgdex.net/en/sv/sv07/059/low.webp",
    ),
    _pkm(
        "Tornadus",
        "Basic",
        ["Colorless"],
        110,
        [
            _atk("Knuckle Punch", ["Colorless", "Colorless"], 50),
            _atk(
                "Storm Barrier",
                ["Colorless", "Colorless", "Colorless"],
                100,
                "During your opponent's next turn, this Pokémon takes 50 less damage from attacks (after applying Weakness and Resistance).",
            ),
        ],
        retreat=1,
        weakness="Lightning",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv07-120",
        image="https://assets.tcgdex.net/en/sv/sv07/120/low.webp",
    ),
    _pkm(
        "Oranguru",
        "Basic",
        ["Colorless"],
        120,
        [
            _atk(
                "Now You're in My Power",
                ["Colorless"],
                0,
                "Until the end of your next turn, the Defending Pokémon's Weakness is now Colorless. (The amount of Weakness doesn't change.)",
            ),
            _atk("Smack", ["Colorless", "Colorless", "Colorless"], 80),
        ],
        retreat=2,
        weakness="Fighting",
        catalog_id="sv08-156",
        image="https://assets.tcgdex.net/en/sv/sv08/156/low.webp",
    ),
    _pkm(
        "Starly",
        "Basic",
        ["Colorless"],
        60,
        [_atk("Flap", ["Colorless"], 20)],
        weakness="Lightning",
        catalog_id="sv01-148",
    ),
    _pkm(
        "Staravia",
        "Stage1",
        ["Colorless"],
        80,
        [
            _atk("Wing Attack", ["Colorless", "Colorless"], 40),
            _atk("Speed Dive", ["Colorless", "Colorless", "Colorless"], 80),
        ],
        evolves_from="Starly",
        weakness="Lightning",
        catalog_id="sv01-149",
    ),
    _pkm(
        "Staraptor",
        "Stage2",
        ["Colorless"],
        150,
        [
            _atk(
                "Tailspin Away",
                ["Colorless", "Colorless"],
                60,
                "During your opponent's next turn, prevent all damage done to this Pokémon by attacks from Basic Pokémon.",
            ),
            _atk(
                "Power Blast",
                ["Colorless", "Colorless", "Colorless"],
                180,
                "Discard an Energy from this Pokémon.",
            ),
        ],
        evolves_from="Staravia",
        weakness="Lightning",
        catalog_id="sv01-150",
    ),
    _pkm("Aipom", "Basic", ["Colorless"], 60, [
        _atk("Mischievous Tail", ["Colorless"], 0, "Look at the top card of your opponent's deck. You may have your opponent shuffle their deck."),
        _atk("Scratch", ["Colorless", "Colorless"], 10),
    ], weakness="Fighting", catalog_id="swsh11-144"),
    _pkm(
        "Spheal",
        "Basic",
        ["Water"],
        70,
        [_atk("Powder Snow", ["Water"], 10, "Your opponent's Active Pokémon is now Asleep.")],
        retreat=2,
        weakness="Metal",
        catalog_id="sv08-043",
    ),
    _pkm(
        "Sealeo",
        "Stage1",
        ["Water"],
        100,
        [_atk("Lunge Out", ["Water"], 30), _atk("Ice Ball", ["Water", "Water"], 60)],
        evolves_from="Spheal",
        retreat=3,
        weakness="Metal",
        catalog_id="sv08-044",
    ),
    _pkm(
        "Walrein",
        "Stage2",
        ["Water"],
        170,
        [
            _atk(
                "Frigid Fangs",
                ["Water"],
                60,
                "During your opponent's next turn, Pokémon that have 2 or less Energy attached can't attack. (This includes new Pokémon that come into play.)",
            ),
            _atk(
                "Megaton Fall",
                ["Water", "Water"],
                170,
                "This Pokémon also does 50 damage to itself.",
            ),
        ],
        evolves_from="Sealeo",
        retreat=3,
        weakness="Metal",
        catalog_id="sv08-045",
    ),
    _pkm("Corphish", "Basic", ["Water"], 70, [
        _atk("Water Gun", ["Colorless"], 10),
        _atk("Crabhammer", ["Water", "Colorless", "Colorless"], 50),
    ], retreat=2, catalog_id="swsh12.5-033", weakness="Lightning"),
    _pkm("Wailmer", "Basic", ["Water"], 120, [
        _atk("Nap", ["Colorless"], 0, "Heal 30 damage from this Pokémon."),
        _atk("Water Gun", ["Colorless", "Colorless", "Colorless"], 70),
    ], weakness="Lightning", catalog_id="swsh12.5-031"),
    _pkm("Spinarak", "Basic", ["Darkness"], 50, [_atk("Poison Sting", ["Darkness"], 10, "Your opponent's Active Pokémon is now Poisoned.")], weakness="Fighting", catalog_id="swsh11-112"),
    _pkm("Lickitung", "Basic", ["Colorless"], 90, [_atk("Tongue Slap", ["Colorless"], 30), _atk("Heavy Impact", ["Colorless", "Colorless"], 50)], weakness="Fighting"),
    _pkm(
        "Dreepy",
        "Basic",
        ["Dragon"],
        70,
        [
            _atk("Petty Grudge", ["Psychic"], 10),
            _atk("Bite", ["Fire", "Psychic"], 40),
        ],
        weakness=None,
        catalog_id="sv06-128",
        image="https://assets.tcgdex.net/en/sv/sv06/128/low.webp",
        set_name="Twilight Masquerade",
    ),
    _pkm(
        "Drakloak",
        "Stage1",
        ["Dragon"],
        90,
        [_atk("Dragon Headbutt", ["Fire", "Psychic"], 70)],
        evolves_from="Dreepy",
        abilities=[
            Ability(
                name="Recon Directive",
                text=(
                    "Once during your turn, you may look at the top 2 cards of your "
                    "deck and put 1 of them into your hand. Put the other card on "
                    "the bottom of your deck."
                ),
            )
        ],
        weakness=None,
        catalog_id="sv06-129",
        image="https://assets.tcgdex.net/en/sv/sv06/129/low.webp",
        set_name="Twilight Masquerade",
    ),
    _pkm(
        "Dragapult ex",
        "Stage2",
        ["Dragon"],
        320,
        [
            _atk("Jet Headbutt", ["Colorless"], 70),
            _atk(
                "Phantom Dive",
                ["Fire", "Psychic"],
                200,
                "Put 6 damage counters on your opponent's Benched Pokémon in any way you like.",
            ),
        ],
        evolves_from="Drakloak",
        weakness=None,
        catalog_id="sv06-130",
        image="https://assets.tcgdex.net/en/sv/sv06/130/low.webp",
        set_name="Twilight Masquerade",
    ),
    _pkm(
        "Fezandipiti ex",
        "Basic",
        ["Darkness"],
        210,
        [
            _atk(
                "Cruel Arrow",
                ["Colorless", "Colorless", "Colorless"],
                0,
                "This attack does 100 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)",
            )
        ],
        abilities=[
            Ability(
                name="Flip the Script",
                text=(
                    "Once during your turn, if any of your Pokémon were Knocked Out "
                    "during your opponent's last turn, you may draw 3 cards. You can't "
                    "use more than 1 Flip the Script Ability each turn."
                ),
            )
        ],
        weakness="Fighting",
        catalog_id="sv06.5-038",
        image="https://assets.tcgdex.net/en/sv/sv06.5/038/low.webp",
        set_name="Shrouded Fable",
    ),
    _pkm(
        "Budew",
        "Basic",
        ["Grass"],
        30,
        [
            _atk(
                "Itchy Pollen",
                [],
                10,
                "During your opponent's next turn, they can't play any Item cards from their hand.",
            )
        ],
        retreat=0,
        weakness="Fire",
        catalog_id="sv08.5-004",
        image="https://assets.tcgdex.net/en/sv/sv08.5/004/low.webp",
        set_name="Prismatic Evolutions",
    ),
    _pkm(
        "Dunsparce",
        "Basic",
        ["Colorless"],
        70,
        [
            _atk(
                "Trading Places",
                ["Colorless"],
                0,
                "Switch this Pokémon with 1 of your Benched Pokémon.",
            ),
            _atk("Ram", ["Colorless", "Colorless"], 20),
        ],
        weakness="Fighting",
        catalog_id="sv09-120",
        image="https://assets.tcgdex.net/en/sv/sv09/120/low.webp",
        set_name="Journey Together",
    ),
    _pkm(
        "Dudunsparce",
        "Stage1",
        ["Colorless"],
        140,
        [_atk("Land Crush", ["Colorless", "Colorless", "Colorless"], 90)],
        evolves_from="Dunsparce",
        retreat=3,
        abilities=[
            Ability(
                name="Run Away Draw",
                text=(
                    "Once during your turn, you may draw 3 cards. If you drew any cards "
                    "in this way, shuffle this Pokémon and all attached cards into your deck."
                ),
            )
        ],
        weakness="Fighting",
        catalog_id="sv05-129",
        image="https://assets.tcgdex.net/en/sv/sv05/129/low.webp",
        set_name="Temporal Forces",
    ),
    _pkm(
        "Meowth ex",
        "Basic",
        ["Colorless"],
        170,
        [
            _atk(
                "Tuck Tail",
                ["Colorless", "Colorless", "Colorless"],
                60,
                "Put this Pokémon and all attached cards into your hand.",
            )
        ],
        abilities=[
            Ability(
                name="Last-Ditch Catch",
                text=(
                    "Once during your turn, when you play this Pokémon from your hand onto your Bench, "
                    "you may use this Ability. Search your deck for a Supporter card, reveal it, "
                    "and put it into your hand. Then, shuffle your deck. You can't use more than 1 "
                    "Ability that has \"Last-Ditch\" in its name each turn."
                ),
            )
        ],
        weakness="Fighting",
        catalog_id="me03-062",
        image="https://assets.tcgdex.net/en/me/me03/062/low.webp",
        set_name="Perfect Order",
    ),
    _pkm(
        "Pidgey",
        "Basic",
        ["Colorless"],
        60,
        [_atk("Gust", ["Colorless"], 20)],
        weakness="Lightning",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv03-162",
        image="https://assets.tcgdex.net/en/sv/sv03/162/low.webp",
        set_name="Obsidian Flames",
    ),
    _pkm(
        "Pidgeotto",
        "Stage1",
        ["Colorless"],
        80,
        [_atk("Wing Attack", ["Colorless", "Colorless"], 40)],
        evolves_from="Pidgey",
        weakness="Lightning",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv03-163",
        image="https://assets.tcgdex.net/en/sv/sv03/163/low.webp",
        set_name="Obsidian Flames",
    ),
    _pkm(
        "Pidgeot ex",
        "Stage2",
        ["Colorless"],
        280,
        [
            _atk(
                "Blustery Wind",
                ["Colorless", "Colorless"],
                120,
                "You may discard a Stadium in play.",
            )
        ],
        evolves_from="Pidgeotto",
        retreat=0,
        abilities=[
            Ability(
                name="Quick Search",
                text=(
                    "Once during your turn, you may search your deck for a card, reveal it, "
                    "and put it into your hand. Then, shuffle your deck. You can't use more "
                    "than 1 Quick Search Ability during your turn."
                ),
            )
        ],
        weakness="Lightning",
        resistances=[{"type": "Fighting", "value": "-30"}],
        catalog_id="sv03-164",
        image="https://assets.tcgdex.net/en/sv/sv03/164/low.webp",
        set_name="Obsidian Flames",
    ),
    _pkm(
        "Rotom V",
        "Basic",
        ["Lightning"],
        190,
        [
            _atk(
                "Scrap Short",
                ["Lightning", "Colorless"],
                40,
                "Put any number of Pokémon Tools attached to your Pokémon in the Lost Zone. "
                "This attack does 40 more damage for each card you put in the Lost Zone in this way.",
            )
        ],
        abilities=[
            Ability(
                name="Instant Charge",
                text=(
                    "Once during your turn, you may draw 3 cards. If you do, your turn ends."
                ),
            )
        ],
        weakness="Fighting",
        catalog_id="swsh11-058",
        image="https://assets.tcgdex.net/en/swsh/swsh11/058/low.webp",
        set_name="Lost Origin",
    ),
    _pkm(
        "Lumineon V",
        "Basic",
        ["Water"],
        170,
        [
            _atk(
                "Aqua Return",
                ["Colorless", "Colorless", "Colorless"],
                40,
                "Shuffle this Pokémon and all attached cards into your deck.",
            )
        ],
        abilities=[
            Ability(
                name="Luminous Sign",
                text=(
                    "When you play this Pokémon from your hand onto your Bench during your turn, "
                    "you may search your deck for a Supporter card, reveal it, and put it into "
                    "your hand. Then, shuffle your deck."
                ),
            )
        ],
        weakness="Lightning",
        catalog_id="swsh9-040",
        image="https://assets.tcgdex.net/en/swsh/swsh9/040/low.webp",
        set_name="Brilliant Stars",
    ),
    _pkm(
        "Manaphy",
        "Basic",
        ["Water"],
        70,
        [_atk("Rain Splash", ["Water"], 20)],
        abilities=[
            Ability(
                name="Wave Veil",
                text=(
                    "Prevent all damage done to your Benched Pokémon by attacks from "
                    "your opponent's Pokémon."
                ),
            )
        ],
        weakness="Lightning",
        catalog_id="swsh9-041",
        image="https://assets.tcgdex.net/en/swsh/swsh9/041/low.webp",
        set_name="Brilliant Stars",
    ),
    _pkm(
        "Glimmet",
        "Basic",
        ["Psychic"],
        50,
        [
            _atk("Ascension", ["Psychic"], 0, "Search your deck for a card that evolves from this Pokémon and put it onto this Pokémon to evolve it. Then, shuffle your deck."),
            _atk("Poison Shard", ["Psychic", "Colorless"], 20, "Your opponent's Active Pokémon is now Poisoned."),
        ],
        weakness="Darkness",
        catalog_id="sv02-124",
        image="https://assets.tcgdex.net/en/sv/sv02/124/low.webp",
    ),
    _pkm(
        "Gastly",
        "Basic",
        ["Psychic"],
        50,
        [_atk("Astonish", ["Psychic"], 10, "Choose a random card from your opponent's hand. Your opponent reveals that card and shuffles it into their deck.")],
        weakness="Darkness",
        catalog_id="sv06-055",
        image="https://assets.tcgdex.net/en/sv/sv06/055/low.webp",
    ),
    _pkm(
        "Haunter",
        "Stage1",
        ["Psychic"],
        80,
        [
            _atk("Pain Amplifier", ["Psychic"], 0, "Put 2 damage counters on each of your opponent's Pokémon that has any damage counters on it."),
            _atk("Spooky Shot", ["Psychic", "Colorless"], 40),
        ],
        evolves_from="Gastly",
        weakness="Darkness",
        catalog_id="sv06-056",
        image="https://assets.tcgdex.net/en/sv/sv06/056/low.webp",
    ),
    _pkm(
        "Gengar",
        "Stage2",
        ["Psychic"],
        130,
        [
            _atk(
                "Poltergeist",
                ["Psychic"],
                50,
                "Your opponent reveals their hand. This attack does 50 damage for each Trainer card you find there.",
            ),
            _atk("Deep Dive Haunt", ["Psychic", "Colorless"], 110),
        ],
        evolves_from="Haunter",
        weakness="Darkness",
        catalog_id="sv06-057",
        image="https://assets.tcgdex.net/en/sv/sv06/057/low.webp",
    ),
    _pkm(
        "Quaquaval",
        "Stage2",
        ["Water"],
        170,
        [
            _atk("Hydro Kick", ["Water", "Colorless", "Colorless"], 140),
        ],
        evolves_from="Quaxwell",
        abilities=[
            Ability(
                name="Energy Carnival",
                text="Once during your turn, you may attach a Basic Energy card from your hand to 1 of your Pokémon.",
            )
        ],
        weakness="Lightning",
        retreat=2,
        catalog_id="sv01-054",
        image="https://assets.tcgdex.net/en/sv/sv01/054/low.webp",
    ),
    _pkm(
        "Hippopotas",
        "Basic",
        ["Fighting"],
        100,
        [_atk("Tackle", ["Fighting", "Colorless"], 30), _atk("Mud Shot", ["Fighting", "Fighting", "Colorless"], 50)],
        retreat=4,
        weakness="Grass",
        catalog_id="swsh7-084",
        image="https://assets.tcgdex.net/en/swsh/swsh7/084/low.webp",
    ),
    _pkm(
        "Skwovet",
        "Basic",
        ["Colorless"],
        60,
        [_atk("Gnaw", ["Colorless"], 10), _atk("Bite", ["Colorless", "Colorless"], 20)],
        weakness="Fighting",
        catalog_id="sv01-151",
        image="https://assets.tcgdex.net/en/sv/sv01/151/low.webp",
    ),
    _pkm(
        "Scream Tail",
        "Basic",
        ["Psychic"],
        90,
        [
            _atk("Slap", ["Psychic"], 30),
            _atk("Roaring Scream", ["Psychic", "Colorless"], 0, "This attack does 20 damage to 1 of your opponent's Pokémon for each damage counter on this Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)"),
        ],
        weakness="Darkness",
        catalog_id="sv04-086",
        image="https://assets.tcgdex.net/en/sv/sv04/086/low.webp",
    ),
]:
    _register(card)

_TIME_DISTORTION = (
    "Devolve any number of your Benched Pokémon as many times as you like. "
    "Put each Evolution card removed this way into your hand."
)
_MOUNTAIN_ROASTING = (
    "When you play this Pokémon from your hand to evolve 1 of your Pokémon during your turn, "
    "you may discard the top 3 cards of your opponent's deck."
)
_FREEFLOATING = "If this Pokémon has no Energy attached to it, this Pokémon has no Retreat Cost."
_GRAND_TREE = (
    "You can't have more than 1 ACE SPEC card in your deck. "
    "Once during each player's turn, that player may search their deck for a Stage 1 Pokémon "
    "that evolves from 1 of their Basic Pokémon and put it onto that Pokémon to evolve it. "
    "If that Pokémon was evolved in this way, that player may search their deck for a Stage 2 "
    "Pokémon that evolves from that Pokémon and put it onto that Pokémon to evolve it. "
    "Then, that player shuffles their deck. (Players can't evolve a Basic Pokémon during their "
    "first turn or a Basic Pokémon that was put into play this turn.)"
)
_RESCUE_SCARF = (
    "If the Pokémon this card is attached to is Knocked Out by damage from an attack, "
    "put that Pokémon into your hand. (Discard all cards attached to that Pokémon.)"
)
_DEVOLUTION_SPRAY = (
    "Devolve 1 of your evolved Pokémon and put the highest Stage Evolution card on it into your hand. "
    "(That Pokémon can't evolve this turn.)"
)
_CELEBI_PRISM = _register(
    _pkm(
        "Celebi ◇",
        "Basic",
        ["Grass"],
        90,
        [
            _atk("Time Distortion", ["Colorless"], 0, _TIME_DISTORTION),
            _atk("Leech Seed", ["Grass"], 20, "Heal 20 damage from this Pokémon."),
        ],
        retreat=1,
        catalog_id="sm8-19",
        weakness="Fire",
        set_name="Lost Thunder",
        traits=["prism star"],
    )
)
_CELEBI_PRISM.text = (
    "Prism Star: You can't have more than 1 Prism Star card with the same name in your deck. "
    "If this Pokémon would go to the discard pile, put it in the Lost Zone instead."
)
FALLBACK_BY_NAME["celebi prism star"] = _CELEBI_PRISM
FALLBACK_BY_NAME["celebi prism"] = _CELEBI_PRISM
_register(
    _pkm(
        "Lampent",
        "Stage1",
        ["Fire"],
        70,
        [_atk("Will-O-Wisp", ["Fire", "Colorless"], 20)],
        evolves_from="Litwick",
        retreat=1,
        catalog_id="bw8-22",
        weakness="Water",
        image="https://assets.tcgdex.net/en/bw/bw8/22/low.webp",
        set_name="Plasma Storm",
        abilities=[Ability(name="Freefloating", text=_FREEFLOATING)],
    )
)
_register(
    _pkm(
        "Chandelure",
        "Stage2",
        ["Fire"],
        150,
        [_atk("Heat Blast", ["Fire", "Colorless"], 90)],
        evolves_from="Lampent",
        retreat=2,
        catalog_id="swsh11-026",
        weakness="Water",
        set_name="Lost Origin",
        abilities=[Ability(name="Mountain Roasting", text=_MOUNTAIN_ROASTING)],
    )
)
_register(
    _trn(
        "Grand Tree",
        "stadium",
        _GRAND_TREE,
        catalog_id="sv07-136",
        traits=["ace spec"],
    )
)
_register(
    _trn(
        "Rescue Scarf",
        "tool",
        _RESCUE_SCARF,
        catalog_id="bw6-115",
        image="https://assets.tcgdex.net/en/bw/bw6/115/low.webp",
    )
)
_register(
    _trn(
        "Devolution Spray",
        "item",
        _DEVOLUTION_SPRAY,
        catalog_id="xy12-76",
    )
)

# TWM / CLC Clefable keep the printed name "Clefable" but live under alias keys so they
# do not overwrite Rebel Clash Prankish in FALLBACK_BY_NAME.
_CLEFABLE_TWM = _pkm(
    "Clefable",
    "Stage1",
    ["Psychic"],
    120,
    [
        _atk(
            "Metronome",
            ["Colorless", "Colorless"],
            0,
            "Choose 1 of your opponent's Active Pokémon's attacks and use it as this attack.",
        ),
        _atk("Magical Shot", ["Psychic", "Colorless", "Colorless"], 100),
    ],
    evolves_from="Clefairy",
    catalog_id="sv06-079",
    weakness="Metal",
    retreat=2,
    image="https://assets.tcgdex.net/en/sv/sv06/079/low.webp",
    set_name="Twilight Masquerade",
)
_CLEFABLE_CLC = _pkm(
    "Clefable",
    "Stage1",
    ["Colorless"],
    70,
    [
        _atk(
            "Metronome",
            ["Colorless"],
            0,
            "Choose 1 of your opponent's Active Pokémon's attacks and use it as this attack.",
        ),
        _atk(
            "Minimize",
            ["Colorless", "Colorless"],
            0,
            "During your opponent's next turn, this Pokémon takes 20 less damage from attacks (after applying Weakness and Resistance).",
        ),
    ],
    evolves_from="Clefairy",
    catalog_id="clc-014",
    weakness="Fighting",
    retreat=2,
    resistances=[{"type": "Psychic", "value": "-30"}],
    set_name="Pokémon TCG Classic",
    # Jungle Clefable (base2-1). base1-5 is Clefairy.
    image="https://assets.tcgdex.net/en/base/base2/1/low.webp",
)
FALLBACK_BY_NAME["clefable twm"] = _CLEFABLE_TWM
FALLBACK_BY_NAME["clefable (twilight masquerade)"] = _CLEFABLE_TWM
FALLBACK_BY_NAME["clefable clc"] = _CLEFABLE_CLC
FALLBACK_BY_NAME["clefable (clc 014)"] = _CLEFABLE_CLC
FALLBACK_BY_NAME["clefable cmc 014"] = _CLEFABLE_CLC

_CELEBRATION_TEXT = (
    "If you have exactly 30 cards in your hand, take 2 Prize cards. If you do, shuffle your hand into your deck."
)
_CRAZY_CODE_TEXT = (
    "As often as you like during your turn (before your attack), you may attach a "
    "Special Energy card from your hand to 1 of your Pokémon."
)
_TELEPORTER_TEXT = (
    "Once during your turn, if this Pokémon is in the Active Spot, you may shuffle it "
    "and all attached cards into your deck."
)
_ENRICHING_TEXT = (
    "As long as this card is attached to a Pokémon, it provides Colorless Energy. "
    "When you attach this card from your hand to a Pokémon, draw 4 cards."
)
_SPEED_L_TEXT = (
    "As long as this card is attached to a Pokémon, it provides Lightning Energy. "
    "When you attach this card from your hand to a Lightning Pokémon, draw 2 cards."
)
_DRAW_ENERGY_TEXT = (
    "This card provides Colorless Energy. "
    "When you attach this card from your hand to a Pokémon, draw a card."
)
_FLEET_FOOTED_TEXT = (
    "Once during your turn, if this Pokémon is in the Active Spot, you may draw a card."
)
_LIGHTNING_STREAK_TEXT = "You may switch this Pokémon with 1 of your Benched Pokémon."
_HAND_FLING_TEXT = "This attack does 20 damage for each card in your hand."
_PUZZLE_TEXT = (
    "You may play 2 Puzzle of Time cards at once.\n"
    "• If you played 1 card, look at the top 3 cards of your deck and put them back in any order.\n"
    "• If you played 2 cards, put 2 cards from your discard pile into your hand."
)
_NET_TEXT = (
    "Put 1 of your Pokémon that isn't a Pokémon V or a Pokémon-GX into your hand. "
    "(Discard all attached cards.)"
)
_BTS_TEXT = (
    "Each player may evolve a Pokémon that he or she just played or evolved during that turn."
)
_WALLY_TEXT = (
    "Search your deck for a card that evolves from 1 of your Pokémon (excluding Pokémon-EX) "
    "and put it onto that Pokémon. (This counts as evolving that Pokémon.) Shuffle your deck afterward. "
    "You can use this card during your first turn or on a Pokémon that was put into play this turn."
)
_ABYSSAL_TEXT = (
    "Once during your turn (before your attack), you may draw cards until you have 5 cards in your hand."
)
_JUNK_HUNT_TEXT = "Put 2 Item cards from your discard pile into your hand."
_JUNK_ARM_TEXT = (
    "Discard 2 cards from your hand. Search your discard pile for a Trainer card, show it to your "
    "opponent, and put it in your hand. You can't choose Junk Arm with this effect."
)
_MEMORY_HELIX_TEXT = (
    "This Pokémon can use the attacks of any of your Benched Pokémon. "
    "(You still need the necessary Energy to use each attack.)"
)
_BIG_JUMP_TEXT = (
    "Once during your turn (before your attack), you may return this Pokémon "
    "and all cards attached to it to your hand."
)
_VS_SEEKER_TEXT = "Put a Supporter card from your discard pile into your hand."
_COMPRESSOR_TEXT = "Search your deck for up to 3 cards and discard them. Shuffle your deck afterward."

_register(
    _pkm(
        "Abra",
        "Basic",
        ["Psychic"],
        40,
        [_atk("Psyshot", ["Psychic"], 10)],
        retreat=1,
        catalog_id="sv06-080",
        weakness="Darkness",
        abilities=[Ability(name="Teleporter", text=_TELEPORTER_TEXT)],
        image="https://assets.tcgdex.net/en/sv/sv06/080/low.webp",
        set_name="Twilight Masquerade",
    )
)
_register(
    _pkm(
        "Buneary",
        "Basic",
        ["Colorless"],
        60,
        [
            _atk(
                "Bounce",
                ["Colorless", "Colorless"],
                10,
                "Switch this Pokémon with 1 of your Benched Pokémon.",
            )
        ],
        catalog_id="xy2-84",
        weakness="Fighting",
        image="https://assets.tcgdex.net/en/xy/xy2/84/low.webp",
        set_name="Flashfire",
    )
)
_register(
    _pkm(
        "Lopunny",
        "Stage1",
        ["Colorless"],
        90,
        [
            _atk(
                "Sitdown Bounce",
                ["Colorless", "Colorless", "Colorless"],
                80,
                "Flip a coin. If tails, this Pokémon can't attack during your next turn.",
            )
        ],
        evolves_from="Buneary",
        catalog_id="xy2-85",
        weakness="Fighting",
        abilities=[Ability(name="Big Jump", text=_BIG_JUMP_TEXT)],
        image="https://assets.tcgdex.net/en/xy/xy2/85/low.webp",
        set_name="Flashfire",
    )
)
_register(
    _pkm(
        "Hoppip",
        "Basic",
        ["Grass"],
        30,
        [
            _atk(
                "Flail Around",
                ["Grass"],
                10,
                "Flip 3 coins. This attack does 10 damage times the number of heads.",
            )
        ],
        catalog_id="bw6-1",
        weakness="Fire",
        resistances=[{"type": "Water", "value": "-20"}],
        image="https://assets.tcgdex.net/en/bw/bw6/1/low.webp",
        set_name="Dragons Exalted",
    )
)
_register(
    _pkm(
        "Skiploom",
        "Stage1",
        ["Grass"],
        60,
        [
            _atk(
                "Bullet Seed",
                ["Grass"],
                10,
                "Flip 4 coins. This attack does 10 damage times the number of heads.",
            )
        ],
        evolves_from="Hoppip",
        catalog_id="bw6-2",
        weakness="Fire",
        resistances=[{"type": "Water", "value": "-20"}],
        retreat=0,
        image="https://assets.tcgdex.net/en/bw/bw6/2/low.webp",
        set_name="Dragons Exalted",
    )
)
_register(
    _pkm(
        "Jumpluff",
        "Stage2",
        ["Grass"],
        90,
        [
            _atk(
                "Acrobatics",
                ["Grass"],
                20,
                "Flip 2 coins. This attack does 30 more damage for each heads.",
            )
        ],
        evolves_from="Skiploom",
        catalog_id="bw6-3",
        weakness="Fire",
        resistances=[{"type": "Water", "value": "-20"}],
        retreat=0,
        abilities=[Ability(name="Leave It to the Wind", text=_BIG_JUMP_TEXT)],
        image="https://assets.tcgdex.net/en/bw/bw6/3/low.webp",
        set_name="Dragons Exalted",
    )
)
_register(
    _pkm(
        "Porygon",
        "Basic",
        ["Colorless"],
        50,
        [_atk("Sharpshooting", ["Colorless"], 20)],
        catalog_id="sm10-154",
        weakness="Fighting",
        image="https://assets.tcgdex.net/en/sm/sm10/154/low.webp",
        set_name="Unbroken Bonds",
    )
)
_register(
    _pkm(
        "Porygon2",
        "Stage1",
        ["Colorless"],
        80,
        [_atk("Double Draw", ["Colorless"], 0, "Draw 2 cards.")],
        evolves_from="Porygon",
        catalog_id="sm10-156",
        weakness="Fighting",
        image="https://assets.tcgdex.net/en/sm/sm10/156/low.webp",
        set_name="Unbroken Bonds",
    )
)
_register(
    _pkm(
        "Porygon-Z",
        "Stage2",
        ["Colorless"],
        130,
        [
            _atk(
                "Tantrum",
                ["Colorless", "Colorless", "Colorless"],
                120,
                "This Pokémon is now Confused.",
            )
        ],
        evolves_from="Porygon2",
        catalog_id="sm10-157",
        weakness="Fighting",
        retreat=2,
        abilities=[Ability(name="Crazy Code", text=_CRAZY_CODE_TEXT)],
        image="https://assets.tcgdex.net/en/sm/sm10/157/low.webp",
        set_name="Unbroken Bonds",
    )
)
_register(
    _pkm(
        "Remoraid",
        "Basic",
        ["Water"],
        60,
        [_atk("Water Gun", ["Water"], 10)],
        catalog_id="xy5-32",
        weakness="Grass",
        image="https://assets.tcgdex.net/en/xy/xy5/32/low.webp",
        set_name="Primal Clash",
    )
)
_register(
    _pkm(
        "Octillery",
        "Stage1",
        ["Water"],
        90,
        [_atk("Ink Cannon", ["Water", "Colorless"], 30)],
        evolves_from="Remoraid",
        catalog_id="xy5-33",
        weakness="Grass",
        abilities=[Ability(name="Abyssal Hand", text=_ABYSSAL_TEXT)],
        image="https://assets.tcgdex.net/en/xy/xy5/33/low.webp",
        set_name="Primal Clash",
    )
)
# Dark Explorers 62 is Junk Hunt. Dragons Exalted bw6-62 is Nosepass.
_register(
    _pkm(
        "Sableye",
        "Basic",
        ["Darkness"],
        70,
        [_atk("Junk Hunt", ["Darkness"], 0, _JUNK_HUNT_TEXT)],
        catalog_id="bw5-62",
        weakness="Fighting",
        image="https://assets.tcgdex.net/en/bw/bw5/62/low.webp",
        set_name="Dark Explorers",
    )
)
_GIMMIGHOUL_30TH = _pkm(
    "Gimmighoul",
    "Basic",
    ["Metal"],
    60,
    [_atk("Astonish", ["Colorless"], 10)],
    catalog_id="30th-081",
    weakness="Fire",
    resistances=[{"type": "Grass", "value": "-30"}],
    image="https://assets.tcgdex.net/en/me/30th/081/low.webp",
    set_name="30th Celebration",
)
FALLBACK_BY_NAME["gimmighoul 30th"] = _GIMMIGHOUL_30TH
FALLBACK_BY_NAME["gimmighoul celebration"] = _GIMMIGHOUL_30TH
_register(
    _pkm(
        "Gholdengo",
        "Stage1",
        ["Metal"],
        130,
        [
            _atk("Celebration", ["Metal"], 0, _CELEBRATION_TEXT),
            _atk(
                "Triple Smash",
                ["Metal"],
                50,
                "Flip 3 coins. This attack does 50 damage for each heads.",
            ),
        ],
        evolves_from="Gimmighoul",
        catalog_id="30th-108",
        weakness="Fire",
        resistances=[{"type": "Grass", "value": "-30"}],
        retreat=2,
        image="https://assets.tcgdex.net/en/me/30th/108/low.webp",
        set_name="30th Celebration",
    )
)
_register(
    _pkm(
        "Mew ex",
        "Basic",
        ["Psychic"],
        160,
        [
            _atk(
                "Teleportation Burst",
                ["Psychic"],
                30,
                "You may switch this Pokémon with 1 of your Benched Pokémon.",
            )
        ],
        catalog_id="30th-066",
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        retreat=0,
        abilities=[Ability(name="Memory Helix", text=_MEMORY_HELIX_TEXT)],
        image="https://assets.tcgdex.net/en/me/30th/066/low.webp",
        set_name="30th Celebration",
    )
)
_register(
    _pkm(
        "Igglybuff",
        "Basic",
        ["Colorless"],
        30,
        [
            _atk(
                "Bouncy Circle",
                [],
                0,
                "This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.",
            )
        ],
        catalog_id="30th-120",
        retreat=0,
        image="https://assets.tcgdex.net/en/me/30th/120/low.webp",
        set_name="30th Celebration",
    )
)
_register(
    _pkm(
        "Mime Jr.",
        "Basic",
        ["Psychic"],
        30,
        [
            _atk(
                "Mimed Games",
                [],
                0,
                "Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.",
            )
        ],
        catalog_id="sv04.5-031",
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        retreat=0,
        image="https://assets.tcgdex.net/en/sv/sv04.5/031/low.webp",
        set_name="Paldean Fates",
    )
)
# Call of Legends 47. Printed name is still Mime Jr. The alias keeps Paldean Fates
# as fallback_named("Mime Jr.") for Set M.
_MIME_JR_COL = _pkm(
    "Mime Jr.",
    "Basic",
    ["Psychic"],
    30,
    [
        _atk(
            "Sleepy Lost",
            [],
            0,
            "Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.",
        )
    ],
    retreat=0,
    catalog_id="col1-47",
    image="https://assets.tcgdex.net/en/col/col1/47/low.webp",
    set_name="Call of Legends",
    abilities=[
        Ability(
            name="Sweet Sleeping Face",
            text="As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks.",
        )
    ],
)
FALLBACK_BY_NAME["mime jr. col"] = _MIME_JR_COL
FALLBACK_BY_NAME["sleepy lost"] = _MIME_JR_COL
_register(
    _pkm(
        "Cleffa",
        "Basic",
        ["Psychic"],
        30,
        [
            _atk(
                "Grasping Draw",
                [],
                0,
                "Draw cards until you have 7 cards in your hand.",
            )
        ],
        catalog_id="sv03-080",
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        retreat=0,
        image="https://assets.tcgdex.net/en/sv/sv03/080/low.webp",
        set_name="Obsidian Flames",
    )
)
_ELEKID_SHOT_TEXT = (
    "This attack does 30 damage to 1 of your opponent's Pokémon. "
    "(Don't apply Weakness and Resistance for Benched Pokémon.)"
)
_register(
    _pkm(
        "Elekid",
        "Basic",
        ["Lightning"],
        30,
        [_atk("Crackling Shot", [], 0, _ELEKID_SHOT_TEXT)],
        catalog_id="sv04-059",
        weakness="Fighting",
        retreat=0,
        image="https://assets.tcgdex.net/en/sv/sv04/059/low.webp",
        set_name="Paradox Rift",
    )
)
_register(
    _pkm(
        "Radiant Charizard",
        "Basic",
        ["Fire"],
        160,
        [
            _atk(
                "Combustion Blast",
                ["Fire", "Colorless", "Colorless", "Colorless"],
                250,
                "During your next turn, this Pokémon can't use Combustion Blast.",
            )
        ],
        catalog_id="pgo-011",
        weakness="Water",
        retreat=3,
        abilities=[
            Ability(
                name="Excited Heart",
                text="This Pokémon's attacks cost Colorless less for each Prize card your opponent has taken.",
            )
        ],
        image="https://assets.tcgdex.net/en/pgo/pgo/011/low.webp",
        set_name="Pokémon GO",
    )
)
_register(
    _pkm(
        "Slaking V",
        "Basic",
        ["Colorless"],
        230,
        [
            _atk(
                "Heavy Impact",
                ["Colorless", "Colorless", "Colorless", "Colorless"],
                260,
                "",
            )
        ],
        catalog_id="pgo-058",
        weakness="Fighting",
        retreat=3,
        image="https://assets.tcgdex.net/en/pgo/pgo/058/low.webp",
        set_name="Pokémon GO",
    )
)
_register(
    _pkm(
        "Snorlax",
        "Basic",
        ["Colorless"],
        150,
        [
            _atk(
                "Rolling Tackle",
                ["Colorless", "Colorless", "Colorless"],
                100,
                "",
            )
        ],
        catalog_id="pgo-055",
        weakness="Fighting",
        retreat=4,
        image="https://assets.tcgdex.net/en/pgo/pgo/055/low.webp",
        set_name="Pokémon GO",
    )
)
_register(
    _pkm(
        "Dunsparce",
        "Basic",
        ["Colorless"],
        60,
        [
            _atk(
                "Sudden Flash",
                ["Colorless"],
                10,
                "Your opponent's Active Pokémon is now Paralyzed.",
            )
        ],
        catalog_id="mew-156",
        weakness="Fighting",
        retreat=1,
        image="https://assets.tcgdex.net/en/sv/sv03.5/156/low.webp",
        set_name="151",
    )
)
_register(
    _pkm(
        "Regigigas",
        "Basic",
        ["Colorless"],
        150,
        [
            _atk(
                "Giga Impact",
                ["Colorless", "Colorless", "Colorless", "Colorless", "Colorless"],
                230,
                "During your next turn, this Pokémon can't attack.",
            )
        ],
        catalog_id="crz-113",
        weakness="Fighting",
        retreat=4,
        image="https://assets.tcgdex.net/en/swsh/swsh12.5/113/low.webp",
        set_name="Crown Zenith",
    )
)
_register(
    _pkm(
        "Blissey ex",
        "Stage1",
        ["Colorless"],
        300,
        [
            _atk(
                "Return",
                ["Colorless", "Colorless", "Colorless"],
                180,
                "Draw cards until you have 6 cards in your hand.",
            )
        ],
        catalog_id="twm-134",
        weakness="Fighting",
        retreat=4,
        image="https://assets.tcgdex.net/en/sv/sv06/134/low.webp",
        set_name="Twilight Masquerade",
    )
)
_register(
    _trn(
        "Dimension Valley",
        "stadium",
        "The attacks of each Psychic Pokémon in play (both yours and your opponent's) cost Colorless less.",
        catalog_id="phf-093",
        image="https://assets.tcgdex.net/en/xy/xy4/093/low.webp",
    )
)
_register(
    _pkm(
        "Dodrio",
        "Stage1",
        ["Colorless"],
        100,
        [
            _atk(
                "Ballistic Beak",
                ["Colorless"],
                10,
                "This attack does 30 more damage for each damage counter on this Pokémon.",
            )
        ],
        catalog_id="me01-085",
        weakness="Lightning",
        resistances=[{"type": "Fighting", "value": "-30"}],
        retreat=1,
        image="https://assets.tcgdex.net/en/sv/sv03.5/085/low.webp",
        set_name="151",
    )
)
_register(
    _pkm(
        "Hisuian Zorua",
        "Basic",
        ["Psychic"],
        60,
        [
            _atk("Collect", [], 0, "Draw a card.")
        ],
        catalog_id="lor-075",
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        retreat=1,
        image="https://assets.tcgdex.net/en/swsh/swsh11/075/low.webp",
        set_name="Lost Origin",
    )
)
_register(
    _pkm(
        "Hisuian Zoroark",
        "Stage1",
        ["Psychic"],
        100,
        [
            _atk(
                "Doom Curse",
                [],
                0,
                "At the end of your opponent's next turn, the Defending Pokémon will be Knocked Out.",
            )
        ],
        catalog_id="lor-076",
        weakness="Darkness",
        resistances=[{"type": "Fighting", "value": "-30"}],
        retreat=2,
        image="https://assets.tcgdex.net/en/swsh/swsh11/076/low.webp",
        set_name="Lost Origin",
    )
)
# BREAKpoint 109. BREAKthrough xy8-109 is Axew.
_register(
    _trn(
        "Puzzle of Time",
        "item",
        _PUZZLE_TEXT,
        catalog_id="xy9-109",
        image="https://assets.tcgdex.net/en/xy/xy9/109/low.webp",
    )
)
_register(
    _trn(
        "Scoop Up Net",
        "item",
        _NET_TEXT,
        catalog_id="swsh2-165",
        image="https://assets.tcgdex.net/en/swsh/swsh2/165/low.webp",
    )
)
_register(
    _trn(
        "Junk Arm",
        "item",
        _JUNK_ARM_TEXT,
        catalog_id="hgss4-87",
        image="https://assets.tcgdex.net/en/hgss/hgss4/87/low.webp",
    )
)
_register(
    _trn(
        "Broken Time-Space",
        "stadium",
        _BTS_TEXT,
        catalog_id="pl1-104",
        image="https://assets.tcgdex.net/en/pl/pl1/104/low.webp",
    )
)
_register(
    _trn(
        "Wally",
        "supporter",
        _WALLY_TEXT,
        catalog_id="xy6-94",
        image="https://assets.tcgdex.net/en/xy/xy6/94/low.webp",
    )
)
_register(
    _trn(
        "VS Seeker",
        "item",
        _VS_SEEKER_TEXT,
        catalog_id="xy4-109",
        image="https://assets.tcgdex.net/en/xy/xy4/109/low.webp",
    )
)
_register(
    _trn(
        "Battle Compressor",
        "item",
        _COMPRESSOR_TEXT,
        catalog_id="xy3-92",
        image="https://assets.tcgdex.net/en/xy/xy3/92/low.webp",
    )
)
_ENRICHING = _register(
    Card(
        catalog_id="sv08-191",
        name="Enriching Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_ENRICHING_TEXT,
        image="https://assets.tcgdex.net/en/sv/sv08/191/low.webp",
        set_name="Surging Sparks",
        retreat=0,
    )
)
FALLBACK_BY_NAME["enriching energy"] = _ENRICHING
_SPEED_L = _register(
    Card(
        catalog_id="swsh2-173",
        name="Speed Lightning Energy",
        category="Energy",
        stage="Special",
        types=["Lightning"],
        energy_type="Lightning",
        text=_SPEED_L_TEXT,
        image="https://assets.tcgdex.net/en/swsh/swsh2/173/low.webp",
        set_name="Rebel Clash",
        retreat=0,
    )
)
FALLBACK_BY_NAME["speed lightning energy"] = _SPEED_L
FALLBACK_BY_NAME["speed l energy"] = _SPEED_L
_DRAW_ENERGY = _register(
    Card(
        catalog_id="sm12-209",
        name="Draw Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_DRAW_ENERGY_TEXT,
        image="https://assets.tcgdex.net/en/sm/sm12/209/low.webp",
        set_name="Cosmic Eclipse",
        retreat=0,
    )
)
FALLBACK_BY_NAME["draw energy"] = _DRAW_ENERGY
_register(
    _pkm(
        "Raikou V",
        "Basic",
        ["Lightning"],
        200,
        [
            _atk(
                "Lightning Streak",
                ["Lightning", "Colorless"],
                40,
                _LIGHTNING_STREAK_TEXT,
            )
        ],
        retreat=1,
        catalog_id="swsh9-48",
        weakness="Fighting",
        abilities=[Ability(name="Fleet-Footed", text=_FLEET_FOOTED_TEXT)],
        image="https://assets.tcgdex.net/en/swsh/swsh9/48/low.webp",
        set_name="Brilliant Stars",
    )
)

_AIPOM_PAR = _pkm(
    "Aipom",
    "Basic",
    ["Colorless"],
    60,
    [
        _atk("Filch", ["Colorless"], 0, "Draw a card."),
        _atk("Smack", ["Colorless", "Colorless"], 20),
    ],
    catalog_id="sv04-145",
    weakness="Fighting",
    image="https://assets.tcgdex.net/en/sv/sv04/145/low.webp",
    set_name="Paradox Rift",
)
FALLBACK_BY_NAME["aipom par"] = _AIPOM_PAR
FALLBACK_BY_NAME["aipom paradox"] = _AIPOM_PAR
_register(
    _pkm(
        "Ambipom",
        "Stage1",
        ["Colorless"],
        100,
        [
            _atk("Collect", ["Colorless"], 0, "Draw 2 cards."),
            _atk(
                "Hand Fling",
                ["Colorless", "Colorless", "Colorless"],
                20,
                _HAND_FLING_TEXT,
            ),
        ],
        evolves_from="Aipom",
        catalog_id="sv04-146",
        weakness="Fighting",
        image="https://assets.tcgdex.net/en/sv/sv04/146/low.webp",
        set_name="Paradox Rift",
    )
)


# Bench-shield package for C60 vs Dragapult (printed Standard text).
# Rellor TEF 23 / Rabsca TEF 24: Spherical Shield blocks bench damage AND attack
# effects (Phantom Dive counters). Shaymin DRI 10: Flower Curtain blocks bench
# damage to non-Rule-Box only (not counters). Battle Cage ME02 85: both benches
# ignore counter placement from opp attack/ability effects; damage still taken.
_register(
    _pkm(
        "Rellor",
        "Basic",
        ["Grass"],
        50,
        [_atk("Slight Intrusion", ["Colorless"], 30, "This Pokémon also does 10 damage to itself.")],
        catalog_id="sv05-023",
        weakness="Fire",
        retreat=1,
        set_name="Temporal Forces",
    )
)
_register(
    _pkm(
        "Rabsca",
        "Stage1",
        ["Grass"],
        70,
        [
            _atk(
                "Psychic",
                ["Grass"],
                "10+",
                "This attack does 30 more damage for each Energy attached to your opponent's Active Pokémon.",
            )
        ],
        evolves_from="Rellor",
        catalog_id="sv05-024",
        weakness="Fire",
        retreat=1,
        abilities=[
            Ability(
                name="Spherical Shield",
                text="Prevent all damage from and effects of attacks from your opponent's Pokémon done to your Benched Pokémon.",
            )
        ],
        set_name="Temporal Forces",
    )
)
_register(
    _pkm(
        "Shaymin",
        "Basic",
        ["Grass"],
        80,
        [_atk("Smash Kick", ["Colorless", "Colorless"], 30)],
        catalog_id="sv10-010",
        weakness="Fire",
        retreat=1,
        abilities=[
            Ability(
                name="Flower Curtain",
                text="Prevent all damage done to your Benched Pokémon that don't have a Rule Box by attacks from your opponent's Pokémon. (Pokémon ex, Pokémon V, etc. have Rule Boxes.)",
            )
        ],
        set_name="Destined Rivals",
    )
)
_register(
    _trn(
        "Battle Cage",
        "stadium",
        "Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)",
        catalog_id="me02-085",
        image="https://assets.tcgdex.net/en/me/me02/085/low.webp",
    )
)
# Stellar Crown 131. The bench of 8 exists only while that player has a Tera Pokémon.
_AREA_ZERO_TEXT = (
    "Each player who has any Tera Pokémon in play can have up to 8 Pokémon on their Bench. "
    "If a player no longer has any Tera Pokémon in play, that player discards Pokémon from their Bench until they have 5. "
    "When this card leaves play, both players discard Pokémon from their Bench until they have 5, "
    "and the player who played this card discards first."
)
_register(
    _trn(
        "Area Zero Underdepths",
        "stadium",
        _AREA_ZERO_TEXT,
        catalog_id="sv07-131",
        image="https://assets.tcgdex.net/en/sv/sv07/131/low.webp",
    )
)
# Stellar Crown 128. The first rules sentence is the Tera rule. Unified Beatdown counts every benched Pokémon.
_TERAPAGOS_TERA_TEXT = (
    "As long as this Pokémon is on your Bench, prevent all damage done to this Pokémon by attacks "
    "(both yours and your opponent's)."
)
_register(
    _pkm(
        "Terapagos ex",
        "Basic",
        ["Colorless"],
        230,
        [
            _atk(
                "Unified Beatdown",
                ["Colorless", "Colorless"],
                "30×",
                "If you go second, you can't use this attack during your first turn. "
                "This attack does 30 damage for each of your Benched Pokémon.",
            ),
            _atk(
                "Crown Opal",
                ["Grass", "Water", "Lightning"],
                180,
                "During your opponent's next turn, prevent all damage done to this Pokémon by attacks "
                "from Basic non-Colorless Pokémon.",
            ),
        ],
        catalog_id="sv07-128",
        weakness="Fighting",
        retreat=2,
        abilities=[Ability(name="Tera", text=_TERAPAGOS_TERA_TEXT)],
        image="https://assets.tcgdex.net/en/sv/sv07/128/low.webp",
        set_name="Stellar Crown",
    )
)
_register(
    _trn(
        "Moonlight Stadium",
        "stadium",
        "The Retreat Cost for each Psychic and Darkness Pokémon (both yours and your opponent's) is 0.",
        catalog_id="dp4-100",
        image="https://assets.tcgdex.net/en/dp/dp4/100/low.webp",
    )
)
# Surging Sparks 76. Basic ex, so Nest Ball can bench it. Skyliner is the
# retreat line; Eon Blade is printed and is not the Party closer.
_register(
    _pkm(
        "Latias ex",
        "Basic",
        ["Psychic"],
        210,
        [
            _atk(
                "Eon Blade",
                ["Psychic", "Psychic", "Colorless"],
                200,
                "During your next turn, this Pokémon can't attack.",
            )
        ],
        catalog_id="sv08-076",
        weakness="Darkness",
        retreat=2,
        abilities=[
            Ability(
                name="Skyliner",
                text="Your Basic Pokémon in play have no Retreat Cost.",
            )
        ],
        resistances=[{"type": "Fighting", "value": "-30"}],
        image="https://assets.tcgdex.net/en/sv/sv08/076/low.webp",
        set_name="Surging Sparks",
    )
)
# Plasma Blast 60. Stellar Guidance searches a Supporter only when this
# Basic is played from the hand onto the Bench.
_STELLAR_GUIDANCE = (
    "When you play this Pokémon from your hand onto your Bench, you may search your deck "
    "for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward."
)
_register(
    _pkm(
        "Jirachi-EX",
        "Basic",
        ["Metal"],
        90,
        [
            _atk(
                "Hypnostrike",
                ["Metal", "Colorless", "Colorless"],
                60,
                "Both this Pokémon and the Defending Pokémon are now Asleep.",
            )
        ],
        catalog_id="bw10-60",
        weakness="Fire",
        retreat=1,
        abilities=[Ability(name="Stellar Guidance", text=_STELLAR_GUIDANCE)],
        resistances=[{"type": "Psychic", "value": "-20"}],
        image="https://assets.tcgdex.net/en/bw/bw10/60/low.webp",
        set_name="Plasma Blast",
    )
)

# Chris Brewer Lucario Hariyama prints. Texts are the pokemontcg.io English sentences.
_register(
    _pkm(
        "Riolu",
        "Basic",
        ["Fighting"],
        80,
        [
            _atk(
                "Accelerating Stab",
                ["Fighting"],
                30,
                "During your next turn, this Pokémon can't use Accelerating Stab.",
            )
        ],
        catalog_id="me1-76",
        weakness="Psychic",
        retreat=2,
        image="https://images.pokemontcg.io/me1/76.png",
        set_name="Mega Evolution",
    )
)
_register(
    _pkm(
        "Mega Lucario ex",
        "Stage1",
        ["Fighting"],
        340,
        [
            _atk(
                "Aura Jab",
                ["Fighting"],
                130,
                "Attach up to 3 Basic Fighting Energy cards from your discard pile to your Benched Pokémon in any way you like.",
            ),
            _atk(
                "Mega Brave",
                ["Fighting", "Fighting"],
                270,
                "During your next turn, this Pokémon can't use Mega Brave.",
            ),
        ],
        evolves_from="Riolu",
        catalog_id="me1-77",
        weakness="Psychic",
        retreat=2,
        image="https://images.pokemontcg.io/me1/77.png",
        set_name="Mega Evolution",
    )
)
_register(
    _pkm(
        "Makuhita",
        "Basic",
        ["Fighting"],
        80,
        [
            _atk("Corkscrew Punch", ["Fighting"], 10),
            _atk("Confront", ["Fighting", "Fighting"], 30),
        ],
        catalog_id="me1-72",
        weakness="Psychic",
        retreat=2,
        image="https://images.pokemontcg.io/me1/72.png",
        set_name="Mega Evolution",
    )
)
_register(
    _pkm(
        "Hariyama",
        "Stage1",
        ["Fighting"],
        150,
        [
            _atk(
                "Wild Press",
                ["Fighting", "Fighting", "Fighting"],
                210,
                "This Pokémon also does 70 damage to itself.",
            )
        ],
        evolves_from="Makuhita",
        catalog_id="me1-73",
        weakness="Psychic",
        retreat=3,
        abilities=[
            Ability(
                name="Heave-Ho Catcher",
                text=(
                    "Once during your turn, when you play this Pokémon from your hand to evolve "
                    "1 of your Pokémon, you may use this Ability. Switch in 1 of your opponent's "
                    "Benched Pokémon to the Active Spot."
                ),
            )
        ],
        image="https://images.pokemontcg.io/me1/73.png",
        set_name="Mega Evolution",
    )
)
_register(
    _pkm(
        "Lunatone",
        "Basic",
        ["Fighting"],
        110,
        [_atk("Power Gem", ["Fighting", "Fighting"], 50)],
        catalog_id="me1-74",
        weakness="Grass",
        retreat=1,
        abilities=[
            Ability(
                name="Lunar Cycle",
                text=(
                    "Once during your turn, if you have Solrock in play, you may discard a Basic "
                    "Fighting Energy card from your hand in order to use this Ability. Draw 3 cards. "
                    "You can't use more than 1 Lunar Cycle Ability each turn."
                ),
            )
        ],
        image="https://images.pokemontcg.io/me1/74.png",
        set_name="Mega Evolution",
    )
)
_register(
    _pkm(
        "Solrock",
        "Basic",
        ["Fighting"],
        110,
        [
            _atk(
                "Cosmic Beam",
                ["Fighting"],
                70,
                "If you don't have Lunatone on your Bench, this attack does nothing. This attack's damage isn't affected by Weakness or Resistance.",
            )
        ],
        catalog_id="me1-75",
        weakness="Grass",
        retreat=1,
        image="https://images.pokemontcg.io/me1/75.png",
        set_name="Mega Evolution",
    )
)
_register(
    _trn(
        "Fighting Gong",
        "item",
        "Search your deck for a Basic Fighting Energy card or a Basic Fighting Pokémon, reveal it, and put it into your hand. Then, shuffle your deck.",
        catalog_id="me1-116",
        image="https://images.pokemontcg.io/me1/116.png",
    )
)
_register(
    _trn(
        "Premium Power Pro",
        "item",
        "During this turn, attacks used by your Fighting Pokémon do 30 more damage to your opponent's Active Pokémon (before applying Weakness and Resistance).",
        catalog_id="me1-124",
        image="https://images.pokemontcg.io/me1/124.png",
    )
)
_register(
    _trn(
        "Air Balloon",
        "tool",
        "The Retreat Cost of the Pokémon this card is attached to is [C][C] less.",
        catalog_id="me1-166",
        image="https://images.pokemontcg.io/me1/166.png",
    )
)
_register(
    _trn(
        "Gravity Mountain",
        "stadium",
        "Each Stage 2 Pokémon in play (both yours and your opponent's) gets -30 HP.",
        catalog_id="sv8-177",
        image="https://images.pokemontcg.io/sv8/177.png",
    )
)
_register(
    _trn(
        "Team Rocket's Petrel",
        "supporter",
        "Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.",
        catalog_id="sv10-176",
        image="https://images.pokemontcg.io/sv10/176.png",
    )
)
_register(
    _trn(
        "Wally's Compassion",
        "supporter",
        "Heal all damage from 1 of your Mega Evolution Pokémon ex. If you healed any damage in this way, put all Energy attached to that Pokémon into your hand.",
        catalog_id="me1-132",
        image="https://images.pokemontcg.io/me1/132.png",
    )
)
# Riku Kudo, Limitless 29462. Mega Starmie keeps normal evolution timing.
_register(
    _pkm(
        "Staryu",
        "Basic",
        ["Water"],
        70,
        [_atk("Water Gun", ["Water"], 20)],
        retreat=1,
        weakness="Lightning",
        catalog_id="me03-020",
        image="https://assets.tcgdex.net/en/me/me03/020/low.webp",
        set_name="Perfect Order",
    )
)
_register(
    _pkm(
        "Mega Starmie ex",
        "Stage1",
        ["Water"],
        330,
        [
            _atk(
                "Jetting Blow",
                ["Water"],
                120,
                "This attack also does 50 damage to 1 of your opponent's Benched Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)",
            ),
            _atk(
                "Nebula Beam",
                ["Colorless", "Colorless", "Colorless"],
                210,
                "This attack's damage isn't affected by Weakness or Resistance, or by any effects on your opponent's Active Pokémon.",
            ),
        ],
        evolves_from="Staryu",
        retreat=2,
        weakness="Lightning",
        catalog_id="me03-021",
        image="https://assets.tcgdex.net/en/me/me03/021/low.webp",
        set_name="Perfect Order",
    )
)
_register(
    _pkm(
        "Snorunt",
        "Basic",
        ["Water"],
        70,
        [_atk("Chilly", ["Water"], 10)],
        retreat=1,
        weakness="Metal",
        catalog_id="me02.5-046",
        image="https://assets.tcgdex.net/en/me/me02.5/046/low.webp",
        set_name="Ascended Heroes",
    )
)
_register(
    _pkm(
        "Mega Froslass ex",
        "Stage1",
        ["Water"],
        310,
        [
            _atk(
                "Resentful Refrain",
                ["Water"],
                50,
                "This attack does 50 damage for each card in your opponent's hand.",
            ),
            _atk(
                "Absolute Snow",
                ["Water", "Colorless", "Colorless"],
                150,
                "Your opponent's Active Pokémon is now Asleep.",
            ),
        ],
        evolves_from="Snorunt",
        retreat=1,
        weakness="Metal",
        catalog_id="me02.5-047",
        image="https://assets.tcgdex.net/en/me/me02.5/047/low.webp",
        set_name="Ascended Heroes",
    )
)
_register(
    _pkm(
        "Froslass",
        "Stage1",
        ["Water"],
        90,
        [_atk("Frost Smash", ["Water", "Colorless"], 60)],
        evolves_from="Snorunt",
        retreat=1,
        weakness="Metal",
        catalog_id="sv06-053",
        image="https://assets.tcgdex.net/en/sv/sv06/053/low.webp",
        set_name="Twilight Masquerade",
        abilities=[
            Ability(
                name="Freezing Shroud",
                text=(
                    "During Pokémon Checkup, put 1 damage counter on each Pokémon that has an Ability "
                    "(both yours and your opponent's), except any Froslass."
                ),
            )
        ],
    )
)
_register(
    _pkm(
        "Dudunsparce ex",
        "Stage1",
        ["Colorless"],
        270,
        [
            _atk(
                "Tenacious Tail",
                ["Colorless"],
                60,
                "This attack does 60 damage for each of your opponent's Pokémon ex in play.",
            ),
            _atk(
                "Destructive Drill",
                ["Colorless", "Colorless", "Colorless"],
                150,
                "This attack's damage isn't affected by any effects on your opponent's Active Pokémon.",
            ),
        ],
        evolves_from="Dunsparce",
        retreat=3,
        weakness="Fighting",
        catalog_id="sv09-121",
        image="https://assets.tcgdex.net/en/sv/sv09/121/low.webp",
        set_name="Journey Together",
    )
)
_register(
    _pkm(
        "Yveltal",
        "Basic",
        ["Darkness"],
        110,
        [
            _atk(
                "Clutch",
                ["Darkness"],
                20,
                "During your opponent's next turn, the Defending Pokémon can't retreat.",
            ),
            _atk("Dark Feather", ["Darkness", "Darkness", "Colorless"], 110),
        ],
        retreat=0,
        weakness="Lightning",
        catalog_id="me01-088",
        image="https://assets.tcgdex.net/en/me/me01/088/low.webp",
        set_name="Mega Evolution",
    )
)
_register(
    _trn(
        "Hilda",
        "supporter",
        "Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.",
        catalog_id="sv10.5w-084",
        image="https://assets.tcgdex.net/en/sv/sv10.5w/084/low.webp",
    )
)
_register(
    _trn(
        "Lucian",
        "supporter",
        "Each player shuffles their hand and puts it on the bottom of their deck. If either player put any cards on the bottom of their deck in this way, each player flips a coin. If heads, that player draws 6 cards. If tails, they draw 3 cards.",
        catalog_id="sv06-157",
        image="https://assets.tcgdex.net/en/sv/sv06/157/low.webp",
    )
)
_register(
    _trn(
        "Surfing Beach",
        "stadium",
        "Once during each player's turn, that player may switch their Active {W} Pokémon with 1 of their Benched {W} Pokémon.",
        catalog_id="me04-114",
        image="https://assets.tcgdex.net/en/me/me04/114/low.webp",
    )
)
_register(
    Card(
        catalog_id="sv10.5b-086",
        name="Prism Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=(
            "As long as this card is attached to a Pokémon, it provides {C} Energy.\n\n"
            "If this card is attached to a Basic Pokémon, this card provides every type of Energy but provides only 1 Energy at a time."
        ),
        image="https://assets.tcgdex.net/en/sv/sv10.5b/086/low.webp",
        set_name="White Flare",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv06-167",
        name="Legacy Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=(
            "As long as this card is attached to a Pokémon, it provides every type of Energy but provides only 1 Energy at a time.\n\n"
            "If the Pokémon this card is attached to is Knocked Out by damage from an attack from your opponent's Pokémon, "
            "that player takes 1 fewer Prize card. This effect of your Legacy Energy can't be applied more than once per game."
        ),
        image="https://assets.tcgdex.net/en/sv/sv06/167/low.webp",
        set_name="Twilight Masquerade",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="me04-084",
        name="Bubbly Water Energy",
        category="Energy",
        stage="Special",
        types=["Water"],
        energy_type="Water",
        text=(
            "As long as this card is attached to a Pokémon, it provides {W} Energy.\n\n"
            "The {W} Pokémon this card is attached to recovers from all Special Conditions and can't be affected by any Special Conditions."
        ),
        image="https://assets.tcgdex.net/en/me/me04/084/low.webp",
        set_name="Chaos Rising",
        retreat=0,
    )
)


def build_g30_deck() -> list[Card]:
    """Ambipom PAR 146 closer; Aipom uses the Paradox Rift print, not Lost Origin."""
    out: list[Card] = []
    for name in SET_G30_NAMES:
        if name == "Aipom":
            out.append(fallback_named("aipom par"))
        else:
            out.append(fallback_named(name))
    return out


# 151 / MEW 035 keeps the printed name "Clefairy" so it shares the 4-of cap
# with LOR 62 Moon-Watching Party. Alias keys so it does not overwrite Party.
_CLEFAIRY_MEW = _pkm(
    "Clefairy",
    "Basic",
    ["Psychic"],
    60,
    [
        _atk(
            "Moon-Viewing Invitation",
            ["Psychic"],
            0,
            "Search your deck for up to 3 Clefairy and put them onto your Bench. Then, shuffle your deck.",
        ),
        _atk("Smack", ["Psychic", "Colorless"], 20),
    ],
    catalog_id="sv03.5-035",
    weakness="Metal",
    retreat=1,
    set_name="151",
)
FALLBACK_BY_NAME["clefairy mew"] = _CLEFAIRY_MEW
FALLBACK_BY_NAME["clefairy 151"] = _CLEFAIRY_MEW
FALLBACK_BY_NAME["clefairy invitation"] = _CLEFAIRY_MEW
FALLBACK_BY_NAME["clefairy mew 035"] = _CLEFAIRY_MEW

# Set B carpet Pikachu: Tail Whap / Thunder Shock.
_register(_pkm(
    "Pikachu",
    "Basic",
    ["Lightning"],
    60,
    [
        _atk("Tail Whap", ["Colorless"], 10),
        _atk(
            "Thunder Shock",
            ["Lightning", "Colorless"],
            20,
            "Flip a coin. If heads, your opponent's Active Pokémon is now Paralyzed.",
        ),
    ],
    catalog_id="sm3-40",
    weakness="Fighting",
    image="https://assets.tcgdex.net/en/sm/sm3/40/low.webp",
))

# Set A carpet Pikachu (traded to B): Nuzzle / Volt Tackle.
FALLBACK_BY_NAME["pikachu-nuzzle"] = _pkm(
    "Pikachu",
    "Basic",
    ["Lightning"],
    60,
    [
        _atk(
            "Nuzzle",
            ["Lightning"],
            0,
            "Flip a coin. If heads, your opponent's Active Pokémon is now Paralyzed.",
        ),
        _atk(
            "Volt Tackle",
            ["Lightning", "Lightning", "Colorless"],
            70,
            "This Pokémon does 10 damage to itself.",
        ),
    ],
    catalog_id="sm12-66",
    weakness="Fighting",
    image="https://assets.tcgdex.net/en/sm/sm12/66/low.webp",
)

# Carpet Set H: Destined Rivals Team Rocket's Zapdos (printed name is not Zapdos).
_register(_pkm(
    "Team Rocket's Zapdos",
    "Basic",
    ["Lightning"],
    120,
    [
        _atk(
            "Jamming Wing",
            ["Colorless", "Colorless"],
            30,
            "You may move an Energy from your opponent's Active Pokémon to 1 of their Benched Pokémon.",
        ),
        _atk(
            "Wicked Thunder",
            ["Lightning", "Colorless", "Colorless"],
            60,
            "If this Pokémon has any Team Rocket's Energy attached, this attack does 60 more damage.",
        ),
    ],
    catalog_id="sv10-070",
    weakness="Lightning",
    image="https://assets.tcgdex.net/en/sv/sv10/070/low.webp",
    resistances=[{"type": "Fighting", "value": "-30"}],
))

# Carpet Set H: Paradox Rift Zekrom — Hidden Fates sm3.5-35 has no TCGDex picture.
_register(_pkm(
    "Zekrom",
    "Basic",
    ["Lightning"],
    130,
    [
        _atk(
            "Crushing Short",
            ["Lightning"],
            20,
            "Before doing damage, discard all Pokémon Tools from your opponent's Active Pokémon.",
        ),
        _atk(
            "Raging Thunder",
            ["Lightning", "Lightning", "Colorless"],
            130,
            "This attack also does 40 damage to 1 of your Benched Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)",
        ),
    ],
    catalog_id="sv04-066",
    weakness="Fighting",
    image="https://assets.tcgdex.net/en/sv/sv04/066/low.webp",
))

# Set G carpet Starly: Brilliant Stars Claw 30 (Set A/F keep Paldea Evolved Flap).
FALLBACK_BY_NAME["starly-claw"] = _pkm(
    "Starly",
    "Basic",
    ["Colorless"],
    60,
    [
        _atk(
            "Claw",
            ["Colorless"],
            30,
            "Flip a coin. If tails, this attack does nothing.",
        )
    ],
    weakness="Lightning",
    catalog_id="swsh9-117",
    image="https://assets.tcgdex.net/en/swsh/swsh9/117/low.webp",
    resistances=[{"type": "Fighting", "value": "-30"}],
)

# Set G remaining 90 HP Staravia (Brilliant Stars). Paldea Evolved 80 HP stays the default.
FALLBACK_BY_NAME["staravia-brilliant"] = _pkm(
    "Staravia",
    "Stage1",
    ["Colorless"],
    90,
    [_atk("Wing Attack", ["Colorless", "Colorless"], 50)],
    evolves_from="Starly",
    weakness="Lightning",
    catalog_id="swsh9-118",
    image="https://assets.tcgdex.net/en/swsh/swsh9/118/low.webp",
    resistances=[{"type": "Fighting", "value": "-30"}],
)
FALLBACK_BY_NAME["mime jr"] = FALLBACK_BY_NAME["mime jr."]


# Expanded Raichu / Electrode and the Regidrago control line.
# Attack and Ability sentences are the printed (or mandated) text. Parsers read the numbers.

_ELECTRO_RAIN = (
    "Discard any amount of Lightning Energy from this Pokémon. Then, for each Energy you discarded "
    "in this way, choose 1 of your opponent's Pokémon and do 30 damage to it. (You can choose the "
    "same Pokémon more than once.) This damage isn't affected by Weakness or Resistance."
)
_BUZZAP_THUNDER = (
    "This attack does 60 damage times the amount of Lightning Energy attached to this Pokémon. "
    "If this Pokémon has at least 3 extra Lightning Energy attached to it (in addition to this "
    "attack's cost), your opponent's Active Pokémon is now Paralyzed. Then, discard all Lightning "
    "Energy from this Pokémon."
)
_FLYING_FLIP = (
    "This attack does 40 damage to each of your opponent's Pokémon that has any damage counters on it. "
    "(Don't apply Weakness and Resistance for Benched Pokémon.)"
)
_EXTRA_ENERGY_BOMB = (
    "Once during your turn (before your attack), you may attach up to 5 Energy cards from your discard pile "
    "to your Pokémon, except Pokémon-GX or Pokémon-EX, in any way you like. If you do, this Pokémon "
    "is Knocked Out."
)
_DANCE_OF_THE_ANCIENTS = (
    "Once during your turn (before your attack), if this Pokémon is on your Bench, you may choose 2 of "
    "your Benched Pokémon and attach a Lightning Energy card from your discard pile to each of them. "
    "If you do, discard all cards from this Pokémon and put it in the Lost Zone."
)
_THUNDERCLAP_ZONE = (
    "Each of your Pokémon that has any Lightning Energy attached to it has no Retreat Cost."
)
_FLOATING_ELECTRONS = "If this Pokémon has any Energy attached to it, it has no Retreat Cost."
_SKY_FIELD = (
    "Each player can have 8 Pokémon on his or her Bench. "
    "(When this card leaves play, each player discards Benched Pokémon until he or she has 5 Pokémon "
    "on the Bench. The owner of this card discards first.)"
)
_THUNDER_MOUNTAIN = (
    "The attacks of Lightning Pokémon (both yours and your opponent's) cost Lightning less. "
    "Whenever any player plays an Item or Supporter card from their hand, prevent all effects of that "
    "card done to this Stadium card."
)
_COUNTER_ENERGY = (
    "This card provides Colorless Energy. If you have more Prize cards remaining than your opponent, "
    "and if this card is attached to a Pokémon that isn't a Pokémon-GX or Pokémon-EX, this card provides "
    "every type of Energy but provides only 2 Energy at a time."
)
_TWIN_ENERGY = (
    "As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, "
    "it provides ColorlessColorless Energy. "
    "If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead."
)
_REVERSAL_ENERGY = (
    "As long as this card is attached to a Pokémon, it provides Colorless Energy. If you have more Prize "
    "cards remaining than your opponent, and if this card is attached to an Evolution Pokémon that doesn't "
    "have a Rule Box (Pokémon ex, Pokémon V, etc. have Rule Boxes), this card provides every type of Energy "
    "but provides only 3 Energy at a time."
)
_ACRO_BIKE = (
    "Look at the top 2 cards of your deck and put 1 of them into your hand. Discard the other card."
)
_RESCUE_STRETCHER = (
    "Put a Pokémon from your discard pile into your hand, or put 3 Pokémon from your discard pile into "
    "your deck and shuffle your deck."
)
_SPECIAL_CHARGE = "Shuffle 2 Special Energy cards from your discard pile into your deck."
_COUNTER_GAIN = (
    "If you have more Prize cards remaining than your opponent, the attacks of the Pokémon this card is "
    "attached to cost Colorless less."
)
_FIELD_BLOWER = (
    "You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each."
)
_CHOICE_BAND = (
    "The attacks of the Pokémon this card is attached to do 30 more damage to your opponent's Active "
    "Pokémon-GX or Active Pokémon-EX (before applying Weakness and Resistance)."
)
_GUZMA = (
    "Switch 1 of your opponent's Benched Pokémon with their Active Pokémon. If you do, switch your "
    "Active Pokémon with 1 of your Benched Pokémon."
)
_APEX_DRAGON = (
    "Choose an attack from a Dragon Pokémon in your discard pile and use it as this attack. "
    "(You can't use more than 1 VSTAR Power in a game.)"
)
_TRIFROST = (
    "Discard all Energy from this Pokémon. This attack does 110 damage to 3 of your opponent's Pokémon. "
    "(Don't apply Weakness and Resistance for Benched Pokémon.)"
)
_CELESTIAL_ROAR = (
    "Discard the top 3 cards of your deck. If any Energy cards were discarded in this way, attach them "
    "to this Pokémon."
)
_DRAGON_LASER = (
    "This attack also does 30 damage to 1 of your opponent's Benched Pokémon. "
    "(Don't apply Weakness and Resistance for Benched Pokémon.)"
)
_PATH_TO_THE_PEAK = (
    "Pokémon with a Rule Box in play (both yours and your opponent's) have no Abilities. "
    "(Pokémon V, Pokémon-GX, etc. have Rule Boxes.)"
)
_DOUBLE_DRAGON = (
    "This card can only be attached to Dragon Pokémon. This card provides every type of Energy, but "
    "provides only 2 Energy at a time, only while this card is attached to a Dragon Pokémon. "
    "(If this card is attached to anything other than a Dragon Pokémon, discard this card.)"
)

_register(
    _pkm(
        "Voltorb",
        "Basic",
        ["Lightning"],
        50,
        [
            _atk(
                "Thunder Shock",
                ["Lightning", "Colorless"],
                20,
                "Flip a coin. If heads, your opponent's Active Pokémon is now Paralyzed.",
            )
        ],
        retreat=1,
        catalog_id="sm7-47",
        abilities=[Ability("Floating Electrons", _FLOATING_ELECTRONS)],
        weakness="Fighting",
        set_name="Celestial Storm",
    )
)
_register(
    _pkm(
        "Electrode-GX",
        "Stage1",
        ["Lightning"],
        190,
        [
            _atk("Electro Ball", ["Lightning", "Colorless"], 50),
            _atk("Buzzap Thunder", ["Lightning", "Lightning", "Colorless"], 0, _BUZZAP_THUNDER),
        ],
        evolves_from="Voltorb",
        retreat=1,
        catalog_id="sm7-48",
        abilities=[Ability("Extra Energy Bomb", _EXTRA_ENERGY_BOMB)],
        weakness="Fighting",
        resistances=[{"type": "Metal", "value": "-20"}],
        set_name="Celestial Storm",
    )
)
_register(
    _pkm(
        "Alolan Raichu",
        "Stage1",
        ["Lightning"],
        110,
        [
            _atk("Electro Rain", ["Lightning"], 0, _ELECTRO_RAIN),
            _atk("Electric Ball", ["Lightning", "Colorless", "Colorless"], 90),
        ],
        evolves_from="Pikachu",
        retreat=1,
        catalog_id="sm11-57",
        weakness="Fighting",
        resistances=[{"type": "Metal", "value": "-20"}],
        set_name="Unified Minds",
    )
)
_KOKO = _register(
    _pkm(
        "Tapu Koko ◇",
        "Basic",
        ["Lightning"],
        130,
        [_atk("Flying Flip", ["Lightning", "Colorless"], 0, _FLYING_FLIP)],
        retreat=2,
        catalog_id="sm9-51",
        abilities=[Ability("Dance of the Ancients", _DANCE_OF_THE_ANCIENTS)],
        weakness="Fighting",
        resistances=[{"type": "Metal", "value": "-20"}],
        set_name="Team Up",
    )
)
FALLBACK_BY_NAME["tapu koko prism"] = _KOKO
_register(
    _pkm(
        "Zeraora-GX",
        "Basic",
        ["Lightning"],
        190,
        [
            _atk(
                "Plasma Fists",
                ["Lightning", "Lightning", "Colorless"],
                160,
                "During your next turn, this Pokémon can't attack.",
            )
        ],
        retreat=2,
        catalog_id="sm8-86",
        abilities=[Ability("Thunderclap Zone", _THUNDERCLAP_ZONE)],
        weakness="Fighting",
        resistances=[{"type": "Metal", "value": "-20"}],
        set_name="Lost Thunder",
    )
)
_register(_trn("Sky Field", "stadium", _SKY_FIELD, catalog_id="xy6-89"))
_register(_trn("Thunder Mountain ◇", "stadium", _THUNDER_MOUNTAIN, catalog_id="sm8-191"))
_register(_trn("Acro Bike", "item", _ACRO_BIKE, catalog_id="sm7-123"))
_register(_trn("Rescue Stretcher", "item", _RESCUE_STRETCHER, catalog_id="sm2-130"))
_register(_trn("Special Charge", "item", _SPECIAL_CHARGE, catalog_id="xy11-105"))
_register(_trn("Counter Gain", "tool", _COUNTER_GAIN, catalog_id="sm8-170"))
_register(_trn("Field Blower", "item", _FIELD_BLOWER, catalog_id="sm2-125"))
_register(_trn("Choice Band", "tool", _CHOICE_BAND, catalog_id="sm2-121"))
_register(_trn("Guzma", "supporter", _GUZMA, catalog_id="sm3-115"))
_register(_trn("Path to the Peak", "stadium", _PATH_TO_THE_PEAK, catalog_id="swsh6-148"))
_register(
    _pkm(
        "Regidrago V",
        "Basic",
        ["Dragon"],
        220,
        [
            _atk("Celestial Roar", ["Colorless"], 0, _CELESTIAL_ROAR),
            _atk("Dragon Laser", ["Grass", "Fire"], 130, _DRAGON_LASER),
        ],
        retreat=2,
        catalog_id="swsh12-135",
        weakness="Grass",
        set_name="Silver Tempest",
    )
)
_register(
    _pkm(
        "Regidrago VSTAR",
        "VSTAR",
        ["Dragon"],
        280,
        [_atk("Apex Dragon", ["Grass", "Grass", "Fire"], 0, _APEX_DRAGON)],
        evolves_from="Regidrago V",
        retreat=1,
        catalog_id="swsh12-136",
        weakness="Grass",
        set_name="Silver Tempest",
    )
)
_register(
    _pkm(
        "Kyurem",
        "Basic",
        ["Dragon"],
        130,
        [_atk("Trifrost", ["Water", "Water", "Metal", "Metal", "Colorless"], 0, _TRIFROST)],
        retreat=2,
        catalog_id="sv06.5-047",
        weakness="Grass",
        set_name="Shrouded Fable",
    )
)
_register(
    Card(
        catalog_id="sm4-100",
        name="Counter Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_COUNTER_ENERGY,
        set_name="Crimson Invasion",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="swsh2-174",
        name="Twin Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_TWIN_ENERGY,
        image="https://assets.tcgdex.net/en/swsh/swsh2/174/low.webp",
        set_name="Rebel Clash",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="sv02-192",
        name="Reversal Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_REVERSAL_ENERGY,
        image="https://assets.tcgdex.net/en/sv/sv02/192/low.webp",
        set_name="Paldea Evolved",
        retreat=0,
    )
)
_register(
    Card(
        catalog_id="xy6-97",
        name="Double Dragon Energy",
        category="Energy",
        stage="Special",
        types=["Colorless"],
        energy_type="Colorless",
        text=_DOUBLE_DRAGON,
        set_name="Roaring Skies",
        retreat=0,
    )
)


# Items that enter play as Pokémon and award no Prize when Knocked Out.
# Printed HP that is not inside the sentence lives on the card.
_LILLIES_DOLL = (
    "Play this card as if it were a 30-HP Colorless Basic Pokémon. "
    "At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, "
    "you may discard all cards from it and put it on the bottom of your deck. "
    "This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it."
)
_ROBO_SUBSTITUTE = (
    "Play this card as if it were a 30 HP Colorless Basic Pokémon. "
    "At any time during your turn (before your attack), you may discard this card from play. "
    "This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it."
)
_SNORLAX_DOLL = (
    "If this card is in your hand when you are setting up to play, you may put it face down "
    "in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. "
    "(You can do this only when you are setting up to play.) "
    "At any time during your turn, you may discard this card from play. "
    "This card can't be affected by any Special Conditions and can't retreat. "
    "If this card is Knocked Out, your opponent can't take any Prize cards for it."
)
_CLEFAIRY_DOLL = (
    "Play Clefairy Doll as if it were a Basic Pokémon. While in play, Clefairy Doll counts as a Pokémon "
    "(instead of a Trainer card). Clefairy Doll has no attacks, can't retreat, and can't be Asleep, "
    "Confused, Paralyzed, or Poisoned. If Clefairy Doll is Knocked Out, it doesn't count as a "
    "Knocked Out Pokémon. At any time during your turn before your attack, you may discard Clefairy Doll."
)
_MYSTERIOUS_FOSSIL = (
    "Play Mysterious Fossil as if it were a Basic Pokémon. While in play, Mysterious Fossil counts as a "
    "Colorless Pokémon (as well as a Trainer card). Mysterious Fossil has no attacks of its own, can't "
    "retreat, and can't be affected by any Special Conditions. If Mysterious Fossil is Knocked Out, it "
    "doesn't count as a Knocked Out Pokémon. (Discard it anyway.) At any time during your turn before "
    "your attack, you may discard Mysterious Fossil from play."
)
_ROOT_FOSSIL = (
    "Play Root Fossil as if it were a Basic Pokémon. While in play, Root Fossil counts as a Colorless "
    "Pokémon (as well as a Trainer card). Root Fossil has no attacks of its own, can't retreat, and "
    "can't be affected by any Special Conditions. If Root Fossil is Knocked Out, it doesn't count as a "
    "Knocked Out Pokémon. (Discard it anyway.) At any time during your turn before your attack, you may "
    "discard Root Fossil from play."
)
_CLAW_FOSSIL = (
    "Play Claw Fossil as if it were a Basic Pokémon. While in play, Claw Fossil counts as a Colorless "
    "Pokémon (as well as a Trainer card). Claw Fossil has no attacks of its own, can't retreat, and "
    "can't be affected by any Special Conditions. If Claw Fossil is Knocked Out, it doesn't count as a "
    "Knocked Out Pokémon. (Discard it anyway.) At any time during your turn before your attack, you may "
    "discard Claw Fossil from play."
)


def _proxy_item(name: str, text: str, catalog_id: str, hp: int) -> Card:
    card = _trn(name, "item", text, catalog_id=catalog_id)
    card.hp = hp
    return card


_register(_proxy_item("Lillie's Poké Doll", _LILLIES_DOLL, "sm12-197", 30))
_register(_proxy_item("Robo Substitute", _ROBO_SUBSTITUTE, "xy4-102", 30))
_register(_proxy_item("Snorlax Doll", _SNORLAX_DOLL, "sv04-175", 120))
_register(_proxy_item("Clefairy Doll", _CLEFAIRY_DOLL, "base1-70", 10))
_register(_proxy_item("Mysterious Fossil", _MYSTERIOUS_FOSSIL, "ex12-79", 50))
_register(_proxy_item("Root Fossil", _ROOT_FOSSIL, "ex12-80", 40))
_register(_proxy_item("Claw Fossil", _CLAW_FOSSIL, "ex12-78", 40))
# Phantom Forces 102 prints the full name. The short "Robo Substitute" stays for Mill tests.
_register(_proxy_item("Robo Substitute Team Flare Gear", _ROBO_SUBSTITUTE, "xy4-102", 30))
_register(
    _trn(
        "Dark Patch",
        "item",
        "Attach a basic Darkness Energy card from your discard pile to 1 of your Benched Darkness Pokémon.",
        catalog_id="bw5-93",
        image="https://assets.tcgdex.net/en/bw/bw5/93/low.webp",
    )
)
# Team Up 134. Prism Star. The prize line needs a Darkness Pokémon with Darkness Energy.
# An Item or Supporter cannot affect the Stadium. Another Stadium still replaces it,
# and the replaced card goes to the Lost Zone.
_BLACK_MARKET = (
    "You can't have more than 1 card with the same name in your deck. "
    "If a card would go to the discard pile, put it in the Lost Zone instead. "
    "When a Darkness Pokémon (yours or your opponent's) that has any Darkness Energy attached to it "
    "is Knocked Out by damage from an opponent's attack, that player takes 1 fewer Prize card. "
    "Whenever any player plays an Item or Supporter card from their hand, prevent all effects of that card done to this Stadium card. "
    "This card stays in play when you play it. Discard this card if another Stadium card comes into play. "
    "If another card with the same name is in play, you can't play this card."
)
_register(
    _trn(
        "Black Market",
        "stadium",
        _BLACK_MARKET,
        catalog_id="sm9-134",
        image="https://assets.tcgdex.net/en/sm/sm9/134/low.webp",
    )
)
FALLBACK_BY_NAME["dark market"] = FALLBACK_BY_NAME["black market"]
_register(
    _trn(
        "Cursed Shovel",
        "tool",
        "If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, "
        "discard the top 2 cards of your opponent's deck.",
        catalog_id="swsh2-157",
    )
)
_register(
    _trn(
        "Life Dew",
        "tool",
        "If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.",
        catalog_id="bw9-107",
        image="https://assets.tcgdex.net/en/bw/bw9/107/low.webp",
    )
)
# HeartGold & SoulSilver 17. fallback_named("Cleffa") stays the Obsidian Flames Grasping Draw print.
_CLEFFA_HGSS = _pkm(
    "Cleffa",
    "Basic",
    ["Colorless"],
    30,
    [
        _atk(
            "Eeeeeeek",
            [],
            0,
            "Shuffle your hand into your deck, then draw 6 cards. Cleffa is now Asleep.",
        )
    ],
    retreat=0,
    catalog_id="hgss1-17",
    set_name="HeartGold & SoulSilver",
    abilities=[
        Ability(
            name="Sweet Sleeping Face",
            text="As long as Cleffa is Asleep, prevent all damage done to Cleffa by attacks.",
        )
    ],
)
_CLEFFA_HGSS.image = "https://assets.tcgdex.net/en/hgss/hgss1/17/low.webp"
FALLBACK_BY_NAME["cleffa hgss"] = _CLEFFA_HGSS
# Cosmic Eclipse 168. fallback_named("Igglybuff") stays the Set M Bouncy Circle print.
_SLEEPY_VOICE = (
    "Once during your turn (before your attack), you may flip a coin. "
    "If heads, your opponent's Active Pokémon is now Asleep. "
    "If you use this Ability, your turn ends."
)
_IGGLYBUFF_SLEEPY = _pkm(
    "Igglybuff",
    "Basic",
    ["Colorless"],
    60,
    [],
    retreat=0,
    catalog_id="sm12-168",
    set_name="Cosmic Eclipse",
    abilities=[Ability(name="Sleepy Voice", text=_SLEEPY_VOICE)],
    image="https://assets.tcgdex.net/en/sm/sm12/168/low.webp",
)
FALLBACK_BY_NAME["igglybuff sleepy"] = _IGGLYBUFF_SLEEPY
# Guardians Rising 11. fallback_named("Litwick") stays Lost Origin Kindling Panic.
_FLICKERING_FLAMES = "Your opponent's Active Pokémon is now Asleep."
_LITWICK_FLICKER = _pkm(
    "Litwick",
    "Basic",
    ["Fire"],
    50,
    [_atk("Flickering Flames", ["Fire"], 10, _FLICKERING_FLAMES)],
    retreat=1,
    weakness="Water",
    catalog_id="sm2-11",
    set_name="Guardians Rising",
    image="https://assets.tcgdex.net/en/sm/sm2/11/low.webp",
)
FALLBACK_BY_NAME["litwick flickering"] = _LITWICK_FLICKER
# Dragons Exalted 10. Dig is one Colorless for 10. Heads prevents every effect
# of an attack, including damage, during the opponent's next turn. Retreat is one.
_DIG = (
    "Flip a coin. If heads, prevent all effects of attacks, including damage, "
    "done to this Pokémon during your opponent's next turn."
)
_register(
    _pkm(
        "Nincada",
        "Basic",
        ["Grass"],
        40,
        [_atk("Dig", ["Colorless"], 10, _DIG)],
        retreat=1,
        weakness="Fire",
        catalog_id="bw6-10",
        set_name="Dragons Exalted",
        image="https://assets.tcgdex.net/en/bw/bw6/10/low.webp",
    )
)
_VESSEL_OF_LIFE = (
    "Once during your turn (before your attack), you may discard all cards attached to this Pokémon "
    "and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached "
    "to is Knocked Out, your opponent takes 1 fewer Prize card."
)
_SHEDINJA = _pkm(
    "Shedinja",
    "Stage1",
    ["Psychic"],
    40,
    [
        _atk(
            "Haunt",
            ["Colorless"],
            0,
            "Put 3 damage counters on your opponent's Active Pokémon.",
        )
    ],
    evolves_from="Nincada",
    retreat=1,
    weakness="Darkness",
    catalog_id="sm8-95",
    set_name="Lost Thunder",
    abilities=[Ability(name="Vessel of Life", text=_VESSEL_OF_LIFE)],
)
_SHEDINJA.text = _VESSEL_OF_LIFE
_register(_SHEDINJA)
# Platinum 97. Retreat is zero. Sing is one Colorless and puts the Defending
# Pokémon to sleep. The printed weakness is Lightning +10; weakness_multiplier
# only reads a ×2 value, so the +10 is not applied.
_SING = "The Defending Pokémon is now Asleep."
_RUN_AROUND = "You may switch Swablu with 1 of your Benched Pokémon."
_SWABLU_PL = _pkm(
    "Swablu",
    "Basic",
    ["Colorless"],
    40,
    [
        _atk("Sing", ["Colorless"], 0, _SING),
        _atk("Run Around", ["Colorless"], 10, _RUN_AROUND),
    ],
    retreat=0,
    resistances=[{"type": "Fighting", "value": "-20"}],
    catalog_id="pl1-97",
    set_name="Platinum",
    image="https://assets.tcgdex.net/en/pl/pl1/97/low.webp",
)
_SWABLU_PL.weaknesses = [{"type": "Lightning", "value": "+10"}]
_register(_SWABLU_PL)

_COLORFUL_WHIP = (
    "Reveal any number of Pokémon from your hand, and this attack does 30 damage "
    "for each different type of Pokémon you revealed in this way."
)
_SCOUNDREL_RING = (
    "When you play this Pokémon from your hand onto your Bench, you may search your deck "
    "for up to 3 Pokémon-EX (except for Hoopa-EX), reveal them, and put them into your hand. "
    "Shuffle your deck afterward."
)
_HYPERSPACE_FURY = (
    "Discard 2 Energy attached to this Pokémon. This attack does 100 damage to 1 of your "
    "opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)"
)
_STEAM_UP = (
    "Once during your turn (before your attack), you may discard a Fire Energy card from your hand. "
    "If you do, during this turn, your Basic Fire Pokémon's attacks do 30 more damage to your "
    "opponent's Active Pokémon (before applying Weakness and Resistance)."
)
_TEAMMATES = (
    "You can play this card only if 1 of your Pokémon was Knocked Out during your opponent's last turn. "
    "Search your deck for up to 2 cards and put them into your hand. Shuffle your deck afterward."
)
_POKE_RADAR = (
    "Look at the top 5 cards of your deck, choose as many Pokémon as you like, show them to your "
    "opponent, and put them into your hand. Put the other cards back on top of your deck. "
    "Shuffle your deck afterward."
)
_register(
    _pkm(
        "Kecleon",
        "Basic",
        ["Colorless"],
        90,
        [_atk("Colorful Whip", ["Colorless", "Colorless"], "30×", _COLORFUL_WHIP)],
        retreat=2,
        catalog_id="me06-083",
        weakness="Fighting",
        set_name="Delta Reign",
    )
)
_register(
    _pkm(
        "Druddigon",
        "Basic",
        ["Dragon"],
        120,
        [
            _atk(
                "Shred",
                ["Colorless"],
                40,
                "This attack's damage isn't affected by any effects on your opponent's Active Pokémon.",
            ),
            _atk(
                "Ambush",
                ["Fire", "Water", "Colorless"],
                "90+",
                "Flip a coin. If heads, this attack does 60 more damage.",
            ),
        ],
        retreat=2,
        catalog_id="sv10.5w-071",
        set_name="White Flare",
    )
)
_register(
    _pkm(
        "Hoopa-EX",
        "Basic",
        ["Psychic"],
        170,
        [_atk("Hyperspace Fury", ["Psychic", "Psychic", "Psychic"], 0, _HYPERSPACE_FURY)],
        retreat=2,
        catalog_id="xy7-36",
        abilities=[Ability("Scoundrel Ring", _SCOUNDREL_RING)],
        weakness="Psychic",
        set_name="Ancient Origins",
    )
)
_register(
    _pkm(
        "Volcanion-EX",
        "Basic",
        ["Fire", "Water"],
        180,
        [_atk("Volcanic Heat", ["Fire", "Fire", "Colorless"], 130, "")],
        retreat=3,
        catalog_id="xy11-26",
        abilities=[Ability("Steam Up", _STEAM_UP)],
        weakness="Water",
        set_name="Steam Siege",
    )
)
_register(
    _pkm(
        "M Gardevoir-EX",
        "Mega",
        ["Fairy", "Psychic"],
        210,
        [
            _atk(
                "Despair Ray",
                ["Fairy", "Colorless"],
                "110+",
                "Discard as many of your Benched Pokémon as you like. This attack does 10 more damage for each Benched Pokémon you discarded in this way.",
            )
        ],
        retreat=2,
        catalog_id="xy11-79",
        weakness="Metal",
        set_name="Steam Siege",
        evolves_from="Gardevoir-EX",
    )
)
_register(
    _pkm(
        "M Steelix-EX",
        "Mega",
        ["Metal", "Fighting"],
        240,
        [
            _atk(
                "Canyon Axe",
                ["Metal", "Colorless", "Colorless", "Colorless", "Colorless"],
                160,
                "This attack does 10 damage to each of your opponent's Benched Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)",
            )
        ],
        retreat=4,
        catalog_id="xy11-68",
        weakness="Fire",
        set_name="Steam Siege",
        evolves_from="Steelix-EX",
    )
)
_register(
    _pkm(
        "M Sceptile-EX",
        "Mega",
        ["Grass"],
        220,
        [
            _atk(
                "Jagged Saber",
                ["Grass", "Colorless"],
                100,
                "You may attach up to 2 Grass Energy cards from your hand to your Benched Pokémon in any way you like. If you attached Energy to a Pokémon in this way, heal all damage from that Pokémon.",
            )
        ],
        retreat=2,
        catalog_id="xy7-8",
        weakness="Fire",
        set_name="Ancient Origins",
        evolves_from="Sceptile-EX",
    )
)
_register(
    _pkm(
        "M Manectric-EX",
        "Mega",
        ["Lightning"],
        210,
        [
            _atk(
                "Turbo Bolt",
                ["Lightning", "Colorless"],
                110,
                "Attach 2 basic Energy cards from your discard pile to 1 of your Benched Pokémon.",
            )
        ],
        retreat=0,
        catalog_id="xy4-24",
        weakness="Fighting",
        set_name="Phantom Forces",
        evolves_from="Manectric-EX",
    )
)
_register(
    _pkm(
        "M Tyranitar-EX",
        "Mega",
        ["Darkness"],
        240,
        [
            _atk(
                "Destroyer King",
                ["Darkness", "Darkness", "Colorless", "Colorless"],
                "110+",
                "This attack does 60 more damage for each damage counter on your opponent's Active Pokémon.",
            )
        ],
        retreat=4,
        catalog_id="xy7-43",
        weakness="Fighting",
        set_name="Ancient Origins",
        evolves_from="Tyranitar-EX",
    )
)
_register(
    _pkm(
        "M Latios-EX",
        "Mega",
        ["Dragon"],
        220,
        [
            _atk(
                "Sonic Ace",
                ["Water", "Psychic", "Colorless"],
                0,
                "Discard 2 Energy attached to this Pokémon. This attack does 120 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)",
            )
        ],
        retreat=0,
        catalog_id="xy6-59",
        weakness="Fairy",
        set_name="Roaring Skies",
        evolves_from="Latios-EX",
    )
)
_register(_trn("Teammates", "supporter", _TEAMMATES, catalog_id="xy5-141"))
_register(_trn("Poké Radar", "item", _POKE_RADAR, catalog_id="dp6-133"))

# Boss's Orders replaces one Poké Radar. Seed 20261122, 400 games each seat.
# 60.20% against the 0-copy list at 60.50% (-0.30 pp, gap SE 0.66 pp, -0.45
# combined). The 0-copy list is higher. This lock keeps the one copy. Copies 2
# and 3 are lower, and the copy-4 pass was stopped. See data/lab/kecleon-boss.md.
SET_KECLEON_NAMES = (
    ["Kecleon"] * 4
    + ["Hoopa-EX"] * 2
    + ["Fezandipiti ex"] * 2
    + ["Jirachi-EX"]
    + ["Latias ex"]
    + ["Volcanion-EX"]
    + ["M Gardevoir-EX"]
    + ["M Steelix-EX"]
    + ["M Sceptile-EX"]
    + ["M Manectric-EX"]
    + ["M Tyranitar-EX"]
    + ["M Latios-EX"]
    + ["Double Colorless Energy"] * 4
    + ["Prism Energy"] * 4
    + ["Psychic Energy"] * 3
    + ["Arven"] * 4
    + ["Teammates"] * 4
    + ["Penny"]
    + ["Hilda"]
    + ["Boss's Orders"]
    + ["Poké Radar"] * 3
    + ["Nest Ball"] * 2
    + ["Rescue Scarf"] * 2
    + ["Colress's Tenacity"]
    + ["Scoop Up Net"]
    + ["Night Stretcher"]
    + ["Special Charge"]
    + ["Dual Ball"] * 4
    + ["Luxury Ball"]
    + ["Neutralization Zone"]
    + ["Twin Energy"] * 4
)


def build_kecleon_deck() -> list[Card]:
    return [fallback_named(name) for name in SET_KECLEON_NAMES]


def fallback_named(name: str) -> Card:
    key = name.lower()
    if "telepathic" in key:
        key = "telepathic psychic energy"
    if "double colorless" in key:
        key = "double colorless energy"
    if "boomerang" in key:
        key = "boomerang energy"
    if "enriching" in key:
        key = "enriching energy"
    if "speed lightning" in key or key in {"speed l energy", "speed l"}:
        key = "speed lightning energy"
    if key == "draw energy":
        key = "draw energy"
    if key == "spike energy":
        key = "spiky energy"
    if key in FALLBACK_BY_NAME:
        card = FALLBACK_BY_NAME[key]
        return Card.from_dict(card.to_dict())
    if (
        key.endswith(" energy")
        and "double" not in key
        and "boomerang" not in key
        and "telepathic" not in key
        and "enriching" not in key
        and "speed lightning" not in key
        and "speed l" not in key
        and key != "draw energy"
        and "spiky" not in key
        and key != "spike energy"
    ):
        return _nrg(name.split()[0].title())
    from app.catalog import fallback_card

    return fallback_card(name)


def roast_card(name: str) -> Card:
    """One Celebi Mill card. Litwick is Flickering Flames, not Kindling Panic."""
    if name == "Cleffa":
        return fallback_named("cleffa hgss")
    if name == "Igglybuff":
        return fallback_named("igglybuff sleepy")
    if name == "Litwick":
        return fallback_named("litwick flickering")
    return fallback_named(name)


def build_roast_deck() -> list[Card]:
    """Celebi Mill. Litwick is Guardians Rising Flickering Flames. Pichu is Playground."""
    return [roast_card(name) for name in SET_ROAST_NAMES]


def build_roast_two_forest_deck() -> list[Card]:
    """二森林. Locked 60. Seed id seed-two-forest. The pilot is strategy roast.

    Litwick is Guardians Rising Flickering Flames. Lampent is Plasma Storm
    Freefloating. The deck does not select that spec by itself.
    """
    return [roast_card(name) for name in SET_ROAST_TWO_FOREST_NAMES]


def build_mill_deck() -> list[Card]:
    """Locked Mill 60. Mime Jr. is Sleepy Lost. Cleffa is the HGSS Eeeeeeek print."""
    out: list[Card] = []
    for name in SET_MILL_NAMES:
        if name == "Mime Jr.":
            out.append(fallback_named("mime jr. col"))
        elif name == "Cleffa":
            out.append(fallback_named("cleffa hgss"))
        elif name == "Igglybuff":
            out.append(fallback_named("igglybuff sleepy"))
        else:
            out.append(fallback_named(name))
    return out


def build_doll_deck() -> list[Card]:
    """Locked Doll 60. One Gladion, two Igglybuff, four Darkness Energy.

    Cleffa, Smoochum, and Crushing Hammer are out.

    A Cleffa name still builds the HGSS Eeeeeeek print. Mime Jr. is Call of Legends Sleepy Lost.
    """
    out: list[Card] = []
    for name in SET_DOLL_NAMES:
        if name == "Cleffa":
            out.append(fallback_named("cleffa hgss"))
        elif name == "Mime Jr.":
            out.append(fallback_named("mime jr. col"))
        elif name == "Igglybuff":
            out.append(fallback_named("igglybuff sleepy"))
        else:
            out.append(fallback_named(name))
    return out


def build_fallback_deck(names: list[str]) -> list[Card]:
    return [fallback_named(n) for n in names]
