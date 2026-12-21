"""Strategies that travel with a deck: shipped pilots, combos, and preferences."""

from __future__ import annotations

from typing import Any

from app.engine.strategies import STRATEGY_LIBRARY, StrategySpec

# First name is the deck's default pilot. Extra names are alternate strategies
# for the same list (combo-design: a deck can carry more than one plan).
SEED_DECK_STRATEGIES: dict[str, tuple[str, ...]] = {
    "seed-a": ("thrifty",),
    "seed-b": ("shock", "nuzzle", "control"),
    "seed-c": ("party",),
    "seed-d": ("demolish",),
    "seed-e": ("shock", "nuzzle"),
    "seed-f": ("carnival",),
    "seed-g": ("g",),
    "seed-h": ("nuzzle",),
    "seed-s": ("slash",),
    "seed-t": ("phantom",),
    "seed-c60": ("party",),
    "seed-d60": ("demolish",),
    "seed-s60": ("slash",),
    "seed-t60": ("phantom",),
    "seed-t-meta": ("phantom",),
    "seed-t-unl": ("phantom",),
    "seed-g30": ("celebration",),
    "seed-m60": ("mew_baby", "baby"),
    "seed-l60": ("aura",),
    "seed-mill": ("mill",),
    "seed-doll": ("doll",),
    "seed-celebi": ("roast",),
    "seed-two-forest": ("roast",),
    "seed-kecleon": ("kecleon",),
    "seed-spare": ("balanced",),
}

PREFERENCE_KEYS = (
    ("prefer_damage", "Damage"),
    ("prefer_status", "Status"),
    ("bench_fill", "Bench"),
    ("evolve_asap", "Evolve"),
    ("attach_pokemon_as_energy", "Pokémon as Energy"),
    ("item_spend", "Items"),
    ("self_preserve", "Self-preserve"),
)

# Combos named from the shipped strategy write-ups. Cards not in the list drop out.
SHIPPED_COMBOS: dict[str, tuple[dict[str, Any], ...]] = {
    "thrifty": (
        {
            "id": "cmb_dondozo_hydro",
            "title": "Dondozo Hydro Splash",
            "cards": ["Dondozo"],
            "preference": "Keep Dondozo as the closer. Balls hunt Dondozo. Swallow-Up attach count is a decision.",
        },
        {
            "id": "cmb_staraptor_line",
            "title": "Starly line",
            "cards": ["Starly", "Staravia", "Staraptor"],
            "preference": "Play one Starly and evolve Staravia into Staraptor. Boomerang Energy pays Colorless.",
        },
        {
            "id": "cmb_orthworm_insurance",
            "title": "Orthworm insurance",
            "cards": ["Orthworm"],
            "preference": "After Dondozo is out, bench Orthworm so one KO does not end the game.",
        },
    ),
    "shock": (
        {
            "id": "cmb_walrein_line",
            "title": "Walrein line",
            "cards": ["Spheal", "Sealeo", "Walrein"],
            "preference": "Evolve Spheal into Walrein. Megaton Fall is the closer into Dondozo.",
        },
        {
            "id": "cmb_pikachu_shock",
            "title": "Pikachu chip",
            "cards": ["Pikachu", "Electrike"],
            "preference": "Thunder Shock or Nuzzle while the Walrein line evolves.",
        },
    ),
    "nuzzle": (
        {
            "id": "cmb_pikachu_nuzzle",
            "title": "One Pikachu",
            "cards": ["Pikachu"],
            "preference": "Keep one Pikachu in play. Nuzzle or Thunder Shock while charging, then Volt Tackle.",
        },
        {
            "id": "cmb_hydro_insurance",
            "title": "Hydro insurance bench",
            "cards": ["Wailmer", "Sudowoodo", "Relicanth"],
            "need": 2,
            "preference": "Bench two non-Lightning Pokémon so Hydro Splash cannot wipe the board.",
        },
    ),
    "control": (
        {
            "id": "cmb_status_wall",
            "title": "Status into a wall",
            "cards": ["Pikachu"],
            "preference": "Prefer Paralysis, Poison, and Burn when the Active is a wall.",
        },
    ),
    "party": (
        {
            "id": "cmb_party_engine",
            "title": "Moon-Watching Party",
            "cards": ["Clefairy"],
            "preference": "Clefairy stays the Party engine. Psychic Energy loads the bench.",
        },
        {
            "id": "cmb_mewtwo_charge",
            "title": "Mewtwo Charge",
            "cards": ["Mewtwo", "Mewtwo ex"],
            "preference": "Transfer Charge from the discard, then Photon from the fueled closer.",
        },
        {
            "id": "cmb_mega_wall",
            "title": "Mega wall",
            "cards": ["Mega Clefable ex", "Clefable ex", "Clefable"],
            "preference": "Hide behind Mega or Clefable ex when the Party board is not assembled.",
        },
    ),
    "carnival": (
        {
            "id": "cmb_staraptor_line",
            "title": "Staraptor line",
            "cards": ["Starly", "Staravia", "Staraptor"],
            "preference": "Evolve Starly into Staraptor. Dedicated Energy pays attacks.",
        },
        {
            "id": "cmb_gengar_backup",
            "title": "Gengar backup",
            "cards": ["Gastly", "Haunter", "Gengar", "Scream Tail"],
            "preference": "Gengar and Scream Tail are Psychic backup. Orthworm is the Metal sponge.",
        },
    ),
    "g": (
        {
            "id": "cmb_party_engine",
            "title": "Clefairy Party",
            "cards": ["Clefairy"],
            "preference": "Keep Clefairy Active for Moon-Watching Party and load Psychic.",
        },
        {
            "id": "cmb_ledian_pattern",
            "title": "Ledian glittering",
            "cards": ["Ledyba", "Ledian"],
            "preference": "Evolve Ledyba for Glittering Star Pattern.",
        },
        {
            "id": "cmb_staraptor_line",
            "title": "Starly line",
            "cards": ["Starly", "Staravia", "Staraptor"],
            "preference": "The 1-1-1 Starly line closes with Power Blast.",
        },
        {
            "id": "cmb_munkidori",
            "title": "Munkidori Adrena-Brain",
            "cards": ["Munkidori"],
            "preference": "Darkness on Munkidori. Nest Ball fetches Munkidori once a Clefairy is out.",
        },
    ),
    "celebration": (
        {
            "id": "cmb_ambipom_fling",
            "title": "Ambipom Hand Fling",
            "cards": ["Aipom", "Ambipom"],
            "preference": "Broken Time-Space into Ambipom. Hand Fling scales with hand size.",
        },
        {
            "id": "cmb_lopunny_bounce",
            "title": "Lopunny bounce",
            "cards": ["Buneary", "Lopunny"],
            "preference": "Big Jump returns Lopunny and attached cards to the hand.",
        },
        {
            "id": "cmb_porygon_candy",
            "title": "Porygon-Z candy",
            "cards": ["Porygon", "Porygon-Z"],
            "preference": "Rare Candy skips to Porygon-Z. Crazy Code attaches Enriching and Draw Energy.",
        },
    ),
    "mew_baby": (
        {
            "id": "cmb_mew_copy",
            "title": "Mew copies babies",
            "cards": ["Mew ex", "Igglybuff", "Mime Jr."],
            "preference": "Mew ex copies benched 30 HP baby attacks. A second Mew ex stays in hand.",
        },
    ),
    "doll": (
        {
            "id": "cmb_doll_wall",
            "title": "Item doll wall",
            "cards": ["Lillie's Poké Doll", "Robo Substitute Team Flare Gear", "Snorlax Doll", "Shedinja"],
            "preference": "Play Item dolls from the hand onto an open Bench. Life Dew is the prize-cut tool.",
        },
    ),
    "kecleon": (
        {
            "id": "cmb_kecleon_whip",
            "title": "Colorful Whip",
            "cards": ["Kecleon"],
            "preference": "Megas stay in hand as types. Hoopa-EX is played from the hand.",
        },
        {
            "id": "cmb_hoopa_loop",
            "title": "Hoopa search loop",
            "cards": ["Hoopa-EX", "Jirachi-EX", "Penny"],
            "preference": "Penny returns Hoopa-EX so the search can happen again.",
        },
    ),
    "mill": (
        {
            "id": "cmb_wugtrio_mill",
            "title": "Wugtrio mill",
            "cards": ["Wiglett", "Wugtrio"],
            "preference": "Wugtrio mills. Attack-coin reflip only on 0 or 1 heads.",
        },
    ),
    "roast": (
        {
            "id": "cmb_celebi_mill",
            "title": "Celebi mill",
            "cards": ["Celebi ◇", "Chandelure", "Litwick"],
            "preference": "Protect Celebi and the Chandelure line. Search the evolution pieces.",
        },
    ),
    "phantom": (
        {
            "id": "cmb_dragapult_spread",
            "title": "Dragapult spread",
            "cards": ["Dreepy", "Drakloak", "Dragapult ex"],
            "preference": "Evolve into Dragapult ex and spread damage counters.",
        },
    ),
    "slash": (
        {
            "id": "cmb_floragato_slash",
            "title": "Floragato slash",
            "cards": ["Sprigatito", "Floragato"],
            "preference": "Floragato is the closer. Fuel the slash line.",
        },
    ),
    "demolish": (
        {
            "id": "cmb_ogerpon_demolish",
            "title": "Ogerpon Demolish",
            "cards": ["Cornerstone Mask Ogerpon ex"],
            "preference": "Ogerpon is the Fighting closer.",
        },
    ),
    "aura": (
        {
            "id": "cmb_lucario_aura",
            "title": "Mega Lucario aura",
            "cards": ["Riolu", "Mega Lucario ex"],
            "preference": "Riolu evolves into Mega Lucario ex. Aura Jab loads the bench from discard.",
        },
        {
            "id": "cmb_lunatone_solrock",
            "title": "Lunatone draw",
            "cards": ["Lunatone", "Solrock"],
            "preference": "Lunatone discards Fighting Energy to draw while Solrock is in play.",
        },
    ),
    "baby": (
        {
            "id": "cmb_mew_copy",
            "title": "Mew copies babies",
            "cards": ["Mew ex", "Igglybuff", "Mime Jr."],
            "preference": "Mew ex copies benched 30 HP baby attacks. A second Mew ex stays in hand.",
        },
    ),
}


def _card_names(deck: dict | None) -> set[str]:
    names: set[str] = set()
    for card in (deck or {}).get("cards") or []:
        if isinstance(card, dict) and card.get("name"):
            names.add(str(card["name"]))
        elif isinstance(card, str):
            names.add(card)
    return names


def _card_counts(deck: dict | None) -> dict[str, int]:
    counts: dict[str, int] = {}
    for card in (deck or {}).get("cards") or []:
        if isinstance(card, dict) and card.get("name"):
            name = str(card["name"])
        elif isinstance(card, str):
            name = card
        else:
            continue
        counts[name] = counts.get(name, 0) + 1
    return counts


def _overlap_score(left: dict[str, int], right: dict[str, int]) -> float:
    names = set(left) | set(right)
    if not names:
        return 0.0
    overlap = sum(min(left.get(name, 0), right.get(name, 0)) for name in names)
    union = sum(max(left.get(name, 0), right.get(name, 0)) for name in names)
    return overlap / union if union else 0.0


def _matching_seed_id(deck: dict | None) -> str | None:
    counts = _card_counts(deck)
    if not counts:
        return None
    try:
        from app.db import get_deck
    except Exception:
        return None
    scored: list[tuple[float, str]] = []
    for seed_id in SEED_DECK_STRATEGIES:
        seed = get_deck(seed_id)
        if not seed:
            continue
        scored.append((_overlap_score(counts, _card_counts(seed)), seed_id))
    if not scored:
        return None
    scored.sort(reverse=True)
    best_score, best_id = scored[0]
    second = scored[1][0] if len(scored) > 1 else 0.0
    if best_score >= 0.75:
        return best_id
    # Edited family lists can drop below a near-copy, but they still sit
    # closer to their seed than to any other seed.
    if best_score >= 0.40 and (best_score - second) >= 0.08:
        return best_id
    return None


def _present(cards: list[str], names: set[str]) -> list[str]:
    return [name for name in cards if name in names]


def _missing(cards: list[str], names: set[str]) -> list[str]:
    return [name for name in cards if name not in names]


def _printing_base(name: str) -> str:
    text = str(name or "").strip()
    if text.lower().endswith(" ex"):
        text = text[:-3].strip()
    return text.casefold()


def _combo_row(raw: dict[str, Any], names: set[str]) -> dict[str, Any] | None:
    wanted = [str(name) for name in (raw.get("cards") or [])]
    cards = _present(wanted, names)
    if not cards:
        return None
    row: dict[str, Any] = {
        "id": raw["id"],
        "title": raw["title"],
        "cards": cards,
        "preference": raw.get("preference") or "",
    }
    present_bases = {_printing_base(name) for name in cards}
    missing = [name for name in _missing(wanted, names) if _printing_base(name) not in present_bases]
    need = raw.get("need")
    if need is not None and len(cards) >= int(need):
        missing = []
    if missing:
        row["missing"] = missing
    return row


def preferences_from_spec(spec: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for key, label in PREFERENCE_KEYS:
        try:
            value = float(spec.get(key))
        except (TypeError, ValueError):
            continue
        rows.append({"id": key, "label": label, "value": value})
    if spec.get("hold_as_energy"):
        rows.append({"id": "hold_as_energy", "label": "Hold as Energy", "value": 1.0})
    return rows


def combos_for_strategy(strategy_name: str, deck: dict | None) -> list[dict[str, Any]]:
    names = _card_names(deck)
    out: list[dict[str, Any]] = []
    for raw in SHIPPED_COMBOS.get(strategy_name, ()):
        row = _combo_row(raw, names)
        if row:
            out.append(row)
    spec = STRATEGY_LIBRARY.get(strategy_name)
    if spec:
        keep = _present(list(spec.protect), names)
        if keep:
            out.append(
                {
                    "id": f"cmb_keep_{strategy_name}",
                    "title": "Keep",
                    "cards": keep,
                    "preference": "Do not spend these as Energy or as cheap prizes.",
                }
            )
        hunt = _present(list(spec.search_aces), names)
        if hunt:
            out.append(
                {
                    "id": f"cmb_search_{strategy_name}",
                    "title": "Search",
                    "cards": hunt,
                    "preference": "Search prefers these cards.",
                }
            )
    return out


def _strategy_view(
    *,
    strategy_id: str,
    name: str,
    spec: dict[str, Any],
    source: str,
    deck: dict | None,
    default: bool = False,
) -> dict[str, Any]:
    library_name = spec.get("name") if spec.get("name") in STRATEGY_LIBRARY else name
    return {
        "id": strategy_id,
        "name": name,
        "description": spec.get("description") or "",
        "source": source,
        "default": default,
        "spec": spec,
        "preferences": preferences_from_spec(spec),
        "combos": _user_combos(spec, deck) if source == "user" else combos_for_strategy(str(library_name), deck),
        "keep": list(spec.get("protect") or []),
        "closers": list(spec.get("closers") or []),
        "search_aces": list(spec.get("search_aces") or []),
    }


def _user_combos(spec: dict[str, Any], deck: dict | None) -> list[dict[str, Any]]:
    names = _card_names(deck)
    out: list[dict[str, Any]] = []
    library_name = spec.get("name") if spec.get("name") in SHIPPED_COMBOS else None
    if library_name:
        for raw in SHIPPED_COMBOS[library_name]:
            row = _combo_row(raw, names)
            if row:
                out.append(row)
    keep = _present([str(n) for n in (spec.get("protect") or [])], names)
    if keep:
        out.append(
            {
                "id": "cmb_saved_keep",
                "title": "Keep",
                "cards": keep,
                "preference": "Saved keep list for this overlay.",
            }
        )
    hunt = _present([str(n) for n in (spec.get("search_aces") or [])], names)
    if hunt:
        out.append(
            {
                "id": "cmb_saved_search",
                "title": "Search",
                "cards": hunt,
                "preference": "Saved search preference.",
            }
        )
    closers = _present([str(n) for n in (spec.get("closers") or [])], names)
    if closers:
        out.append(
            {
                "id": "cmb_saved_closers",
                "title": "Closers",
                "cards": closers,
                "preference": "Saved closers.",
            }
        )
    return out


def shipped_strategy_names_for(deck: dict | None) -> list[str]:
    deck_id = str((deck or {}).get("id") or "")
    mapped = SEED_DECK_STRATEGIES.get(deck_id)
    if mapped:
        return [name for name in mapped if name in STRATEGY_LIBRARY]
    copied = _matching_seed_id(deck)
    if copied:
        return [name for name in SEED_DECK_STRATEGIES[copied] if name in STRATEGY_LIBRARY]
    names = _card_names(deck)
    scored: list[tuple[int, float, str]] = []
    for key, spec in STRATEGY_LIBRARY.items():
        if key in {"aggressive", "setup", "control", "balanced", "baby"}:
            continue
        combo_cards = {
            card
            for combo in SHIPPED_COMBOS.get(key, ())
            for card in (combo.get("cards") or [])
        }
        hooks = set(spec.search_aces) | set(spec.closers) | combo_cards
        hits = hooks & names
        if hits:
            scored.append((len(hits), len(hits) / max(len(hooks), 1), key))
    scored.sort(key=lambda row: (-row[0], -row[1], row[2]))
    matched = [key for _, _, key in scored]
    if "mew_baby" in matched:
        matched.insert(matched.index("mew_baby") + 1, "baby")
    return matched or ["balanced"]


def default_strategy_id_for(deck: dict | None) -> str:
    names = shipped_strategy_names_for(deck)
    return names[0] if names else "balanced"


def strategies_for_deck(deck: dict | None, viewer: dict | None = None) -> list[dict[str, Any]]:
    if not deck:
        return []
    out: list[dict[str, Any]] = []
    names = shipped_strategy_names_for(deck)
    for index, name in enumerate(names):
        spec = STRATEGY_LIBRARY[name].to_dict()
        out.append(
            _strategy_view(
                strategy_id=name,
                name=name,
                spec=spec,
                source="library",
                deck=deck,
                default=index == 0,
            )
        )
    owner_id = (viewer or {}).get("id")
    if not owner_id:
        return out
    from app.db import list_deck_user_strategies
    from app.lab.owned import user_strategy_option_id

    deck_id = str(deck.get("id") or "")
    deck_owner = deck.get("owner_id")
    owners = {owner_id}
    if viewer.get("role") == "admin" and deck_owner:
        owners.add(deck_owner)
    seen: set[str] = set()
    for saved_owner in owners:
        for row in list_deck_user_strategies(saved_owner, deck_id):
            sid = user_strategy_option_id(row["id"])
            if sid in seen:
                continue
            bound = row.get("deck_id")
            if bound and bound != deck_id:
                continue
            if not bound and saved_owner != (deck_owner or owner_id):
                continue
            seen.add(sid)
            spec = row["spec"] if isinstance(row.get("spec"), dict) else {}
            view = _strategy_view(
                strategy_id=sid,
                name=row["name"],
                spec=spec,
                source="user",
                deck=deck,
            )
            view["deck_id"] = row.get("deck_id")
            out.append(view)
    return out


def library_strategy_key(value: object) -> str | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    key = raw.lower().replace(" ", "").replace("_", "-")
    if key in {"gplus", "g-plus"}:
        key = "g"
    if key in STRATEGY_LIBRARY:
        return key
    alt = key.replace("-", "_")
    if alt in STRATEGY_LIBRARY:
        return alt
    return None


def _deck_strategy_match(value: object, deck: dict | None, viewer: dict | None = None) -> dict | None:
    raw = str(value or "").strip()
    if not raw or not deck:
        return None
    attached = attach_deck_play(deck, viewer) or {}
    plays = attached.get("strategies") or []
    by_id = next((row for row in plays if row.get("id") == raw), None)
    if by_id:
        return by_id
    if library_strategy_key(raw):
        return None
    return next(
        (row for row in plays if row.get("source") == "user" and row.get("name") == raw),
        None,
    )


def resolve_deck_strategy(value: object, deck: dict | None, viewer: dict | None = None) -> StrategySpec:
    from app.lab.owned import resolve_strategy_spec

    if value in (None, ""):
        attached = attach_deck_play(deck, viewer) if deck else None
        chosen = (attached or {}).get("default_strategy_id") or default_strategy_id_for(deck)
        return resolve_strategy_spec(chosen, viewer)
    if isinstance(value, str) and not str(value).startswith("user:"):
        match = _deck_strategy_match(value, deck, viewer)
        if match:
            chosen = match.get("id") if match.get("source") == "user" else (match.get("name") or match.get("id"))
            return resolve_strategy_spec(chosen, viewer)
        library = library_strategy_key(value)
        if library:
            return resolve_strategy_spec(library, viewer)
    return resolve_strategy_spec(value, viewer)


def attach_deck_play(deck: dict | None, viewer: dict | None = None) -> dict | None:
    if not deck:
        return deck
    out = dict(deck)
    stored = str(out.get("default_strategy_id") or "").strip()
    plays = strategies_for_deck(out, viewer)
    match = None
    if stored:
        match = next((row for row in plays if row.get("id") == stored or row.get("name") == stored), None)
    if match:
        for row in plays:
            row["default"] = row.get("id") == match.get("id")
        out["strategies"] = plays
        out["default_strategy_id"] = match["id"]
        return out
    out["strategies"] = plays
    out["default_strategy_id"] = next((row["id"] for row in plays if row.get("default")), default_strategy_id_for(out))
    return out


def recorded_strategy_id(value: object, fallback: object = "") -> str:
    if isinstance(value, dict):
        raw = value.get("id") or ""
        return str(raw).strip()
    if value in (None, ""):
        return str(fallback or "").strip()
    return str(value).strip()


def recorded_deck_strategy_id(
    value: object,
    deck: dict | None,
    viewer: dict | None = None,
    fallback: object = "",
) -> str:
    if isinstance(value, dict) or value in (None, ""):
        return recorded_strategy_id(value, fallback)
    raw = str(value).strip()
    match = _deck_strategy_match(raw, deck, viewer)
    if match:
        return str(match.get("id") or raw)
    library = library_strategy_key(raw)
    if library:
        return library
    return raw


def strategy_label_for(deck: dict | None, viewer: dict | None, strategy_id: object, spec: dict | None = None) -> str:
    attached = attach_deck_play(deck, viewer) or {}
    wanted = str(strategy_id or attached.get("default_strategy_id") or "").strip()
    for row in attached.get("strategies") or []:
        if row.get("id") == wanted or row.get("name") == wanted:
            return str(row.get("name") or wanted)
    if wanted.startswith("user:"):
        from app.db import get_user_strategy

        row = get_user_strategy(wanted)
        if row and (
            not viewer
            or viewer.get("role") == "admin"
            or row.get("owner_id") == viewer.get("id")
            or row.get("owner_id") == (deck or {}).get("owner_id")
        ):
            return str(row.get("name") or wanted)
    return str((spec or {}).get("name") or wanted)
