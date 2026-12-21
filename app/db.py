from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone

from app.config import ADMIN_EMAIL, ADMIN_PASSWORD, DB_PATH
from app.engine.models import (
    FamilyRules,
    S60_SEED_IDS,
    deck_archived_for_presets,
    default_rule_presets_for,
    is_retired_household_rules,
    legacy_rule_presets_for,
    normalize_rule_presets,
    rule_preset_summary,
    standard_60_rules,
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decks (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    source TEXT,
    cards_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    owner_id TEXT,
    rules_json TEXT,
    default_strategy_id TEXT
);
CREATE TABLE IF NOT EXISTS chats (
    id TEXT PRIMARY KEY,
    title TEXT,
    messages_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    agent_id TEXT,
    owner_id TEXT
);
CREATE TABLE IF NOT EXISTS simulations (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    question TEXT,
    record_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lab_experiments (
    id TEXT PRIMARY KEY,
    owner_id TEXT NOT NULL,
    question TEXT,
    conclusion TEXT,
    cells_json TEXT NOT NULL,
    queries_json TEXT NOT NULL,
    games INTEGER,
    seed INTEGER,
    results_json TEXT,
    locked_cell_id TEXT,
    lock_reason TEXT,
    script_text TEXT,
    script_executable INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS user_strategies (
    id TEXT PRIMARY KEY,
    owner_id TEXT NOT NULL,
    name TEXT NOT NULL,
    spec_json TEXT NOT NULL,
    deck_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS scan_jobs (
    id TEXT PRIMARY KEY,
    owner_id TEXT NOT NULL,
    status TEXT NOT NULL,
    result_json TEXT,
    created_at TEXT NOT NULL
);
"""

LAB_SCRIPT_MAX_CHARS = 65_536


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)
        row = conn.execute("SELECT value_json FROM settings WHERE key='rules'").fetchone()
        if not row:
            conn.execute(
                "INSERT INTO settings(key, value_json) VALUES (?, ?)",
                ("rules", json.dumps(standard_60_rules().to_dict())),
            )
        else:
            stored = json.loads(row["value_json"])
            if is_retired_household_rules(stored):
                conn.execute(
                    "UPDATE settings SET value_json=? WHERE key='rules'",
                    (json.dumps(standard_60_rules().to_dict()),),
                )
        _ensure_chat_agent_id(conn)
        _ensure_owner_columns(conn)
        _ensure_deck_rules_column(conn)
        _ensure_lab_experiments(conn)
        _ensure_user_strategies(conn)
        _ensure_fate_weight_overlays(conn)
        _ensure_scan_jobs(conn)
        admin_id = _ensure_admin(conn)
        _upsert_seed_decks(conn, owner_id=admin_id)
        _ensure_archived_column(conn)
        _ensure_deck_default_strategy_column(conn)
        _ensure_user_rule_column(conn)
        conn.execute(
            "UPDATE decks SET owner_id=? WHERE owner_id IS NULL OR owner_id=''",
            (admin_id,),
        )
        conn.execute(
            "UPDATE chats SET owner_id=? WHERE owner_id IS NULL OR owner_id=''",
            (admin_id,),
        )


def _ensure_chat_agent_id(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(chats)")}
    if "agent_id" not in cols:
        conn.execute("ALTER TABLE chats ADD COLUMN agent_id TEXT")


def _ensure_owner_columns(conn: sqlite3.Connection) -> None:
    deck_cols = {row[1] for row in conn.execute("PRAGMA table_info(decks)")}
    if "owner_id" not in deck_cols:
        conn.execute("ALTER TABLE decks ADD COLUMN owner_id TEXT")
    chat_cols = {row[1] for row in conn.execute("PRAGMA table_info(chats)")}
    if "owner_id" not in chat_cols:
        conn.execute("ALTER TABLE chats ADD COLUMN owner_id TEXT")


def _ensure_deck_rules_column(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(decks)")}
    if "rules_json" not in cols:
        conn.execute("ALTER TABLE decks ADD COLUMN rules_json TEXT")
    rows = conn.execute("SELECT id, rules_json FROM decks").fetchall()
    for row in rows:
        if row["rules_json"]:
            if row["id"] == "seed-t":
                try:
                    stored = json.loads(row["rules_json"])
                except (TypeError, json.JSONDecodeError):
                    stored = None
                if normalize_rule_presets(stored) == ["b"]:
                    conn.execute(
                        "UPDATE decks SET rules_json=? WHERE id=?",
                        (json.dumps(["s30"]), row["id"]),
                    )
            elif row["id"] in S60_SEED_IDS:
                try:
                    stored = json.loads(row["rules_json"])
                except (TypeError, json.JSONDecodeError):
                    stored = None
                if normalize_rule_presets(stored) == ["b"]:
                    conn.execute(
                        "UPDATE decks SET rules_json=? WHERE id=?",
                        (json.dumps(["s60"]), row["id"]),
                    )
            continue
        presets = legacy_rule_presets_for(row["id"])
        conn.execute("UPDATE decks SET rules_json=? WHERE id=?", (json.dumps(presets), row["id"]))


def _ensure_lab_experiments(conn: sqlite3.Connection) -> None:
    """Idempotent create for DBs whose SCHEMA ran before lab_experiments existed."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS lab_experiments (
            id TEXT PRIMARY KEY,
            owner_id TEXT NOT NULL,
            question TEXT,
            conclusion TEXT,
            cells_json TEXT NOT NULL,
            queries_json TEXT NOT NULL,
            games INTEGER,
            seed INTEGER,
            results_json TEXT,
            locked_cell_id TEXT,
            lock_reason TEXT,
            script_text TEXT,
            script_executable INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    cols = {row[1] for row in conn.execute("PRAGMA table_info(lab_experiments)")}
    if "conclusion" not in cols:
        conn.execute("ALTER TABLE lab_experiments ADD COLUMN conclusion TEXT")
    if "script_executable" not in cols:
        conn.execute("ALTER TABLE lab_experiments ADD COLUMN script_executable INTEGER NOT NULL DEFAULT 0")


def _ensure_fate_weight_overlays(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS fate_weight_overlays (
            owner_id TEXT NOT NULL,
            preset TEXT NOT NULL,
            weights_json TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (owner_id, preset)
        )
        """
    )


def get_fate_weights(owner_id: str, preset: str) -> dict | None:
    if not owner_id or not preset:
        return None
    with connect() as conn:
        row = conn.execute(
            "SELECT weights_json FROM fate_weight_overlays WHERE owner_id=? AND preset=?",
            (owner_id, preset),
        ).fetchone()
    if not row:
        return None
    try:
        data = json.loads(row["weights_json"])
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def save_fate_weights(owner_id: str, preset: str, weights: dict) -> dict:
    if not owner_id:
        raise ValueError("owner_id is required")
    if not preset:
        raise ValueError("preset is required")
    if not isinstance(weights, dict):
        raise ValueError("weights must be an object")
    blob = json.dumps(weights)
    now = _now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO fate_weight_overlays(owner_id, preset, weights_json, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(owner_id, preset) DO UPDATE SET
                weights_json=excluded.weights_json,
                updated_at=excluded.updated_at
            """,
            (owner_id, preset, blob, now),
        )
    return weights


def delete_fate_weights(owner_id: str, preset: str) -> None:
    with connect() as conn:
        conn.execute(
            "DELETE FROM fate_weight_overlays WHERE owner_id=? AND preset=?",
            (owner_id, preset),
        )


def _ensure_user_strategies(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS user_strategies (
            id TEXT PRIMARY KEY,
            owner_id TEXT NOT NULL,
            name TEXT NOT NULL,
            spec_json TEXT NOT NULL,
            deck_id TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    cols = {row[1] for row in conn.execute("PRAGMA table_info(user_strategies)")}
    if "deck_id" not in cols:
        conn.execute("ALTER TABLE user_strategies ADD COLUMN deck_id TEXT")


def _ensure_user_rule_column(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    if "rule_preset" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN rule_preset TEXT")
    conn.execute(
        "UPDATE users SET rule_preset='s60' WHERE rule_preset IS NULL OR rule_preset NOT IN ('s30', 's60')"
    )


def _presets_for_archive(row: sqlite3.Row) -> list[str]:
    raw = None
    if row["rules_json"]:
        try:
            raw = json.loads(row["rules_json"])
        except (TypeError, json.JSONDecodeError):
            raw = None
    presets = normalize_rule_presets(raw, fallback=legacy_rule_presets_for(row["id"]))
    return presets or legacy_rule_presets_for(row["id"])


def _ensure_archived_column(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(decks)")}
    if "archived" not in cols:
        conn.execute("ALTER TABLE decks ADD COLUMN archived INTEGER NOT NULL DEFAULT 0")
    rows = conn.execute("SELECT id, rules_json FROM decks").fetchall()
    for row in rows:
        archived = 1 if deck_archived_for_presets(_presets_for_archive(row)) else 0
        conn.execute("UPDATE decks SET archived=? WHERE id=?", (archived, row["id"]))


def _ensure_deck_default_strategy_column(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(decks)")}
    if "default_strategy_id" not in cols:
        conn.execute("ALTER TABLE decks ADD COLUMN default_strategy_id TEXT")


def _ensure_scan_jobs(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scan_jobs (
            id TEXT PRIMARY KEY,
            owner_id TEXT NOT NULL,
            status TEXT NOT NULL,
            result_json TEXT,
            created_at TEXT NOT NULL
        )
        """
    )


def _ensure_admin(conn: sqlite3.Connection) -> str:
    from app.auth import hash_password, normalize_email

    email = normalize_email(ADMIN_EMAIL)
    row = conn.execute("SELECT id, role FROM users WHERE email=?", (email,)).fetchone()
    if row:
        if row["role"] != "admin":
            conn.execute("UPDATE users SET role='admin' WHERE id=?", (row["id"],))
        return row["id"]
    user_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO users(id, email, password_hash, role, created_at) VALUES (?,?,?,?,?)",
        (user_id, email, hash_password(ADMIN_PASSWORD), "admin", _now()),
    )
    return user_id


def _card_names(cards) -> list:
    if not isinstance(cards, list):
        return []
    names: list = []
    for card in cards:
        if not isinstance(card, dict):
            return []
        names.append(card.get("name"))
    return names


def _seed_slowking_on_seeker(cards_json: str | None) -> bool:
    """True when a saved seed still shows Undaunted #85, which is Slowking Prime."""
    from app.catalog import SLOWKING_PRIME_ART

    return SLOWKING_PRIME_ART in (cards_json or "")


def _seed_wrong_named_art(cards_json: str | None) -> bool:
    """True when Mill still shows Ralts or Earthen Vessel for these names.

    The catalog ids were the neighbor cards, and the stored picture matched
    that wrong id, so a same-name refresh would otherwise leave them in place.
    """
    raw = cards_json or ""
    if "Colress's Tenacity" not in raw and "Double Turbo Energy" not in raw:
        return False
    try:
        have = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return False
    for card in have:
        if not isinstance(card, dict):
            continue
        name = card.get("name")
        cid = str(card.get("catalog_id") or "")
        image = str(card.get("image") or "")
        if name == "Colress's Tenacity" and (cid == "sv01-084" or "/sv01/084/" in image):
            return True
        if name == "Double Turbo Energy" and (cid == "sv04-163" or "/sv04/163/" in image):
            return True
    return False


def _seed_misprinted_art(cards_json: str | None) -> bool:
    """True when a saved seed still uses an id whose picture is a different card."""
    from app.catalog import WRONG_PRINT_IDS

    raw = cards_json or ""
    if not any(name in raw for name, _cid in WRONG_PRINT_IDS):
        return False
    try:
        have = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return False
    if not isinstance(have, list):
        return False
    for card in have:
        if not isinstance(card, dict):
            continue
        if (card.get("name"), str(card.get("catalog_id") or "")) in WRONG_PRINT_IDS:
            return True
    return False


def _seed_print_art_stale(cards_json: str | None, want_cards: list) -> bool:
    """True when a saved seed still shows the wrong scan for a pinned print."""
    from app.catalog import PRINT_ART_URLS, _is_tcgdex_asset_url

    if not PRINT_ART_URLS:
        return False
    try:
        have = json.loads(cards_json or "[]")
    except (TypeError, json.JSONDecodeError):
        return False
    want_art = {
        str(card.get("catalog_id") or ""): card.get("image")
        for card in want_cards
        if isinstance(card, dict) and str(card.get("catalog_id") or "") in PRINT_ART_URLS
    }
    if not want_art:
        return False
    for card in have:
        if not isinstance(card, dict):
            continue
        cid = str(card.get("catalog_id") or "")
        stored = str(card.get("image") or "")
        want = str(want_art.get(cid) or "")
        if cid in want_art and stored != want and (not stored or _is_tcgdex_asset_url(stored)):
            return True
    return False


def _card_names_from_json(cards_json: str | None) -> list:
    try:
        return _card_names(json.loads(cards_json or "[]"))
    except (TypeError, json.JSONDecodeError):
        return []


def _upsert_seed_decks(conn: sqlite3.Connection, owner_id: str | None = None) -> None:
    from app.seed import load_seed_payload

    payload = load_seed_payload()
    now = _now()
    from app.seed import SEED_KEYS

    for key in SEED_KEYS:
        if key not in payload:
            continue
        deck = payload[key]
        existing = conn.execute(
            "SELECT id, rules_json, cards_json FROM decks WHERE id=?",
            (deck["id"],),
        ).fetchone()
        presets_json = json.dumps(default_rule_presets_for(deck["id"]))
        want_cards = deck["cards"]
        if existing:
            have_names = _card_names_from_json(existing["cards_json"])
            want_names = _card_names(want_cards)
            # Locked seed names refresh; same-name print swaps stay.
            # Also rewrite a print whose stored scan is the wrong card (CLC 014 was Clefairy).
            if (
                have_names != want_names
                or "/me04/" in (existing["cards_json"] or "")
                or _seed_print_art_stale(existing["cards_json"], want_cards)
                or _seed_slowking_on_seeker(existing["cards_json"])
                or _seed_wrong_named_art(existing["cards_json"])
                or _seed_misprinted_art(existing["cards_json"])
            ):
                conn.execute(
                    "UPDATE decks SET name=?, source=?, cards_json=?, owner_id=COALESCE(owner_id, ?), "
                    "rules_json=COALESCE(rules_json, ?) WHERE id=?",
                    (
                        deck["name"],
                        deck.get("sample"),
                        json.dumps(want_cards),
                        owner_id,
                        presets_json,
                        deck["id"],
                    ),
                )
            else:
                conn.execute(
                    "UPDATE decks SET name=?, source=?, owner_id=COALESCE(owner_id, ?), "
                    "rules_json=COALESCE(rules_json, ?) WHERE id=?",
                    (deck["name"], deck.get("sample"), owner_id, presets_json, deck["id"]),
                )
        else:
            conn.execute(
                "INSERT INTO decks(id, name, source, cards_json, created_at, owner_id, rules_json) "
                "VALUES (?,?,?,?,?,?,?)",
                (
                    deck["id"],
                    deck["name"],
                    deck.get("sample"),
                    json.dumps(want_cards),
                    now,
                    owner_id,
                    presets_json,
                ),
            )
    conn.execute("DELETE FROM decks WHERE id='seed-m'")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_scan_job(owner_id: str) -> str:
    job_id = str(uuid.uuid4())
    with connect() as conn:
        conn.execute(
            "INSERT INTO scan_jobs(id, owner_id, status, result_json, created_at) VALUES (?,?,?,?,?)",
            (job_id, owner_id, "pending", None, _now()),
        )
    return job_id


def get_scan_job(job_id: str, owner_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT id, owner_id, status, result_json FROM scan_jobs WHERE id=? AND owner_id=?",
            (job_id, owner_id),
        ).fetchone()
    if not row:
        return None
    payload = json.loads(row["result_json"]) if row["result_json"] else {}
    return {"id": row["id"], "status": row["status"], **payload}


def finish_scan_job(job_id: str, status: str, payload: dict) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE scan_jobs SET status=?, result_json=? WHERE id=?",
            (status, json.dumps(payload), job_id),
        )


def get_rules() -> FamilyRules:
    with connect() as conn:
        row = conn.execute("SELECT value_json FROM settings WHERE key='rules'").fetchone()
    rules = FamilyRules.from_dict(json.loads(row["value_json"]) if row else {})
    if is_retired_household_rules(rules):
        return standard_60_rules()
    return rules


def save_rules(rules: FamilyRules) -> FamilyRules:
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO settings(key, value_json) VALUES (?, ?)",
            ("rules", json.dumps(rules.to_dict())),
        )
    return rules


def list_decks(owner_id: str | None = None) -> list[dict]:
    with connect() as conn:
        if owner_id:
            rows = conn.execute(
                "SELECT id, name, source, cards_json, created_at, owner_id, rules_json, archived, default_strategy_id FROM decks "
                "WHERE owner_id=? ORDER BY created_at",
                (owner_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, name, source, cards_json, created_at, owner_id, rules_json, archived, default_strategy_id FROM decks ORDER BY created_at"
            ).fetchall()
    decks = []
    for row in rows:
        cards = json.loads(row["cards_json"])
        decks.append(_deck_dict(row, cards))
    return decks


def get_deck(deck_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM decks WHERE id=?", (deck_id,)).fetchone()
    if not row:
        return None
    cards = json.loads(row["cards_json"])
    return _deck_dict(row, cards)


def _deck_dict(row: sqlite3.Row, cards: list) -> dict:
    keys = row.keys()
    presets = _rule_presets_from_row(row)
    return {
        "id": row["id"],
        "name": row["name"],
        "source": row["source"],
        "created_at": row["created_at"],
        "owner_id": row["owner_id"] if "owner_id" in keys else None,
        "count": len(cards),
        "kind": _deck_kind(row["id"]),
        "rule_preset": rule_preset_summary(presets),
        "rule_presets": presets,
        "archived": _row_archived(row, presets),
        "default_strategy_id": row["default_strategy_id"] if "default_strategy_id" in keys else None,
        "cards": _fill_deck_card_images(cards),
    }


def _row_archived(row: sqlite3.Row, presets: list[str]) -> bool:
    keys = row.keys()
    if "archived" in keys and row["archived"] is not None:
        return bool(row["archived"])
    return deck_archived_for_presets(presets)


def _fill_deck_card_images(cards: list) -> list:
    from app.catalog import fill_missing_card_images

    return fill_missing_card_images(cards)


def _rule_presets_from_row(row: sqlite3.Row) -> list[str]:
    raw = None
    if "rules_json" in row.keys() and row["rules_json"]:
        try:
            raw = json.loads(row["rules_json"])
        except (TypeError, json.JSONDecodeError):
            raw = None
    presets = normalize_rule_presets(raw, fallback=legacy_rule_presets_for(row["id"]))
    return presets or legacy_rule_presets_for(row["id"])


def _deck_kind(deck_id: str) -> str:
    return "spare" if deck_id == "seed-spare" else "list"


def _deck_rule_preset(deck_id: str) -> str:
    """Seed lists keep their format tag; household decks without a column used every filter."""
    return rule_preset_summary(legacy_rule_presets_for(deck_id))


def save_deck(
    name: str,
    cards: list[dict],
    source: str | None = None,
    deck_id: str | None = None,
    owner_id: str | None = None,
    rule_presets: list[str] | None = None,
) -> dict:
    from app.catalog import fill_missing_card_images

    deck_id = deck_id or str(uuid.uuid4())
    now = _now()
    cards = fill_missing_card_images(cards)
    with connect() as conn:
        existing = conn.execute("SELECT id, rules_json FROM decks WHERE id=?", (deck_id,)).fetchone()
        if rule_presets is not None:
            presets = normalize_rule_presets(rule_presets)
            if not presets:
                raise ValueError("Keep at least one rule.")
        elif not existing:
            presets = default_rule_presets_for(deck_id)
        elif existing["rules_json"]:
            presets = None
        else:
            presets = legacy_rule_presets_for(deck_id)
        archived = None if presets is None else (1 if deck_archived_for_presets(presets) else 0)
        if existing:
            if presets is None:
                conn.execute(
                    "UPDATE decks SET name=?, source=?, cards_json=?, owner_id=COALESCE(owner_id, ?) WHERE id=?",
                    (name, source, json.dumps(cards), owner_id, deck_id),
                )
            else:
                conn.execute(
                    "UPDATE decks SET name=?, source=?, cards_json=?, owner_id=COALESCE(owner_id, ?), "
                    "rules_json=?, archived=? WHERE id=?",
                    (name, source, json.dumps(cards), owner_id, json.dumps(presets), archived, deck_id),
                )
        else:
            stored = presets or default_rule_presets_for(deck_id)
            conn.execute(
                "INSERT INTO decks(id, name, source, cards_json, created_at, owner_id, rules_json, archived) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    deck_id,
                    name,
                    source,
                    json.dumps(cards),
                    now,
                    owner_id,
                    json.dumps(stored),
                    1 if deck_archived_for_presets(stored) else 0,
                ),
            )
    return get_deck(deck_id)


def set_deck_default_strategy(deck_id: str, strategy_id: str | None) -> dict | None:
    stored = (strategy_id or "").strip() or None
    with connect() as conn:
        conn.execute(
            "UPDATE decks SET default_strategy_id=? WHERE id=?",
            (stored, deck_id),
        )
    return get_deck(deck_id)


def delete_deck(deck_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM decks WHERE id=?", (deck_id,))


def save_simulation(record: dict) -> dict:
    with connect() as conn:
        conn.execute(
            "INSERT INTO simulations(id, created_at, question, record_json) VALUES (?,?,?,?)",
            (record["id"], record["created_at"], record.get("question"), json.dumps(record)),
        )
    return record


def list_simulations(limit: int = 200) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, created_at, question, record_json FROM simulations ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    out = []
    for row in rows:
        record = json.loads(row["record_json"])
        out.append(
            {
                "id": row["id"],
                "created_at": row["created_at"],
                "question": row["question"],
                "win_rate_a": record.get("results", {}).get("win_rate_a"),
                "games": record.get("method", {}).get("games"),
                "learning": record.get("learning", {}).get("insights", [])[:3],
                "deck_a": (record.get("decks") or {}).get("a", {}).get("name"),
                "deck_b": (record.get("decks") or {}).get("b", {}).get("name"),
                "deck_a_id": (record.get("decks") or {}).get("a", {}).get("id"),
                "deck_b_id": (record.get("decks") or {}).get("b", {}).get("id"),
                "strategy_a": (record.get("strategy_labels") or {}).get("a")
                or (record.get("strategies") or {}).get("a", {}).get("name"),
                "strategy_b": (record.get("strategy_labels") or {}).get("b")
                or (record.get("strategies") or {}).get("b", {}).get("name"),
            }
        )
    return out


def get_simulation(sim_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT record_json FROM simulations WHERE id=?", (sim_id,)).fetchone()
    return json.loads(row["record_json"]) if row else None


def validate_lab_script_text(script_text: object) -> str | None:
    if script_text is None:
        return None
    if not isinstance(script_text, str):
        raise ValueError("script_text must be text")
    if "\x00" in script_text:
        raise ValueError("script_text must be text")
    if len(script_text) > LAB_SCRIPT_MAX_CHARS:
        raise ValueError(f"script_text must be at most {LAB_SCRIPT_MAX_CHARS} characters")
    return script_text or None


def _lab_experiment_from_row(row: sqlite3.Row, *, include_script: bool) -> dict:
    keys = row.keys()
    blob = {
        "id": row["id"],
        "owner_id": row["owner_id"],
        "question": row["question"],
        "conclusion": row["conclusion"] if "conclusion" in keys else None,
        "cells": json.loads(row["cells_json"] or "[]"),
        "queries": json.loads(row["queries_json"] or "[]"),
        "games": row["games"],
        "seed": row["seed"],
        "results": json.loads(row["results_json"]) if row["results_json"] else None,
        "locked_cell_id": row["locked_cell_id"],
        "lock_reason": row["lock_reason"],
        "script_present": bool(row["script_text"]),
        "script_executable": bool(row["script_executable"]) if "script_executable" in keys else False,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
    if include_script:
        blob["script_text"] = row["script_text"]
    from app.lab.report import attach_report

    return attach_report(blob)


def get_lab_experiment(exp_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM lab_experiments WHERE id=?", (exp_id,)).fetchone()
    if not row:
        return None
    return _lab_experiment_from_row(row, include_script=True)


def list_lab_experiments(owner_id: str | None = None, limit: int = 50) -> list[dict]:
    with connect() as conn:
        if owner_id:
            rows = conn.execute(
                "SELECT * FROM lab_experiments WHERE owner_id=? ORDER BY updated_at DESC LIMIT ?",
                (owner_id, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM lab_experiments ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
    return [_lab_experiment_from_row(row, include_script=False) for row in rows]


def save_lab_experiment(
    *,
    owner_id: str,
    question: str | None = None,
    cells: list | dict | None = None,
    queries: list | dict | None = None,
    games: int | None = None,
    seed: int | None = None,
    results: dict | list | None = None,
    locked_cell_id: str | None = None,
    lock_reason: str | None = None,
    script_text: str | None = None,
    conclusion: str | None = None,
    exp_id: str | None = None,
) -> dict:
    if not owner_id:
        raise ValueError("owner_id is required")
    script = validate_lab_script_text(script_text)
    from app.lab.sandbox import classify_lab_script

    executable = 1 if classify_lab_script(script).executable else 0
    cells_json = json.dumps(cells if cells is not None else [])
    queries_json = json.dumps(queries if queries is not None else [])
    results_json = json.dumps(results) if results is not None else None
    exp_id = exp_id or str(uuid.uuid4())
    now = _now()
    with connect() as conn:
        existing = conn.execute("SELECT id FROM lab_experiments WHERE id=?", (exp_id,)).fetchone()
        if existing:
            conn.execute(
                """
                UPDATE lab_experiments SET question=?, conclusion=?, cells_json=?, queries_json=?, games=?, seed=?,
                    results_json=?, locked_cell_id=?, lock_reason=?, script_text=?, script_executable=?, updated_at=?
                WHERE id=?
                """,
                (
                    question,
                    conclusion,
                    cells_json,
                    queries_json,
                    games,
                    seed,
                    results_json,
                    locked_cell_id,
                    lock_reason,
                    script,
                    executable,
                    now,
                    exp_id,
                ),
            )
        else:
            conn.execute(
                """
                INSERT INTO lab_experiments(
                    id, owner_id, question, conclusion, cells_json, queries_json, games, seed,
                    results_json, locked_cell_id, lock_reason, script_text, script_executable, created_at, updated_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    exp_id,
                    owner_id,
                    question,
                    conclusion,
                    cells_json,
                    queries_json,
                    games,
                    seed,
                    results_json,
                    locked_cell_id,
                    lock_reason,
                    script,
                    executable,
                    now,
                    now,
                ),
            )
    saved = get_lab_experiment(exp_id)
    if not saved:
        raise RuntimeError("lab experiment was not saved")
    return saved


def _user_strategy_from_row(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "owner_id": row["owner_id"],
        "name": row["name"],
        "spec": json.loads(row["spec_json"]),
        "deck_id": row["deck_id"] if "deck_id" in row.keys() else None,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def get_user_strategy(strategy_id: str) -> dict | None:
    raw = (strategy_id or "").strip()
    if raw.startswith("user:"):
        raw = raw[5:]
    if not raw:
        return None
    with connect() as conn:
        row = conn.execute("SELECT * FROM user_strategies WHERE id=?", (raw,)).fetchone()
    return _user_strategy_from_row(row) if row else None


def list_user_strategies(owner_id: str, limit: int | None = None) -> list[dict]:
    if not owner_id:
        return []
    with connect() as conn:
        if limit is None:
            rows = conn.execute(
                "SELECT * FROM user_strategies WHERE owner_id=? ORDER BY updated_at DESC",
                (owner_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM user_strategies WHERE owner_id=? ORDER BY updated_at DESC LIMIT ?",
                (owner_id, limit),
            ).fetchall()
    return [_user_strategy_from_row(row) for row in rows]


def list_all_user_strategies() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM user_strategies ORDER BY updated_at DESC"
        ).fetchall()
    return [_user_strategy_from_row(row) for row in rows]


def list_deck_user_strategies(owner_id: str, deck_id: str) -> list[dict]:
    if not owner_id:
        return []
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM user_strategies
            WHERE owner_id=? AND (deck_id=? OR deck_id IS NULL OR deck_id='')
            ORDER BY updated_at DESC
            """,
            (owner_id, deck_id),
        ).fetchall()
    return [_user_strategy_from_row(row) for row in rows]


def save_user_strategy(
    *,
    owner_id: str,
    name: str,
    spec: dict,
    strategy_id: str | None = None,
    deck_id: str | None = None,
) -> dict:
    if not owner_id:
        raise ValueError("owner_id is required")
    title = (name or "").strip() or "Saved strategy"
    if not isinstance(spec, dict):
        raise ValueError("spec must be an object")
    from app.engine.strategies import StrategySpec

    blob = StrategySpec.from_dict(spec).to_dict()
    if strategy_id is None or strategy_id == "":
        raw_id = ""
    elif not isinstance(strategy_id, str):
        raise ValueError("id must be a string")
    else:
        raw_id = strategy_id.strip()
    if raw_id.startswith("user:"):
        raw_id = raw_id[5:]
    strategy_id = raw_id or str(uuid.uuid4())
    now = _now()
    spec_json = json.dumps(blob)
    with connect() as conn:
        existing = conn.execute(
            "SELECT id, owner_id, deck_id FROM user_strategies WHERE id=?",
            (strategy_id,),
        ).fetchone()
        old_deck_id = existing["deck_id"] if existing else None
        if existing:
            if existing["owner_id"] != owner_id:
                raise ValueError("strategy not found")
            bound = deck_id if deck_id is not None else existing["deck_id"]
            conn.execute(
                "UPDATE user_strategies SET name=?, spec_json=?, deck_id=?, updated_at=? WHERE id=?",
                (title, spec_json, bound, now, strategy_id),
            )
            if old_deck_id and bound != old_deck_id:
                option_id = f"user:{strategy_id}"
                conn.execute(
                    "UPDATE decks SET default_strategy_id=NULL WHERE id=? AND default_strategy_id IN (?, ?)",
                    (old_deck_id, strategy_id, option_id),
                )
        else:
            conn.execute(
                """
                INSERT INTO user_strategies(id, owner_id, name, spec_json, deck_id, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?)
                """,
                (strategy_id, owner_id, title, spec_json, deck_id, now, now),
            )
    saved = get_user_strategy(strategy_id)
    if not saved:
        raise RuntimeError("strategy was not saved")
    return saved


def delete_user_strategy(owner_id: str, strategy_id: str) -> bool:
    raw = (strategy_id or "").strip()
    if raw.startswith("user:"):
        raw = raw[5:]
    if not owner_id or not raw:
        return False
    option_id = f"user:{raw}"
    with connect() as conn:
        row = conn.execute(
            "SELECT id, owner_id FROM user_strategies WHERE id=?",
            (raw,),
        ).fetchone()
        if not row or row["owner_id"] != owner_id:
            return False
        conn.execute("DELETE FROM user_strategies WHERE id=?", (raw,))
        conn.execute(
            "UPDATE decks SET default_strategy_id=NULL WHERE default_strategy_id IN (?, ?)",
            (raw, option_id),
        )
    return True


def get_chat(chat_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM chats WHERE id=?", (chat_id,)).fetchone()
    if not row:
        return None
    keys = row.keys()
    return {
        "id": row["id"],
        "title": row["title"],
        "messages": json.loads(row["messages_json"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "agent_id": row["agent_id"] if "agent_id" in keys else None,
        "owner_id": row["owner_id"] if "owner_id" in keys else None,
    }


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _chat_preview(messages: list[dict]) -> str:
    for msg in reversed(messages):
        content = (msg.get("content") or "").strip()
        if content:
            return content.replace("\n", " ")[:140]
    return ""


def list_chats(query: str | None = None, limit: int = 80, owner_id: str | None = None) -> list[dict]:
    q = (query or "").strip()
    with connect() as conn:
        params: list = []
        where = []
        if owner_id:
            where.append("owner_id=?")
            params.append(owner_id)
        if q:
            like = f"%{_escape_like(q)}%"
            where.append("(title LIKE ? ESCAPE '\\' OR messages_json LIKE ? ESCAPE '\\')")
            params.extend([like, like])
        clause = f"WHERE {' AND '.join(where)}" if where else ""
        params.append(limit)
        rows = conn.execute(
            f"SELECT id, title, messages_json, created_at, updated_at, owner_id FROM chats {clause} "
            "ORDER BY updated_at DESC LIMIT ?",
            params,
        ).fetchall()
    out = []
    for row in rows:
        messages = json.loads(row["messages_json"] or "[]")
        out.append(
            {
                "id": row["id"],
                "title": row["title"] or "Family cup chat",
                "preview": _chat_preview(messages),
                "turns": sum(1 for msg in messages if msg.get("role") == "user"),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
        )
    return out


def delete_chat(chat_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM chats WHERE id=?", (chat_id,))


def save_chat(
    messages: list[dict],
    chat_id: str | None = None,
    title: str | None = None,
    agent_id: str | None = None,
    owner_id: str | None = None,
) -> dict:
    chat_id = chat_id or str(uuid.uuid4())
    now = _now()
    if not title:
        title = next((m["content"][:48] for m in messages if m.get("role") == "user"), "Family cup chat")
    with connect() as conn:
        existing = conn.execute("SELECT id, agent_id FROM chats WHERE id=?", (chat_id,)).fetchone()
        if existing:
            stored_agent = agent_id if agent_id is not None else existing["agent_id"]
            conn.execute(
                "UPDATE chats SET title=?, messages_json=?, updated_at=?, agent_id=?, owner_id=COALESCE(owner_id, ?) WHERE id=?",
                (title, json.dumps(messages), now, stored_agent, owner_id, chat_id),
            )
        else:
            conn.execute(
                "INSERT INTO chats(id, title, messages_json, created_at, updated_at, agent_id, owner_id) VALUES (?,?,?,?,?,?,?)",
                (chat_id, title, json.dumps(messages), now, now, agent_id, owner_id),
            )
    return get_chat(chat_id)


def get_user_by_email(email: str) -> dict | None:
    from app.auth import public_user

    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not row:
        return None
    user = public_user(row)
    user["password_hash"] = row["password_hash"]
    return user


def get_user_by_id(user_id: str) -> dict | None:
    from app.auth import public_user

    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    return public_user(row) if row else None


def set_user_rule(user_id: str, preset: str) -> dict:
    from app.engine.models import SELECTABLE_RULE_PRESETS, canonical_rule_key

    key = canonical_rule_key(preset)
    if key not in SELECTABLE_RULE_PRESETS:
        raise ValueError("Choose Standard 30 or Standard 60")
    with connect() as conn:
        conn.execute("UPDATE users SET rule_preset=? WHERE id=?", (key, user_id))
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError("User not found")
    return user


def create_user(email: str, password_hash: str, role: str = "member") -> dict:
    from app.auth import public_user

    user_id = str(uuid.uuid4())
    now = _now()
    with connect() as conn:
        conn.execute(
            "INSERT INTO users(id, email, password_hash, role, created_at) VALUES (?,?,?,?,?)",
            (user_id, email, password_hash, role, now),
        )
        row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    return public_user(row)


def list_users() -> list[dict]:
    from app.auth import public_user

    with connect() as conn:
        rows = conn.execute("SELECT * FROM users ORDER BY created_at").fetchall()
    return [public_user(row) for row in rows]


def create_session(user_id: str) -> str:
    from app.auth import new_session_token
    from app.config import SESSION_DAYS

    token = new_session_token()
    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=SESSION_DAYS)
    with connect() as conn:
        conn.execute(
            "INSERT INTO sessions(token, user_id, created_at, expires_at) VALUES (?,?,?,?)",
            (token, user_id, now.isoformat(), expires.isoformat()),
        )
    return token


def delete_session(token: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token=?", (token,))


def user_from_session(token: str | None) -> dict | None:
    from app.auth import public_user

    if not token:
        return None
    with connect() as conn:
        row = conn.execute(
            "SELECT users.*, sessions.expires_at AS session_expires FROM sessions "
            "JOIN users ON users.id = sessions.user_id WHERE sessions.token=?",
            (token,),
        ).fetchone()
        if not row:
            return None
        expires = datetime.fromisoformat(row["session_expires"])
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if expires < datetime.now(timezone.utc):
            conn.execute("DELETE FROM sessions WHERE token=?", (token,))
            return None
        return public_user(row)
