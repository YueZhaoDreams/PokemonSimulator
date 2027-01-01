from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.engine.models import Card


@dataclass
class StrategySpec:
    name: str
    description: str
    prefer_damage: float = 0.7
    prefer_status: float = 0.3
    bench_fill: float = 0.7
    evolve_asap: float = 0.9
    attach_pokemon_as_energy: float = 0.65
    item_spend: float = 1.0
    self_preserve: float = 0.45
    when: list[dict[str, Any]] = field(default_factory=list)
    hold_as_energy: bool = False
    protect: list[str] = field(default_factory=list)
    search_aces: list[str] = field(default_factory=list)
    status_targets: list[str] = field(default_factory=list)
    backups: list[str] = field(default_factory=list)
    insurance: list[str] = field(default_factory=list)
    insurance_bench: int = 0
    insurance_non_fuel: bool = False
    max_ace_copies: int = 1
    closers: list[str] = field(default_factory=list)
    prefer_chip: bool = False
    # mew_baby: a second Mew ex stays in hand. Bouncy Circle only counts
    # benched Pokémon whose printed maximum HP is 30, and Mew ex retreats for 0.
    one_mew: bool = False
    # Optional attack-coin reflip. None declines it. Mill uses 1: reflip only on 0 or 1 heads.
    reflip_heads_at_most: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "prefer_damage": self.prefer_damage,
            "prefer_status": self.prefer_status,
            "bench_fill": self.bench_fill,
            "evolve_asap": self.evolve_asap,
            "attach_pokemon_as_energy": self.attach_pokemon_as_energy,
            "item_spend": self.item_spend,
            "self_preserve": self.self_preserve,
            "when": [
                dict(clause)
                for clause in (self.when if isinstance(self.when, list) else [])
                if isinstance(clause, dict)
            ],
            "hold_as_energy": self.hold_as_energy,
            "protect": list(self.protect),
            "search_aces": list(self.search_aces),
            "status_targets": list(self.status_targets),
            "backups": list(self.backups),
            "insurance": list(self.insurance),
            "insurance_bench": self.insurance_bench,
            "insurance_non_fuel": self.insurance_non_fuel,
            "max_ace_copies": self.max_ace_copies,
            "closers": list(self.closers),
            "prefer_chip": self.prefer_chip,
            "one_mew": self.one_mew,
            "reflip_heads_at_most": self.reflip_heads_at_most,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | str | None) -> StrategySpec:
        if data is None:
            return STRATEGY_LIBRARY["balanced"]
        if isinstance(data, str):
            key = data.lower().replace(" ", "").replace("_", "-")
            if key in {"gplus", "g-plus"}:
                key = "g"
            found = STRATEGY_LIBRARY.get(key) or STRATEGY_LIBRARY.get(key.replace("-", "_"))
            return found if found is not None else STRATEGY_LIBRARY["balanced"]
        name = (data.get("name") or "custom").lower().replace(" ", "").replace("_", "-")
        if name in {"gplus", "g-plus"}:
            name = "g"
        base = STRATEGY_LIBRARY.get(name) or STRATEGY_LIBRARY.get(name.replace("-", "_")) or STRATEGY_LIBRARY["balanced"]
        merged = base.to_dict()
        merged.update({k: v for k, v in data.items() if v is not None})
        merged["name"] = name if name in STRATEGY_LIBRARY else (data.get("name") or base.name)
        when = merged.get("when")
        if not isinstance(when, list):
            merged["when"] = []
        else:
            merged["when"] = [dict(clause) for clause in when if isinstance(clause, dict)]
        for field in (
            "prefer_damage",
            "prefer_status",
            "bench_fill",
            "evolve_asap",
            "attach_pokemon_as_energy",
            "item_spend",
            "self_preserve",
        ):
            try:
                merged[field] = float(merged[field])
            except (TypeError, ValueError):
                merged[field] = getattr(base, field)
        for field in ("insurance_bench", "max_ace_copies"):
            try:
                merged[field] = int(merged[field])
            except (TypeError, ValueError):
                merged[field] = getattr(base, field)
        merged["one_mew"] = bool(merged.get("one_mew", getattr(base, "one_mew", False)))
        raw_reflip = merged.get("reflip_heads_at_most", None)
        if raw_reflip is None:
            merged["reflip_heads_at_most"] = None
        else:
            try:
                merged["reflip_heads_at_most"] = int(raw_reflip)
            except (TypeError, ValueError):
                merged["reflip_heads_at_most"] = getattr(base, "reflip_heads_at_most", None)
        return cls(**{k: merged[k] for k in cls.__dataclass_fields__})


STRATEGY_LIBRARY = {
    "aggressive": StrategySpec(
        name="aggressive",
        description="Evolve and attach energy to the Active Pokémon, then hit the hardest attack available.",
        prefer_damage=1.0,
        prefer_status=0.15,
        bench_fill=0.45,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.8,
    ),
    "setup": StrategySpec(
        name="setup",
        description="Fill the bench, evolve, and only attack once an attacker is powered.",
        prefer_damage=0.55,
        prefer_status=0.2,
        bench_fill=1.0,
        evolve_asap=0.85,
        attach_pokemon_as_energy=0.45,
    ),
    "control": StrategySpec(
        name="control",
        description="Prioritize Paralysis, Poison, and Burn. Use Pikachu-style status attacks when the target is a wall.",
        prefer_damage=0.35,
        prefer_status=1.0,
        bench_fill=0.6,
        evolve_asap=0.7,
        attach_pokemon_as_energy=0.7,
        status_targets=["Dondozo", "Wailmer", "Tinkaton", "Tsareena"],
        protect=["Pikachu"],
    ),
    "balanced": StrategySpec(
        name="balanced",
        description="Mix setup, energy, and damage. Protect key attackers from being spent as energy.",
        prefer_damage=0.7,
        prefer_status=0.4,
        bench_fill=0.7,
        evolve_asap=0.85,
        attach_pokemon_as_energy=0.6,
        item_spend=1.0,
    ),
    "thrifty": StrategySpec(
        name="thrifty",
        description=(
            "Set A family play: Dondozo is still the Hydro Splash attacker. Play one Starly "
            "and evolve Staravia → Staraptor. Boomerang Energy pays Colorless and returns "
            "after Power Blast discards it. Tailspin Away prevents damage from Basic Pokémon "
            "(Pikachu, Ogerpon, Mewtwo). Water / Metal Basics stay in hand as energy. After "
            "Dondozo is out, bench Orthworm so a single KO does not end the game. Swallow-Up "
            "looks at the printed top N; how many Energy to attach is a decision. Balls hunt "
            "Dondozo."
        ),
        prefer_damage=0.85,
        prefer_status=0.2,
        bench_fill=0.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.9,
        item_spend=0.2,
        self_preserve=0.85,
        hold_as_energy=True,
        protect=["Dondozo", "Starly", "Staravia", "Staraptor"],
        search_aces=["Dondozo"],
        backups=["Orthworm", "Flutter Mane"],
        insurance=["Orthworm"],
        insurance_bench=1,
        insurance_non_fuel=True,
        max_ace_copies=1,
    ),
    "nuzzle": StrategySpec(
        name="nuzzle",
        description=(
            "Set B family play: one Pikachu in play (prefer Volt Tackle). Lightning "
            "Basics stay in hand as energy. Nuzzle or Thunder Shock while charging, "
            "then Volt Tackle into Dondozo's Lightning weakness. Bench two non-Lightning "
            "Pokémon (Wailmer first) so Hydro Splash cannot wipe the board. Call for "
            "Family only fetches Pikachu."
        ),
        prefer_damage=0.85,
        prefer_status=0.7,
        bench_fill=0.0,
        evolve_asap=0.7,
        attach_pokemon_as_energy=0.95,
        item_spend=0.2,
        hold_as_energy=True,
        protect=["Pikachu"],
        search_aces=["Pikachu"],
        status_targets=["Dondozo", "Wailmer", "Orthworm"],
        backups=["Electrike"],
        insurance=["Wailmer", "Sudowoodo", "Relicanth"],
        insurance_bench=2,
        insurance_non_fuel=True,
        max_ace_copies=1,
    ),
    "shock": StrategySpec(
        name="shock",
        description=(
            "Set B Walrein + chip: play one Spheal, evolve Sealeo → Walrein. Water Energy "
            "and Water Basics pay Megaton Fall [W][W] 170, which KOs 160 HP Dondozo. "
            "Frigid Fangs 60 locks Pokémon with 2 or less Energy. Thunder Shock Pikachu "
            "or Electrike chip + paralyze while the line evolves; Nuzzle Pikachu stays "
            "as Lightning energy. Bench Plusle as the leftover closer. One Roselia for "
            "Soothing Scent. Play Energy Search / Retrieval / Trekking Shoes. Two "
            "Fighting sponges so Hydro Splash cannot wipe the board."
        ),
        prefer_damage=0.85,
        prefer_status=0.9,
        bench_fill=0.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.95,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Pikachu", "Plusle", "Roselia", "Spheal", "Sealeo", "Walrein"],
        search_aces=["Pikachu", "Electrike"],
        status_targets=["Dondozo", "Wailmer", "Orthworm"],
        backups=["Electrike"],
        insurance=["Sudowoodo", "Relicanth", "Wailmer"],
        insurance_bench=2,
        insurance_non_fuel=True,
        max_ace_copies=1,
        closers=["Plusle"],
        prefer_chip=True,
    ),
    "party": StrategySpec(
        name="party",
        description=(
            "Set C Clefairy / Mewtwo: vs A/B open on Mewtwo and keep Clefairy mostly as Psychic "
            "Energy (cap 1 vs thrifty, 0 vs shock — Hydro Splash / Thunder Shock prize 60 HP "
            "engines into deck-out). Vs D going-first and going-second scripts, else the Mega wall: "
            "(1) 4 Clefairy + 1 Mewtwo + Belt — Party onto the bench, load [P][P]+Belt on Mewtwo, "
            "sacrifice empty Active Clefairy (1 prize). Going first: one chump then Photon. "
            "Going second: two chumps while Party keeps firing, then Photon. "
            "(2) 3 Clefairy + 2 Mewtwo + Belt + Clefable ex Lunar Zone — support Transfer Charge "
            "2 from discard, free-retreat onto the Belted closer, Photon. Going first also uses "
            "a Clefable/ex Charge fodder. "
            "(3) Going first 2 Clefairy + 2 Mewtwo + Prankish + Clefable ex, only when no more "
            "Clefairy can come down: Party, evolve Prankish to bounce T2 Fighting (Demolish "
            "slips to T6), empty Clefable is the 1-prize KO, support Charge +2 then tanks one "
            "140, then Zone and swap to the full-HP Belted closer for the 2-prize Photon. "
            "(4) Going first 2 Clefairy + 1 Mewtwo + Mega + Clefable ex + Belt, same gate: "
            "evolve the Active Clefairy into Mega (320 HP soaks T4 and T6), evolve Zone after "
            "the first 140, leave Mega for the ex sponge, then Photon from the full-HP closer. "
            "(5) Going second 3 Clefairy + 1 Mewtwo + Mega + Clefable ex + Belt, only when no "
            "fourth Clefairy can come down: T2 Party +3, T3 one empty Clefairy chump, T4 Party "
            "+2 and Mega (soaks T5 and T7), T8 evolve Lunar Zone and switch onto the ex, "
            "T10 Photon from the full-HP Belted closer. "
            "If a third/fourth Clefairy is still in hand or deck, keep assembling 4+1 / 3+2. "
            "If those boards are not assembled, hide behind Mega / Clefable ex and keep one Mewtwo. "
            "Vs Floragato: Party once from Active Clefairy, pay Retreat 2, hide on Mega / ex / "
            "Mewtwo so Slashing Claw 90 (Belt 140) does not farm 60 HP prizes; Photon when it KOs. "
            "Vs Mega Lucario: do not play Mewtwo. Fighting weakness turns Mega Brave 270 into 540. "
            "Evolve and fuel Clefable ex for Wondrous Moon (170 Psychic is 340 into that weakness, "
            "a knockout on 340 HP) and Mega Clefable ex for Shooting Moons. Promote Mewtwo only "
            "when Photon actually KOs. "
            "Vs Dragapult: Party once, hide on a body that still survives Phantom Dive 200 "
            "(full Mega / full Mewtwo / undamaged Clefable ex). Never gift a 120 HP Mega (3 prizes) "
            "or a leftover 60 HP ex. Lunar Zone on a fueled bench Clefairy; Mega only if Mewtwo is "
            "already the second tank. Rebel Clash Clefable Prankish bounces an Energy off the "
            "opponent's Active on evolve (Fighting to slip Demolish; Fire/Psychic can delay Dive). "
            "If a Metronome Clefable is in the list (CLC 014 [C] or TWM [CC]), copy the "
            "opponent's attack we choose — not Mime Jr. Mimed Games (they choose). Keep one "
            "Rebel Clash Prankish. Vs Dragapult: Boss the ex Active, evolve, then Metronome "
            "copies Phantom Dive 200 + 6 bench counters. Do not evolve Metronome as a sponge. "
            "Poké Pad searches a Pokémon without a Rule Box: Clefairy, "
            "Prankish Clefable, or Metronome Clefable on demand, never Clefable ex / Mega / "
            "Mewtwo. Fetch the copy vs Dragapult, Prankish vs Demolish, Clefairy when the "
            "Party engine is short. "
            "After Party, Photon / Wondrous Moon / Shooting Moons chip for whatever they pay "
            "(no sitting out a 170 into 320). Transfer Charge does not stall a payable hit. "
            "Still hide a 60 HP Clefairy that cannot attack. "
            "Battle Cage (3-of) lands before the first Dive vs Dragapult: both benches "
            "ignore counter placement. Rellor/Rabsca and Shaymin are tested but not "
            "locked (fragile 1-1, damage-only). "
            "If Telepathic Psychic Energy is in hand, attach it to a Psychic Pokémon before "
            "Party: the printed from-hand attach benches up to 2 Basic Psychic Pokémon. "
            "Mewtwo ex is Lightning, so it is never a target. Both slots are Clefairy "
            "until the play cap. Latias ex stays for Nest Ball. Party loads Basic Psychic "
            "onto those Clefairy. Party cannot search Telepathic from the deck (it is "
            "Special; it only provides Psychic while attached). "
            "Penny then returns that Basic and every attached card, including Telepathic. "
            "A benched Clefairy promotes and uses Party. The replay is full HP because damage "
            "counters are removed when a Pokémon leaves play. "
            "Double Prankish: Party, evolve Rebel Clash Clefable, return it with Mr. Briney's "
            "Compassion (attachments to hand; not Pokémon-ex), Professor Turo's Scenario "
            "(any Pokémon, discard attachments), or Seeker after a Switch (each player returns "
            "one Bench Pokémon, you first). Promote a Clefairy that was already in play, Party, "
            "and evolve that same Clefable onto it. A Basic put down this turn cannot evolve. "
            "When the opponent has exactly one Benched Pokémon and the Active attack KOs "
            "their Active, play Seeker first: they return that Bench Pokémon, then the KO "
            "leaves no Pokémon in play. If you have a Bench, you return one too, and the "
            "script keeps the Bench Pokémon whose Energy the KO still needs. "
            "Cheren's Care is Colorless only and does not pick up this line. AZ matches Turo. "
            "If Wondrous Patch is in the list, the turn-2 line is: the Active Clefairy "
            "already has one Energy, attach one more from hand, and retreat, discarding "
            "those two. The Benched Clefairy that already has two Psychic Energy comes "
            "Active and uses Moon-Watching Party. Printed Patch attaches one Basic "
            "Psychic Energy from the discard to a Benched Psychic Pokémon, so when that "
            "Clefairy still needs a third Energy to pay for Wonder Storm the Patch lands "
            "before the retreat. If the discard is empty, retreat into a different "
            "Bench Pokémon (that discard is the Patch fuel), then Switch the fueled "
            "Clefairy Active. Ultra Ball can make that fuel instead: keep the Energy "
            "the Active Clefairy still needs for retreat, discard another Basic "
            "Psychic Energy as one of Ultra Ball's two cards, then Patch attaches "
            "it to the Benched Clefairy before the retreat. Wonder Storm is 20 for each Psychic Energy on your "
            "Pokémon: one other Clefairy receiving Party is 80, and more Clefairies add "
            "more. Later copies of the same Patch fuel a Benched Clefable ex or Mega "
            "Clefable ex. "
            "If Latias ex is in the list: bench one. Nest Ball takes it once a Clefairy "
            "is in play. Further Nest Balls can take Mewtwo once that copy is out. "
            "Poffin still takes the ≤70 HP Clefairy, and Clefairy in hand are played "
            "before Mewtwo, so the Demolish 4+1 line still gets its chumps. Printed "
            "Skyliner says your Basic Pokémon in play have no Retreat Cost. Do not "
            "open on the 210 HP body, and do not attach to it ahead of Mewtwo. Eon "
            "Blade can attack if it is forced Active; it is not the closer. "
            "If Lillie's Clefairy ex is in the list: bench one for Fairy Zone so Dragon "
            "Weakness is Psychic ×2; do not open on the 190 HP 2-prize body. "
            "151 Invitation Clefairy (if mixed in) dumps Party engines in one attack when "
            "there is no Switch to rotate Party. One Boss's Orders to pull a prize. "
            "Trainer order: hunt Maximum Belt (Arven before Tool Box), then Hop or "
            "Lillie (until 6, or 8 on your first turn) before Energy Search / Nest. "
            "Boss's Orders to take the last prize(s), or to put Dragapult Active so Metronome "
            "can copy Dive. "
            "Shooting Moons may discard up to 4 Energy cards from hand for 40 more damage "
            "each. When Mega Clefable ex can use that attack and the Energy already in hand "
            "does not knock out and does not fill those 4 discards, Seeker returns one "
            "Benched Pokémon and the Energy that was attached to it. Those cards are in "
            "hand for the discard. One attached Energy is returned only when the discard "
            "knocks out or fills the 4. If Mega is one Energy short of paying, that "
            "Energy is attached first and is not one of the discards. Energy still on "
            "the Active is not a Seeker pile. Two or more are returned when they add at least "
            "two of those discards. A knockout, or filling the 4, brings that Mega Active "
            "first and keeps this Seeker off a different bounce. Cornerstone Stance still "
            "makes the attack deal 0, so that line does not spend Seeker. "
            "If Shooting Moons can KO (hand Energy discards, "
            "not vs Cornerstone Stance), evolve Mega Clefable ex instead of waiting on Photon."
        ),
        prefer_damage=0.95,
        prefer_status=0.1,
        bench_fill=0.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.95,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Clefairy", "Mewtwo ex"],
        search_aces=["Clefairy"],
        closers=["Mewtwo ex"],
        max_ace_copies=3,
    ),
    "demolish": StrategySpec(
        name="demolish",
        description=(
            "Set D Cornerstone Ogerpon: Nest Ball into Ogerpon, T1 Fighting + T2 DCE = Demolish 140. "
            "Bravery Charm to 260 HP. Acerola resets a chipped Ogerpon. Stance blocks Pokémon that have Abilities."
        ),
        prefer_damage=1.0,
        prefer_status=0.05,
        bench_fill=0.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.7,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Cornerstone Mask Ogerpon ex"],
        search_aces=["Cornerstone Mask Ogerpon ex"],
        max_ace_copies=1,
    ),
    "slash": StrategySpec(
        name="slash",
        description=(
            "Set S Grass hunter vs Charm Ogerpon: Nest Wo-Chien ex as the 230 HP Grass "
            "Demolish sponge (no Ability, so Stance does not block). Evolve Sprigatito → "
            "Floragato. Slashing Claw 90 + Maximum Belt 50 = 140, Grass Weakness ×2 = 280 "
            "OHKO. Forest Blast 220 ×2 = 440 is the backup KO. Never end on 60/90 HP into "
            "Demolish — stay on Wo-Chien until a Grass attack KOs this turn. Cap one "
            "Sprigatito and one Wo-Chien in play; extras are Grass energy. ACE SPEC Belt "
            "on Floragato only. Paradox Rift Mewtwo is Lightning and cannot pay Photon here."
        ),
        prefer_damage=1.0,
        prefer_status=0.05,
        bench_fill=0.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.95,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Wo-Chien ex", "Sprigatito", "Floragato"],
        search_aces=["Wo-Chien ex"],
        closers=["Floragato"],
        backups=["Sprigatito"],
        insurance=["Wo-Chien ex"],
        insurance_bench=1,
        max_ace_copies=1,
    ),
    "phantom": StrategySpec(
        name="phantom",
        description=(
            "Set T Dragapult ex: Poffin Dreepy / Budew / Dunsparce. Evolve "
            "Drakloak for Recon Directive (look top N from printed text), Rare Candy "
            "to Dragapult ex when the list has Candy. Fire + Psychic pay Phantom Dive 200 plus 6 bench "
            "counters. Budew Itchy Pollen locks Items. Fezandipiti Flip the Script "
            "draws after a KO. Munkidori Adrena-Brain (printed: Darkness attached, "
            "move up to 3 damage counters) snipes a leftover 60 HP prize. "
            "Meowth ex Last-Ditch Catch searches a Supporter when benched from hand. "
            "Dudunsparce Run Away Draw draws 3 then shuffles itself. "
            "Pidgeot ex Quick Search finds any card (once per turn). Rotom V Instant Charge "
            "draws 3 and ends the turn. Lumineon V Luminous Sign searches a Supporter from hand. "
            "Manaphy Wave Veil blocks attack damage to the Bench. Forest Seal Stone Star Alchemy "
            "is one VSTAR search per game. Counter Catcher gusts when ahead on remaining prizes. "
            "Rosa's Encouragement fuels a Stage 2 from discard when behind on prizes. "
            "Special Red Card puts the opponent to 3 when they have 3 prizes left. "
            "Risky Ruins chips non-Darkness Basics that hit the Bench. "
            "Bump an enemy Battle Cage with Risky Ruins / Collapsed Stadium before Diving. "
            "Do not spend the line as Family Cup energy."
        ),
        prefer_damage=1.0,
        prefer_status=0.15,
        bench_fill=0.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.2,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Dreepy", "Drakloak", "Dragapult ex", "Fezandipiti ex", "Budew", "Munkidori", "Dunsparce", "Dudunsparce", "Meowth ex", "Pidgey", "Pidgeotto", "Pidgeot ex", "Rotom V", "Lumineon V", "Manaphy"],
        search_aces=["Dreepy"],
        closers=["Dragapult ex"],
        backups=["Budew"],
        insurance=["Fezandipiti ex"],
        insurance_bench=1,
        max_ace_copies=1,
    ),
    "carnival": StrategySpec(
        name="carnival",
        description=(
            "Set F Staraptor / Gengar: evolve Starly → Staravia → Staraptor. "
            "Dedicated Water / Psychic / Metal Energy pay attacks (Pokémon are not energy). "
            "Gengar / Scream Tail as Psychic backup. Orthworm as Metal sponge. "
            "Iono shuffles; Nest / Ultra Ball hunt Starly. Switch Cart rotates."
        ),
        prefer_damage=0.95,
        prefer_status=0.2,
        bench_fill=0.0,
        evolve_asap=0.95,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=True,
        protect=[
            "Staraptor",
            "Starly",
            "Staravia",
            "Gengar",
            "Gastly",
            "Haunter",
            "Scream Tail",
            "Orthworm",
        ],
        search_aces=["Starly", "Gastly"],
        closers=["Staraptor", "Gengar"],
        backups=["Orthworm", "Scream Tail"],
        insurance=["Orthworm", "Wailmer"],
        insurance_bench=1,
        insurance_non_fuel=True,
        max_ace_copies=1,
    ),
    "invisible": StrategySpec(
        name="invisible",
        description=(
            "Jungle Mr. Mime wall line: keep Mime Active so ≥30 after W/R is prevented."
        ),
        prefer_damage=0.95,
        prefer_status=0.1,
        bench_fill=0.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.95,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Mr. Mime"],
        search_aces=["Mr. Mime"],
        max_ace_copies=2,
    ),
    "crunch": StrategySpec(
        name="crunch",
        description=(
            "Orthworm vs Charm Ogerpon: Nest Ball Orthworm, Bravery Charm to 190 HP "
            "so one Demolish does not KO. Load Metal Pokémon-as-energy onto Orthworm. "
            "Hop thins toward ≤3 cards. Maximum Belt + Crunch-Time Rush (90+150+50) OHKOs "
            "260 HP Charm Ogerpon. Orthworm has no Ability, so Cornerstone Stance does not block. "
            "Cap one Orthworm in play; extras are Metal fuel."
        ),
        prefer_damage=1.0,
        prefer_status=0.05,
        bench_fill=0.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.95,
        item_spend=1.0,
        hold_as_energy=True,
        protect=["Orthworm"],
        search_aces=["Orthworm"],
        closers=["Orthworm"],
        max_ace_copies=1,
    ),
    "g": StrategySpec(
        name="g",
        description=(
            "Carpet Set G: keep Clefairy Active for Moon-Watching Party, load Psychic, "
            "Wonder Storm. Evolve Ledyba for Glittering Star Pattern and the 1-1-1 Starly line "
            "into Power Blast Staraptor. Darkness on Munkidori for Adrena-Brain. Drayton. "
            "One Clefable ex is Lunar Zone on a bench Clefairy once two are out; the Active stays Party. "
            "Nest Ball fetches Munkidori once a Clefairy is out. "
            "Switch rotates only when a bench attacker should be Active. "
            "SM Lillie draws until 6, or until 8 on your first turn, ahead of "
            "Drayton and Iris. Night Stretcher returns Clefairy, Clefable ex, "
            "Mega, Munkidori, or a Basic Energy. Poké Pad is held until the deck "
            "is missing a piece: Clefairy while fewer than three are in hand or "
            "play, Prankish when two Clefairy are out and the opponent's Active "
            "has an Energy, then Ledyba, Ledian, or Munkidori. Pad cannot take "
            "Clefable ex or Mega. Ultra Ball needs 2 other cards to discard and "
            "pays with a spare Basic Energy before Boss's Orders or a bench Ball. "
            "One Rebel Clash Prankish evolves "
            "onto a bench Clefairy only when the opponent's Active has an Energy "
            "to bounce; the Active Clefairy stays Party. "
            "If Telepathic Psychic Energy is in hand, attach it to a Psychic Pokémon before "
            "Party: the printed from-hand attach benches up to 2 Basic Psychic, then Party "
            "loads Basic Psychic onto those Clefairy. Party cannot search Telepathic from the deck."
        ),
        prefer_damage=0.95,
        prefer_status=0.25,
        bench_fill=0.55,
        evolve_asap=0.95,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=True,
        protect=[
            "Clefairy",
            "Ledyba",
            "Ledian",
            "Starly",
            "Staravia",
            "Staraptor",
            "Mewtwo",
            "Munkidori",
            "Flutter Mane",
            "Misdreavus",
            "Mismagius",
            "Indeedee",
            "Relicanth",
            "Emolga",
            "Trapinch",
            "Hop's Cramorant",
            "Plusle",
            "Iron Boulder",
            "Kecleon",
            "Mega Clefable ex",
            "Clefable ex",
            "Clefable",
            "Tornadus",
            "Oranguru",
        ],
        search_aces=["Clefairy"],
        closers=["Staraptor", "Tornadus", "Mewtwo", "Ledian", "Mismagius", "Hop's Cramorant"],
        backups=["Flutter Mane", "Munkidori", "Dedenne", "Indeedee", "Relicanth", "Plusle", "Oranguru"],
        insurance=["Flutter Mane"],
        insurance_bench=1,
        max_ace_copies=3,
    ),
    "celebration": StrategySpec(
        name="celebration",
        description=(
            "Unlimited 60 Ambipom PAR Hand Fling: Broken Time-Space into Ambipom / "
            "Lopunny; Rare Candy skips Porygon to Porygon-Z. Crazy Code attaches "
            "Enriching Energy and Draw Energy as often as you like. Lopunny FLF Big "
            "Jump returns this Pokémon and all attached cards to the hand — net +4 "
            "with replay + evolve. Scoop Up Net + Puzzle of Time is the discard "
            "fallback. Four Aipom / four Ambipom race 2-prize KOs against 1-prize "
            "Ambipom deaths. Raikou V is the Lightning host: Fleet-Footed draws 1 "
            "while Active; Forest Seal Stone Star Alchemy searches any one card once "
            "per game; Speed Lightning Energy draws 2 only on a Lightning host. Hand "
            "Fling does 20 damage for each card in your hand; attack when that KO's."
        ),
        prefer_damage=0.2,
        prefer_status=0.0,
        bench_fill=0.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=False,
        protect=[
            "Buneary",
            "Lopunny",
            "Porygon",
            "Porygon-Z",
            "Aipom",
            "Ambipom",
            "Raikou V",
        ],
        search_aces=["Buneary", "Porygon", "Aipom", "Raikou V"],
        closers=["Ambipom"],
        backups=["Porygon-Z", "Raikou V"],
        insurance=["Raikou V"],
        insurance_bench=1,
        max_ace_copies=3,
    ),
    "aura": StrategySpec(
        name="aura",
        description=(
            "Mega Lucario ex evolves the turn Riolu is played. Aura Jab (1 Fighting) loads the bench "
            "from discard; Mega Brave is the 270 closer. Lunatone discards a Fighting Energy to draw 3 "
            "while Solrock is in play. Hariyama gusts on evolve. Premium Power Pro adds 30, Gravity Mountain "
            "cuts Stage 2 HP by 30."
        ),
        prefer_damage=1.0,
        prefer_status=0.0,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=False,
        protect=["Mega Lucario ex", "Riolu", "Lunatone", "Solrock"],
        search_aces=["Riolu", "Lunatone", "Solrock", "Makuhita"],
        closers=["Mega Lucario ex", "Hariyama", "Solrock"],
    ),
    "mew_baby": StrategySpec(
        name="mew_baby",
        description=(
            "Mew ex (160 HP) in Active Spot copies benched 30-HP Baby Pokémon attacks for 0 energy: "
            "Igglybuff Bouncy Circle for 30x benched 30-HP, Mime Jr. Mimed Games. "
            "Buddy-Buddy Poffin and Nest Ball swarm 5 babies on bench. Battle Cage prevents bench damage counters. "
            "Manaphy stays in hand until an opposing attack does damage a Benched Pokémon can take. "
            "One copy then takes the last bench slot. Wave Veil prevents that damage. "
            "If Manaphy is in the Active Spot, Penny puts it and all attached cards into the hand, "
            "or one Energy retreats it onto the Bench. "
            "A second Mew ex stays in hand. Bouncy Circle counts only benched Pokémon whose printed maximum HP is 30, "
            "and Mew ex retreats for 0, so the spare is played after the first leaves play. "
            "Night Stretcher recovers KO'd Mew ex or babies. While one Mew ex is in play it takes a Baby first. "
            "Max Potion heals a damaged Mew ex that has no Energy. "
            "When that Mew ex has Energy and the opponent can Knock it Out on the next turn, "
            "Penny puts that Mew ex and all attached cards into your hand, then it is played again. "
            "A Supporter that wins this turn, or an Arven that finds an HP Tool which keeps that Mew ex in play, "
            "is played instead. If Penny is not available, Max Potion still heals that Mew ex and discards the Energy. "
            "Hero's Cape goes on an open Mew ex. Bravery Charm is the other HP tool and stays on Mew ex. "
            "Bursting Balloon goes on a Baby: the printed counters hit the attacker. Babies do not take HP tools. "
            "Eco Arm shuffles 3 Pokémon Tools from the discard pile into the deck once that many are there. "
            "Hero's Cape is taken first, then Bursting Balloon, then Bravery Charm. "
            "Battle Cage is a Stadium, so it is not a Tool and stays in the discard. "
            "Spiky Energy attaches to the Pokémon that will stay Active, even when that Pokémon already has a Tool. "
            "Each attached copy places its own printed counters, so copies stack with each other and with Bursting Balloon. "
            "While the opponent's Active shuts off Rule Box Abilities, a Baby stays Active and Mew ex stays back. "
            "Later, Terapagos ex and Area Zero Underdepths come in for the burst. "
            "The stadium's printed bench limit applies only while a Tera Pokémon is in play. "
            "Bouncy Circle still counts only maximum HP 30. Unified Beatdown counts every benched Pokémon, including Mew ex. "
            "Two Colorless pays that attack. Battle Cage stays up until that burst. "
            "A Stadium whose printed sentence raises the Bench for each player is played before Buddy-Buddy Poffin "
            "when more 30 HP Basics are waiting (in hand, or one held Poffin or Nest Ball would bench them) "
            "than there are open Bench slots, and it is held otherwise. "
            "Battle Cage does not replace that Stadium while the Bench is past its printed size. "
            "When no Mew ex can attack, an Active Baby whose attack only chips and locks Items (Budew, Itchy Pollen) "
            "gives way to a Benched Baby that out-damages it from the Active Spot, "
            "by the printed attack (Igglybuff Bouncy Circle counts every Benched 30 HP Pokémon). "
            "Promotion after a Knock Out follows the same rule. "
            "Boss's Orders and Counter Catcher switch in 1 Benched Pokémon. They are played only when "
            "that Knock Out takes more prizes this turn than the Active Spot already would, "
            "and the pull is the Benched Pokémon whose Knock Out takes the most prizes. "
            "Counter Catcher also needs more Prize cards remaining than the opponent, as printed, "
            "and goes ahead of Boss's Orders so the Supporter stays in hand. "
            "The locked list plays one Elekid and three Battle Cage. "
            "Elekid is one more 30 HP Baby for Bouncy Circle. Its Crackling Shot costs no Energy and does 30 damage "
            "to 1 of the opponent's Pokémon, with no Weakness or Resistance on the Bench, and Mew ex copies it. "
            "Crackling Shot is a finisher. It is used only for an extreme Knock Out: the Knock Out wins the game, "
            "or it takes at least 2 prizes and the Active attack cannot take that many this turn. "
            "A 1-prize Knock Out that does not win the game is not a reason to use it. "
            "The hit, when it is used, takes the Knock Out with the most prizes, the Active Spot first on a tie. "
            "Mew ex copies Crackling Shot and stays Active. "
            "Elekid itself goes Active only when Mew ex cannot use the attack "
            "(a Rule Box lock, or no Mew ex that can attack) and that Knock Out is extreme. "
            "An extreme Knock Out counts as already taken when Boss's Orders and Counter Catcher are weighed, "
            "so they are played only for a bigger one. A Knock Out that is not extreme does not. "
            "Team Rocket's Petrel searches the deck for any Trainer. "
            "An Item, a Pokémon Tool, or a Stadium found that way is played on the same turn. "
            "A Supporter stays in the hand for the next turn. "
            "The collapse is the Trainer this list would play next and does not already hold. "
            "A Stadium is that collapse when its play score says so. "
            "Sky Field, and any other Stadium whose printed sentence raises the Bench, "
            "is taken before Buddy-Buddy Poffin when that sentence adds at least one waiting 30 HP Basic, "
            "and the Stadium is played before the search benches into the new slots. "
            "Area Zero Underdepths is taken when a Tera Pokémon is in play and the burst is ready. "
            "Battle Cage is taken on the score that Stadium already uses. "
            "Then Max Potion when a damaged Mew ex should be healed, "
            "Hero's Cape on an open Mew ex (Bravery Charm when the Cape is not the card to take), "
            "Counter Catcher when that gust takes more prizes this turn and more Prize cards remain than the opponent, "
            "Buddy-Buddy Poffin when a Bench slot and a Basic with 70 HP or less are open, "
            "then Rescue Carrier, Bursting Balloon, Night Stretcher, and Nest Ball on the scores those cards already use. "
            "Next turn's Supporter is Boss's Orders when that gust is real but Counter Catcher cannot be played, "
            "Penny when Manaphy is in the Active Spot, then Arven, Colress once the Benched Pokémon in play "
            "are at least the 7 on Professor's Research, then Iono or Professor's Research. "
            "Iono shuffles the hand into the deck and draws one card per remaining Prize card. "
            "With 5 or fewer cards left in the deck and a hand larger than that draw, Iono is played to keep the deck from running out, "
            "behind only a gust that takes the last Prize, and Petrel takes it for next turn. "
            "Colress shuffles your hand into your deck, then draws a number of cards equal to the number of "
            "Benched Pokémon (both yours and your opponent's). Research discards the hand and draws 7. "
            "Those shuffled cards stay in the deck, so Colress is played once that count is at least 7, "
            "ahead of Research and Iono, and behind a gust, Penny, Poffin, and an Arven that keeps Mew ex in play. "
            "Nest Ball still goes first while an ace is missing and a Bench slot is open. "
            "One or two cards short of that 7, Colress is played only when the hand is large enough that Research would discard it. "
            "Arven is played instead when the collapse is an Item or Tool Arven can fetch, because Arven also takes a second card. "
            "Arven cannot fetch a Stadium, so Petrel still takes that Stadium. "
            "Boss's Orders is played instead when it is already in hand, so Petrel is still there for a later collapse. "
            "While Items are locked, an Item or a Tool is held for the following turn and scores below a Stadium that can be played now. "
            "Junk Arm discards 2 cards from the hand, then puts a Trainer from the discard pile into the hand. "
            "It cannot choose Junk Arm. An Item, a Pokémon Tool, or a Stadium found that way is played on the same turn, "
            "and a Supporter stays in the hand. The Trainer is the one this list would play next and does not already hold, "
            "the same line as Petrel, including Counter Catcher, Hero's Cape, and Bursting Balloon. "
            "Arven cannot fetch a card from the discard pile, so Junk Arm still takes that card. "
            "Junk Arm is an Item, so Arven can still be played that turn and search the deck. "
            "A Night Stretcher found there returns one of the discarded Pokémon. "
            "The discarded cards are Pokémon whose printed HP a Rescue Carrier still in the deck, hand, or discard can take back, "
            "or any other Pokémon a Night Stretcher still there can take back. "
            "A Mew ex is one of those cards only when another Mew ex remains in play or in the hand, and only when that Night Stretcher remains. "
            "Junk Arm is not played when those cards are not in the hand."
        ),
        prefer_damage=0.9,
        prefer_status=0.2,
        bench_fill=1.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        self_preserve=0.5,
        hold_as_energy=False,
        protect=["Mew ex", "Igglybuff", "Manaphy", "Battle Cage"],
        search_aces=["Mew ex", "Igglybuff"],
        closers=["Mew ex"],
        one_mew=True,
    ),
    "starmie": StrategySpec(
        name="starmie",
        description=(
            "Mega Starmie ex evolves from Staryu. Jetting Blow costs one Water Energy, "
            "does 120 to the Active, and also does 50 damage to 1 of the opponent's Benched Pokémon. "
            "Froslass Freezing Shroud places a damage counter on each Pokémon with an Ability during Pokémon Checkup. "
            "Surfing Beach switches the Active Water Pokémon with a Benched Water Pokémon. "
            "Hilda searches an Evolution Pokémon and an Energy card."
        ),
        prefer_damage=1.0,
        prefer_status=0.2,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=False,
        protect=["Mega Starmie ex", "Staryu", "Froslass", "Mega Froslass ex", "Munkidori"],
        search_aces=["Staryu", "Snorunt"],
        closers=["Mega Starmie ex"],
    ),
    "thorns": StrategySpec(
        name="thorns",
        description="Iron Thorns ex stays Active, locks Rule Box Abilities, and chains Volt Cyclone.",
        prefer_damage=1.0,
        bench_fill=0.8,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        closers=["Iron Thorns ex"],
        search_aces=["Iron Thorns ex"],
        protect=["Iron Thorns ex"],
    ),
    "electro_rain": StrategySpec(
        name="electro_rain",
        description=(
            "Electrode-GX Extra Energy Bomb loads a non-GX from the discard, then Alolan Raichu "
            "Electro Rain discards Lightning Energy cards for 30 damage each. Sky Field replaces Battle Cage. "
            "Buzzap Thunder and Flying Flip are damage. Counter Energy and Reversal Energy count as one card."
        ),
        prefer_damage=1.0,
        prefer_status=0.4,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=False,
        protect=[
            "Electrode-GX",
            "Alolan Raichu",
            "Pikachu",
            "Voltorb",
            "Tapu Koko ◇",
            "Zeraora-GX",
            "Sky Field",
        ],
        search_aces=["Pikachu", "Voltorb", "Tapu Koko ◇", "Zeraora-GX"],
        closers=["Alolan Raichu", "Electrode-GX"],
    ),
    "regidrago": StrategySpec(
        name="regidrago",
        description=(
            "Regidrago VSTAR pays Apex Dragon and copies Kyurem's Trifrost from the discard. "
            "Trifrost does 110 damage to 3 Pokémon. Path to the Peak turns off Rule Box Abilities. "
            "Battle Compressor puts Kyurem in the discard."
        ),
        prefer_damage=1.0,
        prefer_status=0.0,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        hold_as_energy=False,
        protect=["Regidrago V", "Regidrago VSTAR", "Kyurem", "Double Dragon Energy", "Path to the Peak"],
        search_aces=["Regidrago V", "Kyurem", "Budew"],
        closers=["Regidrago VSTAR"],
    ),
    "baby": StrategySpec(
        name="baby",
        description="Alias for mew_baby strategy.",
        prefer_damage=0.9,
        prefer_status=0.2,
        bench_fill=1.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        self_preserve=0.5,
        hold_as_energy=False,
        protect=["Mew ex", "Igglybuff", "Manaphy", "Battle Cage"],
        search_aces=["Mew ex", "Igglybuff"],
        closers=["Mew ex"],
        one_mew=True,
    ),
    "mill": StrategySpec(
        name="mill",
        description=(
            "Sisters shell plus one sleep wall. One Pichu, one Mime Jr., "
            "one HeartGold & SoulSilver Cleffa, and one Cosmic Eclipse Igglybuff. "
            "Manaphy is out of this lock. Boss's Orders is out of this lock. "
            "Counter Catcher is out of this lock. Level Ball ×4, Poffin ×3. "
            "One Cursed Shovel attaches to a Pokémon with an empty tool slot. "
            "When that Pokémon is Knocked Out by damage from an opponent's attack, "
            "it discards the top 2 cards of the opponent's deck. The card is an Item, "
            "so playing it does not use the Supporter for the turn. "
            "One Sweet Sleeping Face besides Cleffa is in play. "
            "Cleffa is benched in wall matches, and against bench-damage attacks once Manaphy is in play. "
            "Damage counters such as Phantom Dive ignore Wave Veil, so Cleffa stays in the deck there. "
            "Eeeeeeek is used only when the hand cannot continue Undersea: the attack shuffles "
            "that hand into the deck, draws 6, and leaves Cleffa Asleep. "
            "Survival Brace, when the list has it, attaches to a full-HP Wugtrio. "
            "Junk Arm discards two cards that no longer extend the line and takes a Trainer "
            "from the discard pile. "
            "Playground benches Basics, user first. Sleepy Lost puts the top card of the "
            "opponent's deck in the Lost Zone. The attack leaves that baby Asleep. "
            "Sweet Sleeping Face prevents attack damage while it is Asleep. "
            "Slumbering Forest makes the between-turns sleep check two coins. "
            "Igglybuff's Sleepy Voice flips a coin from the Bench or the Active Spot. "
            "Heads puts the opponent's Active Pokémon to sleep, and that use ends the turn. "
            "Undersea Tunnel, Sleepy Lost, Eeeeeeek, and the first Playground stay ahead of the coin. "
            "The coin replaces those attacks only when the hit ignores effects on the Active, as Demolish does. "
            "A turn with none of those attacks still flips when their hit would land. "
            "One Igglybuff is benched once a Wiglett is already in play or in hand. "
            "Poffin takes it after the wall and the first Wiglett, ahead of a second Wiglett. "
            "Level Ball still finds Wugtrio. "
            "When a list still has Manaphy, it is benched only when an opposing attack does damage to the bench. "
            "Poffin takes that Manaphy and then Cleffa. Level Ball still finds Wugtrio. "
            "The lock has no Rabsca line and no Battle Cage. "
            "Paid Wugtrio retreats up once Undersea Tunnel is paid. "
            "One Lillie's Poké Doll is the no-Prize body in this lock. "
            "Two Wally search the deck for Wugtrio and evolve "
            "Wiglett, including a Wiglett played this turn and the first turn. "
            "Four Level Balls find that Wugtrio. A Nest Ball in hand waits while Wugtrio is still in the deck. "
            "Four Hilda search the deck for an Evolution Pokémon and an Energy card. "
            "Two Lillie's Determination shuffle the hand into the deck and draw 6, "
            "or 8 when exactly 6 Prize cards remain. "
            "Mill takes Wugtrio, and the Energy that pays Undersea: Reversal Energy while more "
            "Prize cards remain, otherwise Ignition Energy, then Double Turbo Energy. "
            "Wally still evolves a Wiglett that can attack this turn. "
            "Hilda is played when that Wugtrio is still in the deck and the Energy is not already in hand. "
            "Level Ball and Poffin stay ahead while no Wiglett is in play or in hand. "
            "Victory Star reflips an attack once when it shows 0 or 1 heads. "
            "Ignition Energy pays Undersea on an Evolution and leaves at the end of the turn. "
            "Reversal Energy stays, and pays three while more Prize cards remain. "
            "Neutralization Zone is the one ACE SPEC. "
            "An Item played as a Pokémon that awards no Prize stalls in front when that "
            "Knock Out would take the last Prize, when the opponent is ahead on Prizes, "
            "or when it is the last Wiglett or Wugtrio."
        ),
        prefer_damage=0.2,
        prefer_status=0.0,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        self_preserve=0.2,
        hold_as_energy=False,
        protect=["Wiglett", "Wugtrio", "Victini", "Pichu", "Mime Jr.", "Slumbering Forest"],
        search_aces=["Wiglett", "Wugtrio"],
        closers=["Wugtrio"],
        reflip_heads_at_most=1,
    ),
    "doll": StrategySpec(
        name="doll",
        description=(
            "Doll lock. Go first. Item dolls are played from the hand onto an open Bench. "
            "Level Ball puts a Pokémon of at most the HP in its sentence into the hand, including Shedinja. "
            "Each Snorlax Doll in the opening hand is benched during setup. "
            "Sweet Sleeping Face stays at two, and none against Demolish. Pichu does not count toward it. "
            "Pichu's Playground is used while the deck holds two or more Basics this list wants and the Bench has room. "
            "While no Mime Jr. is in play or in hand and one is in the discard, Rescue Carrier takes it first, "
            "Arven and Petrel find Rescue Carrier, and a Puzzle of Time pair takes it first. "
            "With three or fewer Pokémon in play, every Basic Pokémon in hand is benched, past the copy caps. "
            "The caps return once a fourth Pokémon is in play. Swablu still waits for the turn it sings. "
            "Battle Cage stays up against spread instead of covering it with Slumbering Forest. "
            "Junk Hunt retrieves Item dolls and skips Snorlax Doll. "
            "Life Dew is the single prize-cut tool. Cleffa is the HeartGold & SoulSilver Eeeeeeek print. "
            "When the deck still has a replayable doll, the hand has fewer than two, and at most two are in play, "
            "Cleffa is benched and Life Dew goes on that Cleffa. "
            "Item dolls can't retreat. Switch swaps one for Cleffa. Otherwise the Active doll is put on the bottom of the deck or discarded by its own sentence, and Cleffa is promoted, only while another Pokémon remains benched. "
            "Cleffa then uses Eeeeeeek, including against Demolish. Junk Hunt stays ahead of that. "
            "Igglybuff's Sleepy Voice flips a coin from the Bench or the Active Spot. "
            "Heads puts the opponent's Active Pokémon to sleep, and that use ends the turn. "
            "Doll spends the attack on that coin only when the hit ignores effects on the Active, as Demolish does. "
            "Eeeeeeek, Energy Antics, Sleepy Lost, and Junk Hunt stay ahead of the coin against every other deck. "
            "A turn with no attack still flips when their hit would land. "
            "The locked list is three Igglybuff, one Switch, four Darkness Energy, one Energy Search, two Slumbering Forest, three Battle Cage, two Rescue Carrier, one Arven, one Team Rocket's Petrel, and four Lillie's Determination. Cleffa, Smoochum, and Crushing Hammer are out. Black Market is out. "
            "Lillie's Poké Doll and Robo Substitute stay at four. "
            "One Supporter is played each turn. Arven searches an Item and a Pokémon Tool: "
            "a doll when the hand has none, then Cursed Shovel or Life Dew. "
            "Team Rocket's Petrel searches one Trainer. The recycle loop comes first, then a Stadium. "
            "Battle Cage is that Stadium against bench damage and Demolish. Against every other deck, "
            "Slumbering Forest is the Stadium when a sleep attack or a sleep ability is about to be used. "
            "Swablu is Platinum 97, retreat zero. Sing costs one Colorless: The Defending Pokémon is now Asleep. "
            "Sleep stops attacks only. Against a list whose attacks mill, damage the Bench, or ignore effects "
            "on the Active, or that plays Boss's Orders, and Swablu is in this list, Sing is the attack. "
            "A Trainer mill such as Handiwork does not turn that line on. "
            "The setup is one Swablu, one Darkness Energy on it, and Slumbering Forest in play; "
            "Arven, Petrel, and the balls go to those first. Swablu stays in hand until the turn it can sing. "
            "When the opponent wakes, Sing is used again; if Mime Jr. is Asleep in front, Switch brings Swablu up, "
            "or Igglybuff's Sleepy Voice flips. While it is Asleep, an awake Mime Jr. uses Sleepy Lost; "
            "otherwise Swablu waits behind a doll, Lillie's Poké Doll first, which goes to the bottom of the deck "
            "when the opponent wakes. "
            "Slumbering Forest stays ahead of Battle Cage on that line while a Forest can still be played. "
            "Against Bench damage or Demolish, Forest goes first only while Swablu can pay Sing; "
            "otherwise Battle Cage stays. "
            "When the opponent's Stadium covers Forest, or no Stadium is up, a Puzzle of Time pair takes Forest back first. "
            "The other Supporter stays in hand. "
            "Lillie's Determination shuffles the hand into the deck and draws 6, or 8 when exactly 6 Prize cards remain. "
            "It is played when the dolls are running out. Handiwork yields on that turn. "
            "Black Market is played for a Sableye that has, or can attach, Darkness Energy. "
            "It does not replace Battle Cage against spread, or Slumbering Forest while a face is Asleep. "
            "With Black Market in play, Life Dew stays off Sableye. "
            "Gladion looks at the face-down Prize cards, puts one into the hand, and is shuffled into the rest. "
            "Doll takes Life Dew when that one copy is prized, "
            "then a Pokémon whose copies are all prized and that this turn will bench or evolve, "
            "then Slumbering Forest when that copy is not already reachable. "
            "On a cage matchup that is only while Swablu can pay Sing. "
            "A Darkness Energy, a replayable doll, Battle Cage, Energy Search, Cursed Shovel, "
            "a Puzzle of Time that completes a pair, Switch, or Handiwork is next, and only when no copy is reachable. "
            "The card that comes to hand is played by the same turn. "
            "The measured pilot is this spec. The deck does not select it by itself."
        ),
        prefer_damage=0.2,
        prefer_status=0.0,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        self_preserve=0.2,
        hold_as_energy=False,
        protect=["Cleffa", "Smoochum", "Mime Jr.", "Sableye", "Manaphy"],
        search_aces=[],
        closers=[],
    ),
    "roast": StrategySpec(
        name="roast",
        description=(
            "Celebi ◇ Time Distortion with four Guardians Rising Litwick. "
            "Flickering Flames costs one Fire Energy and does 10 damage. "
            "The printed sentence is: Your opponent's Active Pokémon is now Asleep. "
            "Lampent is Plasma Storm Freefloating: no Energy means retreat 0. "
            "Chandelure is Lost Origin Mountain Roasting: evolving it from the hand "
            "discards the top 3 cards of the opponent's deck. "
            "Pichu is HeartGold & SoulSilver Playground and benches Litwick, then Celebi ◇. "
            "Dawn searches the deck for a Basic Pokémon, a Stage 1 Pokémon, and a Stage 2 "
            "Pokémon and puts them into the hand. "
            "Evolution Incense searches the deck for one Evolution Pokémon. "
            "Roast takes Chandelure once a Lampent is in hand or in play, and takes "
            "Lampent only while a Litwick still has no Stage 1. "
            "Hyper Aroma searches the deck for up to 3 Stage 1 Pokémon. "
            "Roast takes Lampent and stops once four Lampent are in hand or in play. "
            "Jacq searches the deck for up to 2 Evolution Pokémon. "
            "Playground has usually taken the Basics, so Jacq takes Lampent, Chandelure, or both. "
            "Hop draws cards. The count is the number printed in that sentence. "
            "Roast plays it while five cards would remain in the deck, and Petrel fetches it "
            "when a Lampent or Litwick is still short a piece. "
            "Broken Time-Space lets a Litwick played this turn evolve into Lampent and "
            "then Chandelure. Chandelure played from that hand mills. "
            "Roast plays that stadium only when a Pokémon played this turn still has to evolve. "
            "Slumbering Forest replaces it on the other turns, so the sleep check is two coins. "
            "Celebi ◇ uses Time Distortion on a benched Chandelure the same turn it can pay. "
            "Devolution Spray devolves 1 evolved Pokémon and puts the highest Stage Evolution "
            "card on it into the hand. That Pokémon can't evolve this turn. "
            "Roast plays it on a Chandelure that Time Distortion will not devolve, including the Active. "
            "Petrel and Arven take it when Celebi ◇ will not use Time Distortion. "
            "Chandelure played from the hand mills on every Lampent that can evolve, "
            "including a single one. A Lampent evolved this turn cannot take Chandelure "
            "until the next turn. "
            "Cleffa is HeartGold & SoulSilver Eeeeeeek. "
            "Slumbering Forest makes the between-turns sleep check two coins. "
            "Level Ball finds a Pokémon of 90 HP or less and does not find Chandelure. "
            "When Playground is certain this turn, Level Ball searches a Stage 1 so the Basics stay in the deck. "
            "Hisuian Heavy Ball looks at the face-down prizes and may swap itself for a Basic Pokémon. "
            "Roast takes Celebi ◇ first, then a Litwick the line is short of, then a Pichu or Cleffa that the deck no longer has. "
            "Rescue Scarf is only for Celebi ◇. An attack Knock Out puts Celebi ◇ "
            "into the hand, so the Prism Star rule does not put it in the Lost Zone. "
            "The locked list plays four Devolution Spray. Arven finds "
            "the scarf and an Item. Team Rocket's Petrel finds a Trainer. "
            "When the opponent's Active Pokémon is not Asleep, roast leaves one Litwick "
            "that can pay Flickering Flames unevolved, attaches Fire Energy to that Litwick, "
            "and uses that attack. Bringing it up can discard Energy for the retreat. "
            "Time Distortion is used once that Active is Asleep, or when Flickering Flames cannot be paid. "
            "Fire Energy is not attached to Lampent or Chandelure. "
            "Igglybuff's Sleepy Voice flips a coin from the Bench or the Active Spot. "
            "Heads puts the opponent's Active Pokémon to sleep, and that use ends the turn. "
            "Time Distortion, Flickering Flames, Playground, and Eeeeeeek stay ahead of the coin. "
            "The coin replaces those attacks only when the hit ignores effects on the Active, as Demolish does. "
            "A turn that cannot mill or Playground still flips when their hit would land. "
            "One copy is benched once three Litwick lines are out, in the slot a fourth line would have used. "
            "Celebi ◇ keeps its Bench spot. Poffin takes the sleeper only after those three lines. "
            "seed-celebi is Celebi Mill: zero Slumbering Forest, four Rescue Scarf, three Evolution Incense. "
            "seed-two-forest is 二森林, the same policy with two Slumbering Forest, three Rescue Scarf, and two Evolution Incense. "
            "That deck does not select this spec by itself."
        ),
        prefer_damage=0.05,
        prefer_status=0.0,
        bench_fill=1.0,
        evolve_asap=1.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        self_preserve=0.2,
        hold_as_energy=False,
        protect=["Celebi ◇", "Chandelure", "Lampent", "Litwick", "Cleffa", "Pichu", "Slumbering Forest", "Rescue Scarf", "Devolution Spray"],
        search_aces=["Chandelure", "Lampent", "Litwick", "Cleffa"],
        closers=["Celebi ◇"],
    ),
    "kecleon": StrategySpec(
        name="kecleon",
        description=(
            "Colorful Whip. Megas stay in hand as types. Hoopa-EX is played from the hand. "
            "Latias ex, when it is in the list, benches one copy. Skyliner says your Basic "
            "Pokémon in play have no Retreat Cost, so the Whip body can come Active after a KO. "
            "Penny returns a Basic, including Hoopa-EX, so the search can happen again. "
            "Scoop Up Cyclone returns any one Pokémon and the cards attached to it. "
            "Scoop Up Net returns one Pokémon that is not a Pokémon V or a Pokémon-GX "
            "and discards the cards attached to it. It is an Item, so Arven can find "
            "it together with a Tool, and the Supporter for that turn stays open. "
            "Both replay Hoopa-EX while another Pokémon-EX is in the deck, and replay "
            "Jirachi-EX while a Supporter is in the deck. "
            "Night Stretcher says put a Pokémon or a Basic Energy card from your discard "
            "pile into your hand. It recovers an important Pokémon. With no Kecleon in "
            "play or in hand, it takes Kecleon. When the Active is not Kecleon and retreat "
            "still costs Energy, it takes Latias ex so Skyliner can free that retreat. "
            "When Hoopa-EX is in the discard and not in hand, it takes Hoopa-EX so "
            "Scoundrel Ring can search again. It is an Item, so Arven can find it "
            "together with a Tool. "
            "Jirachi-EX, played from the hand, searches a Supporter for the board. "
            "Hilda searches for one Evolution Pokémon and one Energy. For Colorful Whip, "
            "take an Evolution that adds the most types to the hand, such as M Steelix-EX "
            "or M Gardevoir-EX, and an Energy that pays the attack in one attachment: "
            "Double Colorless Energy, then Twin Energy when both are available. "
            "The Evolution stays in hand; two distinct types give 60 base damage. "
            "When Colorful Whip is already paid, that Evolution still comes ahead of Arven. "
            "The Energy can also pay retreat into a Kecleon that is already powered. "
            "That attach stays on the Active even if Night Stretcher or Flip the Script "
            "later puts a Basic Energy into the hand. "
            "Take the two-part line ahead of setup when it enables this turn's attack. "
            "A prize-improving Boss's Orders and an eligible Teammates, even through VS Seeker, stay ahead. "
            "Colress's Tenacity says search your deck for a Stadium card and an Energy "
            "card, reveal them, and put them into your hand. Then, shuffle your deck. "
            "It finds Neutralization Zone, the one ACE SPEC Stadium, and the Energy "
            "for Colorful Whip: Double Colorless Energy, then Twin Energy, then Counter Energy, "
            "then Prism Energy. Twin Energy gives Kecleon two Colorless at any Prize count; "
            "it gives only one to a Pokémon V or Pokémon-GX and cannot pay a typed cost. "
            "Jirachi-EX searches "
            "Colress's Tenacity while that Stadium or that Energy is still missing. "
            "Lively Stadium gives Basics 30 more HP and takes boosted 30-HP babies out of Bouncy Circle. "
            "Hold it when the extra HP would put today's Knock Out out of reach. "
            "Parallel City usually caps the opponent's Bench at three. Face the other way when the "
            "damage reduction saves the Active and our Bench already fits. "
            "Town Store pairs Colress's Stadium and Energy search with a Tool search on the same turn. "
            "The opponent can use it on their turn too. Teammates takes the Energy before the Stadium "
            "when the attack needs fuel. "
            "With Survival Brace in the list, Arven can fetch it with an Item and "
            "Teammates can take it once the next Whip has Energy and hand types. "
            "Resolve the retreat before assigning Brace to a full-HP Kecleon. "
            "The charged Kecleon gets first choice when it can attack. If Whip is stalled, "
            "a full-HP Active blocker can use Brace to take a lethal hit while Kecleon sets up. "
            "Rescue Scarf can cover a backup. "
            "Spiky Energy and Bursting Balloon place counters that leave Brace attached. "
            "A Whip that will trigger those counters cannot leave the attacker at full HP. "
            "Save the Brace for another full-HP Pokémon or keep it in hand. "
            "After a save, keep the same powered Kecleon in play for its return Whip when it can attack. "
            "Junk Arm trades two spare cards for a useful Trainer in the discard pile. "
            "Keep the next attack's Energy, the backup Kecleon, and the Pokémon types Whip can reveal. "
            "Recover Brace for a lethal hit it can absorb, Net for a safe replay, or Luxury Ball "
            "when recovering it clears the discard restriction and it can find a missing Pokémon. "
            "Recover a Supporter when it can be played this turn and improves the play in hand. "
            "Arven and Teammates can find Junk Arm for an available Item, Tool, or Stadium line. "
            "Against Doll, once a Pokémon already in play can Knock Out the Active, "
            "the turn attaches and attacks without playing another card. "
            "Prism Energy, on a Basic, provides every type but only 1 Energy at a time, "
            "so Kecleon, Druddigon, and Fezandipiti ex can share that one copy."
        ),
        prefer_damage=1.0,
        prefer_status=0.0,
        bench_fill=0.0,
        evolve_asap=0.0,
        attach_pokemon_as_energy=0.0,
        item_spend=1.0,
        self_preserve=0.1,
        hold_as_energy=False,
        max_ace_copies=2,
        search_aces=["Kecleon"],
        backups=["Druddigon", "Fezandipiti ex"],
        protect=[
            "Kecleon",
            "Hoopa-EX",
            "Volcanion-EX",
            "M Gardevoir-EX",
            "M Steelix-EX",
            "M Sceptile-EX",
            "M Manectric-EX",
            "M Tyranitar-EX",
            "M Latios-EX",
            "Druddigon",
            "Fezandipiti ex",
            "Double Colorless Energy",
            "Twin Energy",
            "Counter Energy",
            "Rescue Scarf",
            "Counter Gain",
        ],
    ),
}


def list_strategies() -> list[dict[str, Any]]:
    return [s.to_dict() for s in STRATEGY_LIBRARY.values()]


def protect_defaults(cards: list[Card]) -> list[str]:
    names = []
    for card in cards:
        if not card.is_pokemon:
            continue
        if (card.hp or 0) >= 140 or (card.stage or "").lower() == "stage2":
            names.append(card.name)
        if any("paralyze" in (atk.text or "").lower() for atk in card.attacks):
            names.append(card.name)
    return list(dict.fromkeys(names))
