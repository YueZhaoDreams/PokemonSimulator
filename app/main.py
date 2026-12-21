from __future__ import annotations

import asyncio
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path

from PIL import UnidentifiedImageError
from fastapi import Body, Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.ai.coach import ask_coach, ask_coach_events
from app.ai.cursor_agent import start_cursor_runtime, stop_cursor_runtime
from app.ai.llm import provider_status
from app.ai.tools import reset_viewer, use_viewer
from app.auth import hash_password, normalize_email, valid_email, verify_password
from app.catalog import PREFERRED_IDS, fill_missing_card_image, lookup_seed_card, resolve_name, search_local, fetch_full, normalize_card
from app.dual_type import dual_type_record, is_dual_category, search_dual_type
from app.pad import species as pad_species
from app.pad.gallery import load_hashes, rank
from app.pad.species import (
    HttpxTransport,
    build_entry,
    catalog_rows,
    load_name_index,
    parse_names,
    search_species,
    suggestion_row,
)
from app.recognition.images import dhash, load_image
from app.config import SAMPLES_DIR, SESSION_COOKIE, SESSION_DAYS, SESSION_SECURE, STATIC_DIR, UPLOADS_DIR
from app.db import (
    create_session,
    create_scan_job,
    create_user,
    delete_deck,
    delete_user_strategy,
    delete_session,
    finish_scan_job,
    get_deck,
    get_fate_weights,
    get_lab_experiment,
    set_user_rule,
    get_rules,
    get_scan_job,
    get_simulation,
    get_user_strategy,
    get_user_by_email,
    get_user_by_id,
    init_db,
    delete_chat,
    get_chat,
    list_chats,
    list_decks,
    list_lab_experiments,
    list_simulations,
    list_users,
    save_deck,
    save_fate_weights,
    save_lab_experiment,
    save_rules,
    save_simulation,
    save_user_strategy,
    set_deck_default_strategy,
    user_from_session,
)
from app.engine.models import (
    Card,
    FamilyRules,
    RULE_PRESETS,
    SELECTABLE_RULE_PRESETS,
    rules_for_user,
    default_rule_presets_for,
    infer_rule_preset_from_rules,
    normalize_rule_presets,
    resolve_simulation_rules,
    rule_preset_label,
    rules_from_preset,
)
from app.engine.fate import compare_lists, compute_ceilings, compute_metrics, rank_swaps
from app.engine.fate.search import resolve_pool, search as search_fate
from app.engine.montecarlo import run_simulation
from app.engine.overlay import OverlayError
from app.engine.probability import draw_probability
from app.engine.deck_play import attach_deck_play, recorded_deck_strategy_id, resolve_deck_strategy, strategies_for_deck, strategy_label_for
from app.lab.owned import listed_strategies_for, lock_lab_cell, user_strategy_option_id
from app.engine.trades import suggest_trades
from app.lab.report import payload_cells, payload_conclusion, payload_results
from app.lab.runner import run_lab_experiment
from app.lab.sandbox import run_lab_script
from app.recognition.pipeline import recognize_image

_SCAN_JOBS = ThreadPoolExecutor(max_workers=1)


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        samesite="lax",
        secure=SESSION_SECURE,
        max_age=SESSION_DAYS * 24 * 60 * 60,
        path="/",
    )


def require_user(request: Request) -> dict:
    user = user_from_session(request.cookies.get(SESSION_COOKIE))
    if not user:
        raise HTTPException(401, "Sign in required")
    return user


def require_admin(user: dict = Depends(require_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    return user


def _can_use_deck(user: dict, deck: dict | None) -> bool:
    if not deck:
        return False
    if user.get("role") == "admin":
        return True
    return deck.get("owner_id") == user["id"]


def _owned_cards(user_id: str) -> list[Card]:
    cards: list[Card] = []
    for deck in list_decks(owner_id=user_id):
        if deck.get("archived"):
            continue
        cards.extend(Card.from_dict(raw) for raw in deck["cards"])
    return cards


def _can_use_chat(user: dict, chat: dict | None) -> bool:
    if not chat:
        return False
    if user.get("role") == "admin":
        return True
    return chat.get("owner_id") == user["id"]


def _can_use_experiment(user: dict, experiment: dict | None) -> bool:
    if not experiment:
        return False
    if user.get("role") == "admin":
        return True
    return experiment.get("owner_id") == user["id"]


def _visible_decks(user: dict) -> list[dict]:
    if user.get("role") == "admin":
        decks = list_decks()
    else:
        decks = list_decks(owner_id=user["id"])
    return [attach_deck_play(deck, user) for deck in decks]


def _rule_presets_from_payload(payload: dict, *, default: list[str] | None = None) -> list[str] | None:
    if "rule_presets" in payload:
        raw = payload.get("rule_presets")
    elif payload.get("rule_preset") and str(payload.get("rule_preset")).lower() != "any":
        raw = [payload.get("rule_preset")]
    elif default is not None:
        raw = default
    else:
        return None
    presets = normalize_rule_presets(raw)
    if not presets:
        raise HTTPException(400, "Keep at least one rule.")
    return presets


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    await start_cursor_runtime()
    try:
        yield
    finally:
        await stop_cursor_runtime()


app = FastAPI(title="Family Pokémon TCG Simulator", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
if SAMPLES_DIR.exists():
    app.mount("/samples", StaticFiles(directory=SAMPLES_DIR), name="samples")


@app.get("/", response_class=HTMLResponse)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "ai": provider_status(), "rules": get_rules().to_dict()}


@app.post("/api/auth/register")
def api_register(payload: dict, response: Response) -> dict:
    from app.auth import MIN_PASSWORD_LEN

    email = normalize_email(payload.get("email") or "")
    password = payload.get("password") or ""
    if not valid_email(email):
        raise HTTPException(400, "A valid email is required")
    if len(password) < MIN_PASSWORD_LEN:
        raise HTTPException(400, f"Password must be at least {MIN_PASSWORD_LEN} characters")
    if get_user_by_email(email):
        raise HTTPException(409, "That email is already registered")
    try:
        user = create_user(email, hash_password(password), role="member")
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise HTTPException(409, "That email is already registered") from exc
        raise
    token = create_session(user["id"])
    _set_session_cookie(response, token)
    return user


@app.post("/api/auth/login")
def api_login(payload: dict, response: Response) -> dict:
    email = normalize_email(payload.get("email") or "")
    password = payload.get("password") or ""
    stored = get_user_by_email(email)
    if not stored or not verify_password(password, stored["password_hash"]):
        raise HTTPException(401, "Wrong email or password")
    token = create_session(stored["id"])
    _set_session_cookie(response, token)
    return {
        "id": stored["id"],
        "email": stored["email"],
        "role": stored["role"],
        "created_at": stored["created_at"],
        "rule_preset": stored.get("rule_preset") or "s60",
    }


@app.post("/api/auth/logout")
def api_logout(request: Request, response: Response) -> dict:
    delete_session(request.cookies.get(SESSION_COOKIE) or "")
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"ok": True}


@app.get("/api/auth/me")
def api_me(user: dict = Depends(require_user)) -> dict:
    return user


@app.get("/api/users")
def api_users(_admin: dict = Depends(require_admin)) -> list:
    return list_users()


@app.get("/api/rules")
def api_rules(user: dict = Depends(require_user)) -> dict:
    return rules_for_user(user).to_dict()


@app.put("/api/me/rule")
def api_put_my_rule(payload: dict, user: dict = Depends(require_user)) -> dict:
    try:
        return set_user_rule(user["id"], str(payload.get("preset") or ""))
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/rule-presets")
def api_rule_presets(_user: dict = Depends(require_user)) -> list:
    out = []
    for key in SELECTABLE_RULE_PRESETS:
        rules = RULE_PRESETS[key]
        blob = rules.to_dict()
        blob["preset"] = key
        blob["label"] = rule_preset_label(key)
        out.append(blob)
    return out


@app.put("/api/rules")
def api_put_rules(payload: dict, _admin: dict = Depends(require_admin)) -> dict:
    if payload.get("preset"):
        return save_rules(rules_from_preset(str(payload["preset"]))).to_dict()
    return save_rules(FamilyRules.from_dict(payload)).to_dict()


@app.get("/api/strategies")
def api_strategies(user: dict = Depends(require_user)) -> list:
    return listed_strategies_for(user)


@app.get("/api/decks")
def api_decks(user: dict = Depends(require_user)) -> list:
    return _visible_decks(user)


@app.get("/api/decks/{deck_id}")
def api_deck(deck_id: str, user: dict = Depends(require_user)) -> dict:
    deck = get_deck(deck_id)
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    return attach_deck_play(deck, user)


@app.post("/api/decks")
def api_create_deck(payload: dict, user: dict = Depends(require_user)) -> dict:
    name = payload.get("name") or "Untitled set"
    requested_id = payload.get("id")
    if requested_id:
        existing = get_deck(requested_id)
        if existing:
            if not _can_use_deck(user, existing):
                raise HTTPException(409, "Deck id already exists")
            cards = existing["cards"]
            if "cards" in payload and payload["cards"] is not None:
                cards = payload["cards"]
            return attach_deck_play(
                save_deck(
                    name,
                    cards,
                    source=payload.get("source", existing.get("source")),
                    deck_id=requested_id,
                    rule_presets=_rule_presets_from_payload(payload),
                ),
                user,
            )
    cards = payload.get("cards") or []
    return attach_deck_play(
        save_deck(
            name,
            cards,
            source=payload.get("source"),
            deck_id=requested_id,
            owner_id=user["id"],
            rule_presets=_rule_presets_from_payload(
                payload, default=[user.get("rule_preset") or "s60"]
            ),
        ),
        user,
    )


@app.put("/api/decks/{deck_id}")
def api_update_deck(deck_id: str, payload: dict, user: dict = Depends(require_user)) -> dict:
    existing = get_deck(deck_id)
    if not _can_use_deck(user, existing):
        raise HTTPException(404, "Deck not found")
    cards = existing["cards"]
    if "cards" in payload and payload["cards"] is not None:
        cards = payload["cards"]
    return attach_deck_play(
        save_deck(
            payload.get("name") or existing["name"],
            cards,
            source=payload.get("source", existing.get("source")),
            deck_id=deck_id,
            owner_id=existing.get("owner_id") or user["id"],
            rule_presets=_rule_presets_from_payload(payload),
        ),
        user,
    )


@app.post("/api/decks/{deck_id}/default-strategy")
def api_set_deck_default_strategy(deck_id: str, payload: dict, user: dict = Depends(require_user)) -> dict:
    existing = get_deck(deck_id)
    if not _can_use_deck(user, existing):
        raise HTTPException(404, "Deck not found")
    strategy_id = str(payload.get("strategy_id") or "").strip()
    if not strategy_id:
        raise HTTPException(400, "strategy_id required")
    owner = get_user_by_id(existing.get("owner_id") or "") or user
    plays = strategies_for_deck(existing, owner)
    match = next((row for row in plays if row.get("id") == strategy_id or row.get("name") == strategy_id), None)
    if not match:
        raise HTTPException(400, "That strategy is not on this set")
    saved = set_deck_default_strategy(deck_id, match["id"])
    return attach_deck_play(saved, user)


@app.delete("/api/decks/{deck_id}")
def api_delete_deck(deck_id: str, user: dict = Depends(require_user)) -> dict:
    existing = get_deck(deck_id)
    if not _can_use_deck(user, existing):
        raise HTTPException(404, "Deck not found")
    if str(deck_id).startswith("seed-"):
        raise HTTPException(400, "Starter sets cannot be deleted")
    delete_deck(deck_id)
    return {"ok": True}


@app.get("/api/pad/dex")
def api_pad_dex(_user: dict = Depends(require_user)) -> dict:
    with HttpxTransport() as transport:
        index = load_name_index(transport)
    return {"results": catalog_rows(index)}


@app.get("/api/pad/species")
def api_pad_species(q: str, _user: dict = Depends(require_user)) -> dict:
    if not str(q or "").strip():
        raise HTTPException(400, "name required")
    found = search_species(q)
    if found.get("match") == "none":
        raise HTTPException(404, "Not found")
    return found


@app.get("/api/pad/species/{species_id}")
def api_pad_species_id(species_id: int, _user: dict = Depends(require_user)) -> dict:
    with HttpxTransport() as transport:
        try:
            entry = build_entry(species_id, transport)
        except LookupError as exc:
            raise HTTPException(404, "Not found") from exc
    return {"match": "one", "entry": entry}


def _pad_suggestion_names(species_ids: list[int]) -> list[dict]:
    path = pad_species.CACHE / "species_names.csv"
    index = parse_names(path.read_text(encoding="utf-8")) if path.exists() else {}
    return [suggestion_row(species_id, index) for species_id in species_ids]


@app.post("/api/pad/photo")
async def api_pad_photo(file: UploadFile = File(...), _user: dict = Depends(require_user)) -> dict:
    raw = await file.read()
    if not raw:
        raise HTTPException(400, "That photo was empty.")
    try:
        ranked = rank(dhash(load_image(raw)), load_hashes(pad_species.CACHE))
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(400, "That photo could not be read.") from exc
    if ranked["match"] == "none":
        return {"match": "none", "results": []}
    if ranked["match"] == "many":
        return {"match": "many", "results": _pad_suggestion_names(ranked["ids"])}
    with HttpxTransport() as transport:
        try:
            entry = build_entry(ranked["id"], transport)
        except LookupError as exc:
            raise HTTPException(404, "Not found") from exc
    return {"match": "one", "entry": entry}


@app.get("/api/cards/search")
def api_card_search(
    q: str = "",
    scope: str = "all",
    category: str = "",
    sort: str = "attack",
    _user: dict = Depends(require_user),
) -> list:
    if is_dual_category(category) or is_dual_category(q):
        query = "" if is_dual_category(q) else q
        return search_dual_type(query, sort=sort)
    remote = str(scope or "all").lower() != "local"
    return search_local(q, remote=remote)


@app.post("/api/cards/resolve")
def api_resolve(payload: dict, _user: dict = Depends(require_user)) -> dict:
    cid = str(payload.get("id") or payload.get("catalog_id") or "").strip()
    name = str(payload.get("name") or "").strip()
    if cid:
        dual = dual_type_record(cid)
        if dual:
            return fill_missing_card_image(dual)
        seed = lookup_seed_card(catalog_id=cid)
        if seed:
            return fill_missing_card_image(seed.to_dict())
        try:
            return fill_missing_card_image(normalize_card(fetch_full(cid)).to_dict())
        except Exception:
            pass
    if name:
        seed = lookup_seed_card(name=name)
        if seed:
            return fill_missing_card_image(seed.to_dict())
    if not name:
        raise HTTPException(400, "name required")
    pin = PREFERRED_IDS.get(name)
    if pin and pin != cid:
        seed = lookup_seed_card(name, pin)
        if seed:
            return fill_missing_card_image(seed.to_dict())
        try:
            return fill_missing_card_image(normalize_card(fetch_full(pin)).to_dict())
        except Exception:
            pass
    try:
        return fill_missing_card_image(resolve_name(name, payload.get("prefer")).to_dict())
    except Exception as exc:
        raise HTTPException(502, "Could not resolve that card") from exc


@app.post("/api/recognize")
async def api_recognize(
    file: UploadFile = File(...),
    save_as: str | None = Form(None),
    user: dict = Depends(require_user),
) -> dict:
    raw = await file.read()
    if not raw:
        raise HTTPException(400, "That photo was empty. Take it again or search by name.")
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "upload.jpg").suffix or ".jpg"
    stored = UPLOADS_DIR / f"{uuid.uuid4()}{suffix}"
    await asyncio.to_thread(stored.write_bytes, raw)
    job_id = create_scan_job(user["id"])
    _SCAN_JOBS.submit(_run_scan_job, job_id, raw, file.filename or stored.name, user["id"], save_as)
    return {"job_id": job_id, "status": "pending"}


@app.get("/api/recognize/jobs/{job_id}")
def api_recognize_job(job_id: str, user: dict = Depends(require_user)) -> dict:
    job = get_scan_job(job_id, user["id"])
    if not job:
        raise HTTPException(404, "Scan not found")
    return job


def _run_scan_job(job_id: str, raw: bytes, filename: str, owner_id: str, save_as: str | None) -> None:
    try:
        result = recognize_image(raw, filename=filename)
        result["cards"] = [fill_missing_card_image(c) for c in result.get("cards") or []]
        if save_as and result.get("cards"):
            result["saved_deck"] = save_deck(
                save_as,
                result["cards"],
                source=filename,
                owner_id=owner_id,
                rule_presets=default_rule_presets_for(None),
            )
        finish_scan_job(job_id, "done", result)
    except UnidentifiedImageError:
        finish_scan_job(job_id, "error", {"error": "Could not read that photo. Search by name instead."})
    except Exception:
        finish_scan_job(job_id, "error", {"error": "Could not read that photo. Search by name instead."})


@app.post("/api/recognize/learn")
def api_learn_crop(payload: dict, _user: dict = Depends(require_user)) -> dict:
    name = (payload.get("name") or "").strip()
    raw = payload.get("jpeg_b64") or ""
    if not name or not raw:
        raise HTTPException(400, "name and jpeg_b64 required")
    from app.recognition.pipeline import learn_crop
    from app.recognition.images import load_image
    import base64

    image = load_image(base64.b64decode(raw))
    return learn_crop(image, name, source="user")


@app.post("/api/probability")
def api_probability(payload: dict, user: dict = Depends(require_user)) -> dict:
    deck = get_deck(payload.get("deck_id") or "")
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    names = [c["name"] for c in deck["cards"]]
    return draw_probability(payload.get("card_name") or "", names, int(payload.get("draw") or 7))


@app.get("/api/decks/{deck_id}/fate/ceilings")
def api_fate_ceilings(deck_id: str, rule_preset: str | None = None, user: dict = Depends(require_user)) -> dict:
    deck = get_deck(deck_id)
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    try:
        rules = resolve_simulation_rules(rule_preset=rule_preset, decks=[deck], fallback=rules_for_user(user))
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    report = compute_ceilings(
        [Card.from_dict(c) for c in deck["cards"]],
        rules,
        preset=infer_rule_preset_from_rules(rules),
    )
    report["deck_id"] = deck["id"]
    report["deck_name"] = deck["name"]
    return report


@app.get("/api/decks/{deck_id}/fate/kg")
def api_fate_kg(deck_id: str, user: dict = Depends(require_user)) -> dict:
    from collections import Counter

    from app.engine.fate.kg import build_catalog_kg, induce

    deck = get_deck(deck_id)
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    cards = [Card.from_dict(c) for c in deck["cards"]]
    graph = induce(build_catalog_kg(cards, rules_for_user(user)), Counter(c.name for c in cards))
    body = graph.to_dict()
    body["deck_id"] = deck["id"]
    body["deck_name"] = deck["name"]
    return body


@app.get("/api/decks/{deck_id}/fate/metrics")
def api_fate_metrics(deck_id: str, rule_preset: str | None = None, user: dict = Depends(require_user)) -> dict:
    from collections import Counter

    from app.engine.fate.kg import build_catalog_kg, induce

    deck = get_deck(deck_id)
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    try:
        rules = resolve_simulation_rules(rule_preset=rule_preset, decks=[deck], fallback=rules_for_user(user))
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    cards = [Card.from_dict(c) for c in deck["cards"]]
    graph = induce(build_catalog_kg(cards, rules), Counter(c.name for c in cards))
    report = compute_metrics(graph, rules, cards)
    report["deck_id"] = deck["id"]
    report["deck_name"] = deck["name"]
    return report


@app.post("/api/decks/{deck_id}/fate/swaps")
def api_fate_swaps(deck_id: str, payload: dict, user: dict = Depends(require_user)) -> dict:
    deck = get_deck(deck_id)
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    add = payload.get("add")
    if not isinstance(add, str) or not add.strip():
        raise HTTPException(400, "add is required")
    try:
        rules = resolve_simulation_rules(
            rule_preset=payload.get("rule_preset"),
            decks=[deck],
            fallback=rules_for_user(user),
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    preset = infer_rule_preset_from_rules(rules)
    if preset not in {"s30", "s60"}:
        preset = "s60" if rules.deck_size >= 60 else "s30"
    if payload.get("save") and not isinstance(payload.get("weights"), dict):
        raise HTTPException(400, "save requires a weights object")
    overlay = payload.get("weights")
    if overlay is None:
        overlay = get_fate_weights(user["id"], preset)
    try:
        cards = [Card.from_dict(c) for c in deck["cards"]]
        report = rank_swaps(cards, add.strip(), overlay, rules)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if payload.get("save") and isinstance(payload.get("weights"), dict):
        save_fate_weights(user["id"], preset, payload["weights"])
    report["deck_id"] = deck["id"]
    report["deck_name"] = deck["name"]
    return report


@app.post("/api/decks/{deck_id}/fate/search")
def api_fate_search(deck_id: str, payload: dict, user: dict = Depends(require_user)) -> dict:
    deck = get_deck(deck_id)
    if not _can_use_deck(user, deck):
        raise HTTPException(404, "Deck not found")
    if payload.get("pool") is not None and not isinstance(payload.get("pool"), list):
        raise HTTPException(400, "pool must be card names")
    if payload.get("budget") is not None and not isinstance(payload.get("budget"), dict):
        raise HTTPException(400, "budget must be an object")
    try:
        rules = resolve_simulation_rules(
            rule_preset=payload.get("rule_preset"),
            decks=[deck],
            fallback=rules_for_user(user),
        )
        seed = [Card.from_dict(raw) for raw in deck["cards"]]
        pool = resolve_pool(payload.get("pool"), seed, _owned_cards(user["id"]))
        foe = None
        opponent_id = payload.get("opponent_id")
        if opponent_id:
            other = get_deck(str(opponent_id))
            if not _can_use_deck(user, other):
                raise ValueError("opponent deck not found")
            foe = [Card.from_dict(raw) for raw in other["cards"]]
        preset = infer_rule_preset_from_rules(rules)
        if preset not in {"s30", "s60"}:
            preset = "s60" if rules.deck_size >= 60 else "s30"
        overlay = payload.get("weights")
        if overlay is None:
            overlay = get_fate_weights(user["id"], preset)
        report = search_fate(
            seed,
            pool,
            rules,
            overlay,
            payload.get("budget"),
            payload.get("locks"),
            foe,
            payload.get("seed"),
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    for record in report.pop("runs"):
        save_simulation(record)
    report["deck_id"] = deck["id"]
    report["deck_name"] = deck["name"]
    return report


@app.post("/api/fate/compare")
def api_fate_compare(payload: dict, user: dict = Depends(require_user)) -> dict:
    deck_a = get_deck(payload.get("deck_a_id") or "")
    deck_b = get_deck(payload.get("deck_b_id") or "")
    if not _can_use_deck(user, deck_a) or not _can_use_deck(user, deck_b):
        raise HTTPException(400, "Need two decks")
    try:
        rules = resolve_simulation_rules(
            rule_preset=payload.get("rule_preset"),
            decks=[deck_a, deck_b],
            fallback=rules_for_user(user),
        )
        report = compare_lists(
            [Card.from_dict(c) for c in deck_a["cards"]],
            [Card.from_dict(c) for c in deck_b["cards"]],
            rules,
            int(payload.get("games") or 100),
            payload.get("seed"),
            str(payload.get("output") or "prizes_taken"),
            payload.get("tolerance") if isinstance(payload.get("tolerance"), dict) else None,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    runs = report.pop("runs")
    save_simulation(runs["a"])
    save_simulation(runs["b"])
    report["deck_a"] = {"id": deck_a["id"], "name": deck_a["name"]}
    report["deck_b"] = {"id": deck_b["id"], "name": deck_b["name"]}
    return report


@app.post("/api/simulate")
def api_simulate(payload: dict, user: dict = Depends(require_user)) -> dict:
    deck_a = get_deck(payload.get("deck_a_id") or "")
    deck_b = get_deck(payload.get("deck_b_id") or "")
    if not _can_use_deck(user, deck_a) or not _can_use_deck(user, deck_b):
        raise HTTPException(400, "Need two decks")
    try:
        if payload.get("rules"):
            rules = FamilyRules.from_dict(payload.get("rules"))
        else:
            rules = resolve_simulation_rules(
                rule_preset=payload.get("rule_preset"),
                decks=[deck_a, deck_b],
                fallback=rules_for_user(user),
            )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    sim_kw: dict = {
        "games": int(payload.get("games") or 2000),
        "seed": payload.get("seed"),
        "question": payload.get("question"),
        "deck_a_meta": {"id": deck_a["id"], "name": deck_a["name"]},
        "deck_b_meta": {"id": deck_b["id"], "name": deck_b["name"]},
    }
    if "queries" in payload:
        sim_kw["queries"] = payload.get("queries") or []
    overlay = payload.get("card_overlay")
    overlay_a = payload.get("card_overlay_a")
    overlay_b = payload.get("card_overlay_b")
    for field, blob in (("card_overlay", overlay), ("card_overlay_a", overlay_a), ("card_overlay_b", overlay_b)):
        if blob is not None and not isinstance(blob, dict):
            raise HTTPException(400, f"{field} must be an object keyed by catalog_id")
    try:
        record = run_simulation(
            [Card.from_dict(c) for c in deck_a["cards"]],
            [Card.from_dict(c) for c in deck_b["cards"]],
            rules,
            resolve_deck_strategy(payload.get("strategy_a"), deck_a, user),
            resolve_deck_strategy(payload.get("strategy_b"), deck_b, user),
            card_overlay=overlay,
            card_overlay_a=overlay_a,
            card_overlay_b=overlay_b,
            **sim_kw,
        )
    except (OverlayError, ValueError) as exc:
        raise HTTPException(400, str(exc)) from exc
    attached_a = attach_deck_play(deck_a, user) or {}
    attached_b = attach_deck_play(deck_b, user) or {}
    record["strategy_ids"] = {
        "a": recorded_deck_strategy_id(payload.get("strategy_a"), deck_a, user, attached_a.get("default_strategy_id")),
        "b": recorded_deck_strategy_id(payload.get("strategy_b"), deck_b, user, attached_b.get("default_strategy_id")),
    }
    record["strategy_labels"] = {
        "a": (
            str((record.get("strategies") or {}).get("a", {}).get("name") or "")
            if isinstance(payload.get("strategy_a"), dict) and not record["strategy_ids"]["a"]
            else strategy_label_for(deck_a, user, record["strategy_ids"]["a"], record.get("strategies", {}).get("a"))
        ),
        "b": (
            str((record.get("strategies") or {}).get("b", {}).get("name") or "")
            if isinstance(payload.get("strategy_b"), dict) and not record["strategy_ids"]["b"]
            else strategy_label_for(deck_b, user, record["strategy_ids"]["b"], record.get("strategies", {}).get("b"))
        ),
    }
    save_simulation(record)
    return record


@app.post("/api/trades")
def api_trades(payload: dict, user: dict = Depends(require_user)) -> dict:
    deck_a = get_deck(payload.get("deck_a_id") or "")
    deck_b = get_deck(payload.get("deck_b_id") or "")
    if not _can_use_deck(user, deck_a) or not _can_use_deck(user, deck_b):
        raise HTTPException(400, "Need two decks")
    try:
        rules = resolve_simulation_rules(
            rule_preset=payload.get("rule_preset"),
            decks=[deck_a, deck_b],
            fallback=rules_for_user(user),
        )
        return suggest_trades(
            [Card.from_dict(c) for c in deck_a["cards"]],
            [Card.from_dict(c) for c in deck_b["cards"]],
            rules,
            resolve_deck_strategy(payload.get("strategy_a"), deck_a, user),
            resolve_deck_strategy(payload.get("strategy_b"), deck_b, user),
            games=int(payload.get("games") or 240),
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/simulations")
def api_sims(_user: dict = Depends(require_user)) -> list:
    return list_simulations()


@app.get("/api/simulations/{sim_id}")
def api_sim(sim_id: str, _user: dict = Depends(require_user)) -> dict:
    record = get_simulation(sim_id)
    if not record:
        raise HTTPException(404, "Not found")
    return record


def _save_experiment_from_payload(payload: dict, user: dict, *, existing: dict | None = None) -> dict:
    try:
        return save_lab_experiment(
            owner_id=existing["owner_id"] if existing else user["id"],
            question=payload.get("question") if "question" in payload or not existing else existing.get("question"),
            cells=payload_cells(payload, existing),
            queries=payload["queries"] if "queries" in payload else (existing or {}).get("queries"),
            games=payload["games"] if "games" in payload else (existing or {}).get("games"),
            seed=payload["seed"] if "seed" in payload else (existing or {}).get("seed"),
            results=payload_results(payload, existing),
            locked_cell_id=payload["locked_cell_id"] if "locked_cell_id" in payload else (existing or {}).get("locked_cell_id"),
            lock_reason=payload["lock_reason"] if "lock_reason" in payload else (existing or {}).get("lock_reason"),
            script_text=payload["script_text"] if "script_text" in payload else (existing or {}).get("script_text"),
            conclusion=payload_conclusion(payload, existing),
            exp_id=existing["id"] if existing else None,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/lab/experiments")
def api_list_lab_experiments(user: dict = Depends(require_user)) -> list:
    if user.get("role") == "admin":
        return list_lab_experiments()
    return list_lab_experiments(owner_id=user["id"])


@app.post("/api/lab/experiments")
def api_create_lab_experiment(payload: dict, user: dict = Depends(require_user)) -> dict:
    return _save_experiment_from_payload(payload or {}, user)


@app.get("/api/lab/experiments/{exp_id}")
def api_get_lab_experiment(exp_id: str, user: dict = Depends(require_user)) -> dict:
    experiment = get_lab_experiment(exp_id)
    if not _can_use_experiment(user, experiment):
        raise HTTPException(404, "Not found")
    return experiment


@app.put("/api/lab/experiments/{exp_id}")
def api_put_lab_experiment(exp_id: str, payload: dict, user: dict = Depends(require_user)) -> dict:
    existing = get_lab_experiment(exp_id)
    if not _can_use_experiment(user, existing):
        raise HTTPException(404, "Not found")
    return _save_experiment_from_payload(payload or {}, user, existing=existing)


@app.post("/api/lab/experiments/{exp_id}/run")
def api_run_lab_experiment(exp_id: str, payload: dict = Body(default_factory=dict), user: dict = Depends(require_user)) -> dict:
    existing = get_lab_experiment(exp_id)
    if not _can_use_experiment(user, existing):
        raise HTTPException(404, "Not found")

    def deck_for(deck_id: str) -> dict | None:
        deck = get_deck(deck_id or "")
        if not _can_use_deck(user, deck):
            return None
        return deck

    try:
        cell_decks: list[dict | None] = []
        for cell in existing.get("cells") or []:
            if not isinstance(cell, dict):
                continue
            cell_decks.append(deck_for(str(cell.get("deck_a_id") or "")))
            cell_decks.append(deck_for(str(cell.get("deck_b_id") or "")))
        rules = resolve_simulation_rules(
            rule_preset=payload.get("rule_preset"),
            decks=cell_decks,
            fallback=rules_for_user(user),
        )
        return run_lab_experiment(
            existing,
            deck_for=deck_for,
            rules=rules,
            games=payload.get("games"),
            seed=payload.get("seed"),
            viewer=user,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/lab/experiments/{exp_id}/run-script")
def api_run_lab_script(exp_id: str, payload: dict = Body(default_factory=dict), user: dict = Depends(require_user)) -> dict:
    existing = get_lab_experiment(exp_id)
    if not _can_use_experiment(user, existing):
        raise HTTPException(404, "Not found")

    def deck_for(deck_id: str) -> dict | None:
        deck = get_deck(deck_id or "")
        if not _can_use_deck(user, deck):
            return None
        return deck

    try:
        cell_decks: list[dict | None] = []
        for cell in existing.get("cells") or []:
            if not isinstance(cell, dict):
                continue
            cell_decks.append(deck_for(str(cell.get("deck_a_id") or "")))
            cell_decks.append(deck_for(str(cell.get("deck_b_id") or "")))
        usable_cell_decks = [deck for deck in cell_decks if deck]
        visible = _visible_decks(user)
        return run_lab_script(
            existing,
            decks=visible,
            rules=resolve_simulation_rules(
                rule_preset=payload.get("rule_preset"),
                decks=usable_cell_decks or visible,
                fallback=rules_for_user(user),
            ),
            games=payload.get("games"),
            seed=payload.get("seed"),
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/strategies")
def api_save_strategy(payload: dict, user: dict = Depends(require_user)) -> dict:
    spec = payload.get("spec")
    if not isinstance(spec, dict):
        raise HTTPException(400, "spec must be an object")
    deck_id = str(payload["deck_id"]) if payload.get("deck_id") else None
    owner_id = user["id"]
    raw_id = payload.get("id")
    existing = None
    if raw_id not in (None, ""):
        if not isinstance(raw_id, str):
            raise HTTPException(400, "id must be a string")
        existing = get_user_strategy(raw_id)
        if not existing:
            raise HTTPException(404, "Saved plan not found")
    if existing:
        if user.get("role") != "admin" and existing.get("owner_id") != user["id"]:
            raise HTTPException(404, "Saved plan not found")
        owner_id = existing.get("owner_id") or owner_id
        if not deck_id:
            deck_id = existing.get("deck_id")
    if deck_id:
        deck = get_deck(deck_id)
        if not _can_use_deck(user, deck):
            raise HTTPException(404, "Deck not found")
        deck_owner = deck.get("owner_id") or user["id"]
        if existing and existing.get("owner_id") and deck_owner != existing.get("owner_id"):
            raise HTTPException(400, "That plan belongs to another set owner")
        owner_id = deck_owner
    try:
        saved = save_user_strategy(
            owner_id=owner_id,
            name=str(payload.get("name") or ""),
            spec=spec,
            strategy_id=payload.get("id"),
            deck_id=deck_id,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {
        "id": user_strategy_option_id(saved["id"]),
        "name": saved["name"],
        "spec": saved["spec"],
        "source": "user",
        "deck_id": saved.get("deck_id"),
    }


@app.delete("/api/strategies/{strategy_id:path}")
def api_delete_strategy(strategy_id: str, user: dict = Depends(require_user)) -> dict:
    if not str(strategy_id).startswith("user:"):
        raise HTTPException(400, "Only a saved plan can be deleted")
    saved = get_user_strategy(strategy_id)
    if not saved:
        raise HTTPException(404, "Saved plan not found")
    if user.get("role") != "admin" and saved.get("owner_id") != user["id"]:
        raise HTTPException(404, "Saved plan not found")
    if not delete_user_strategy(saved["owner_id"], strategy_id):
        raise HTTPException(404, "Saved plan not found")
    return {"ok": True}


@app.post("/api/lab/experiments/{exp_id}/lock")
def api_lock_lab_experiment(exp_id: str, payload: dict = Body(default_factory=dict), user: dict = Depends(require_user)) -> dict:
    existing = get_lab_experiment(exp_id)
    if not _can_use_experiment(user, existing):
        raise HTTPException(404, "Not found")
    try:
        return lock_lab_cell(
            existing,
            viewer=user,
            cell_id=str(payload.get("cell_id") or payload.get("locked_cell_id") or ""),
            reason=payload.get("reason") or payload.get("lock_reason"),
            side=str(payload.get("side") or "b"),
            apply_deck_id=payload.get("apply_deck_id") or payload.get("deck_id"),
        )
    except ValueError as exc:
        msg = str(exc)
        if msg.casefold() in {"experiment not found", "strategy not found", "deck not found"}:
            raise HTTPException(404, msg) from exc
        raise HTTPException(400, msg) from exc


@app.post("/api/chat")
async def api_chat(payload: dict, user: dict = Depends(require_user)) -> dict:
    message = (payload.get("message") or "").strip()
    if not message:
        raise HTTPException(400, "message required")
    token = use_viewer(user)
    try:
        return await ask_coach(
            message,
            chat_id=payload.get("chat_id"),
            history=payload.get("history"),
            language=payload.get("language"),
        )
    finally:
        reset_viewer(token)


@app.post("/api/chat/stream")
async def api_chat_stream(payload: dict, user: dict = Depends(require_user)) -> StreamingResponse:
    message = (payload.get("message") or "").strip()
    if not message:
        raise HTTPException(400, "message required")

    async def events():
        token = use_viewer(user)
        try:
            async for event in ask_coach_events(
                message,
                chat_id=payload.get("chat_id"),
                history=payload.get("history"),
                language=payload.get("language"),
            ):
                yield f"data: {json.dumps(event, default=str)}\n\n"
        finally:
            reset_viewer(token)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@app.get("/api/chats")
def api_chats(q: str = "", user: dict = Depends(require_user)) -> list:
    if user.get("role") == "admin":
        return list_chats(query=q)
    return list_chats(query=q, owner_id=user["id"])


@app.get("/api/chats/{chat_id}")
def api_get_chat(chat_id: str, user: dict = Depends(require_user)) -> dict:
    chat = get_chat(chat_id)
    if not _can_use_chat(user, chat):
        raise HTTPException(404, "Chat not found")
    return chat


@app.delete("/api/chats/{chat_id}")
def api_delete_chat(chat_id: str, user: dict = Depends(require_user)) -> dict:
    chat = get_chat(chat_id)
    if not _can_use_chat(user, chat):
        raise HTTPException(404, "Chat not found")
    delete_chat(chat_id)
    return {"ok": True}
