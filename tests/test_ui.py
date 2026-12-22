import re
import unicodedata

from app.config import STATIC_DIR


REQUIRED_IDS = [
    "accountEmail",
    "settingsMenu",
    "gameSoundsLabel",
    "view-decks",
    "findPanel",
    "addToSet",
    "newSetName",
    "addName",
    "addHits",
    "addCard",
    "findScan",
    "cancelReplace",
    "findHint",
    "viewSet",
    "openAddCard",
    "view-cards",
    "cardsHost",
    "ownedGrid",
    "cardSheet",
    "cardSheetTitle",
    "closeCardSheet",
    "cardSheetHost",
    "cardDetailHost",
    "addToSetBar",
    "deckList",
    "userRule",
    "archiveList",
    "view-fight",
    "arenaStage",
    "deckA",
    "deckB",
    "stratA",
    "stratB",
    "planA",
    "planB",
    "games",
    "simQuestion",
    "runSim",
    "watchOne",
    "runTrades",
    "swapFight",
    "simOut",
    "view-chat",
    "agentPanel",
    "agentFull",
    "agentShrink",
    "cubLauncher",
    "chatSearch",
    "newChat",
    "chatThreads",
    "chatThread",
    "backToThreads",
    "chatTitle",
    "chips",
    "chatLog",
    "chatInput",
    "chatVoiceHint",
    "chatMic",
    "sendChat",
    "view-lab",
    "labList",
    "labSearch",
    "labThisRule",
    "labDetail",
    "labSims",
    "sfxToggle",
    "busyMask",
    "authGate",
    "authEmail",
    "authPassword",
    "authLogin",
    "authRegister",
    "logoutBtn",
    "userList",
]


def _read(name: str) -> str:
    return (STATIC_DIR / name).read_text(encoding="utf-8")


def classify_log(line: str) -> str:
    """Keep in lockstep with classifyLog() in app/static/app.js."""
    text = line or ""
    if re.search(r"used .+ for \d+", text, re.I):
        return "attack"
    if re.search(r"Knocked Out", text, re.I):
        return "ko"
    if re.search(r"attaches|as .+ energy", text, re.I):
        return "energy"
    if re.search(r"paralyz|asleep|burn|poison|confus", text, re.I):
        return "status"
    if re.search(r"evolves", text, re.I):
        return "evolve"
    if re.search(r"benches|plays |promotes|Switch|retreats", text, re.I):
        return "play"
    if re.search(r"First player", text, re.I):
        return "setup"
    return "note"


def category_sort_rank(card: dict) -> int:
    """Keep in lockstep with categorySortRank() in app/static/app.js."""
    cat = str(card.get("category") or "").lower()
    if cat == "pokemon":
        return 0
    if cat == "trainer":
        return 1
    if cat == "energy":
        return 2
    return 3


def stage_sort_rank(card: dict) -> int:
    """Keep in lockstep with stageSortRank() in app/static/app.js."""
    cat = str(card.get("category") or "").lower()
    stage = re.sub(r"[\s_-]+", "", str(card.get("stage") or "").lower())
    if cat == "energy":
        if not stage or stage == "basic":
            return 0
        if stage == "special":
            return 1
        return 2
    if cat != "pokemon":
        return 0
    if not stage or stage in {"basic", "baby"}:
        return 0
    if stage == "stage1":
        return 1
    if stage == "stage2":
        return 2
    return 3


def fold_sort_name(name: str) -> str:
    """Approximate Intl.Collator('en', { sensitivity: 'base' }) for tests."""
    stripped = "".join(
        ch for ch in unicodedata.normalize("NFKD", str(name or "")) if not unicodedata.combining(ch)
    )
    return stripped.casefold()


def sorted_set_cards(cards: list[dict]) -> list[tuple[int, dict]]:
    """Keep in lockstep with sortedSetCards() in app/static/app.js."""
    indexed = list(enumerate(cards or []))

    def key(item: tuple[int, dict]) -> tuple:
        index, card = item
        return (
            category_sort_rank(card),
            stage_sort_rank(card),
            fold_sort_name(card.get("name") or ""),
            index,
        )

    return sorted(indexed, key=key)


def test_cub_logo_corners_are_transparent():
    from PIL import Image

    im = Image.open(STATIC_DIR / "cub.png").convert("RGBA")
    w, h = im.size
    for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        assert im.getpixel((x, y))[3] == 0, (x, y)


def test_index_keeps_combo_cub_controls():
    html = _read("index.html")
    for ident in REQUIRED_IDS:
        assert f'id="{ident}"' in html, ident
    for view in ("decks", "cards", "fight", "lab"):
        assert f'data-view="{view}"' in html
    assert 'data-view="chat"' not in html
    assert 'data-view="scan"' not in html
    nav = html[html.index("<nav") : html.index("</nav>")]
    assert nav.index('data-view="cards"') < nav.index('data-view="decks"')
    assert "Talk 语音" not in html
    assert 'id="cubLauncher"' in html
    assert 'src="/static/cub.png"' in html
    assert 'href="/static/styles.css?v=pad-98"' in html
    assert 'src="/static/app.js?v=pad-98"' in html
    assert 'id="padLang"' in html
    assert "<strong>Combo Cub</strong>" in html
    assert 'title="Combo Cub"' in html
    assert ">Scan · fight · chat<" in html
    assert "<strong>Family Cup</strong>" not in html
    assert "Chat language and spoken replies" not in html
    assert 'id="chatLangZh"' not in html
    assert 'id="chatLangEn"' not in html
    assert 'id="chatSpeak"' not in html
    assert "Speak replies" not in html
    assert ">🎤 Talk<" in html
    assert "Sets for your rule" in html
    assert "strategies, combos, and preferences" in html
    assert 'id="rulePreset"' not in html
    assert 'id="userRule"' in html
    assert "keep at least one" in html
    assert "Local coach" not in html
    assert "SFX off" not in html
    assert "Game sounds" in html
    assert 'id="aiPill"' not in html
    assert 'aria-labelledby="gameSoundsLabel"' in html
    assert 'class="rule-banner"' in html
    assert 'aria-label="Active format rule"' in html
    assert 'class="grow search-wrap"' in html
    assert 'id="addHits"' in html
    assert 'id="deckRuleFilter"' not in html
    assert ">Pad<" in html
    assert "Every card you own" not in html
    lab = html[html.index('id="view-lab"') : html.index("<nav")]
    assert lab.index('id="labSearch"') < lab.index('id="labDetail"') < lab.index('id="labList"') < lab.index('id="labSims"')
    assert "current conclusion" in lab
    assert "This rule" in lab
    assert 'id="labThisRule"' in lab
    assert 'aria-pressed="true"' in lab[lab.index('id="labThisRule"') - 80 : lab.index('id="labThisRule"') + 80]
    assert "Experiments compare several cells" not in lab
    decks = html[html.index('id="view-decks"') : html.index('id="view-cards"')]
    assert 'id="findPanel"' not in decks
    assert "Add a card" in decks
    assert 'id="setRoster"' in decks
    assert 'id="setRosterSearch"' in decks
    assert decks.index('id="deckList"') < decks.index('id="userPanel"')
    assert "<details id=\"userPanel\"" in decks
    cards = html[html.index('id="view-cards"') : html.index('id="view-fight"')]
    assert 'id="addToSet"' not in cards
    assert 'id="ownedGrid"' in cards
    assert 'id="ownedSearch"' in cards
    assert "Find a card you own" in cards
    assert "Add to set" in html[html.index('id="addToSetBar"') : html.index("id=\"lightbox\"")]
    fight = html[html.index('id="view-fight"') : html.index('id="view-lab"')]
    assert fight.index('class="row fight-actions"') < fight.index('id="planA"')
    assert fight.index('id="runSim"') < fight.index('id="planA"')
    assert 'id="swapFight"' in fight
    assert 'id="stratChipsA"' in fight
    assert 'id="stratChipsB"' in fight
    assert 'id="planNameA"' in fight
    assert 'id="planNameB"' in fight
    assert 'id="fightSetSearch"' in fight
    assert 'id="fightReadyHint"' in fight
    assert 'id="fightReadyActions"' in fight
    assert "Win-win trades looks for card swaps that help both lists." in fight


def test_styles_keep_stadium_tokens_and_reduced_motion():
    css = _read("styles.css")
    assert "prefers-reduced-motion" in css
    assert "--type-lightning" in css
    assert "--type-psychic" in css
    assert ".arena" in css
    assert ".pokeball-spin" in css
    assert ".busy-mask" in css
    assert ".scan-btn input { display: none; }" not in css
    assert ".scan-btn input" in css
    assert "opacity: 0" in css
    assert ".card-sheet" in css
    assert "#main .panel h3" in css
    assert "#main .data-table td" in css
    assert ".hit-add" in css
    assert ".hit-code" in css
    assert "body.card-sheet-open" in css
    assert "#cubLauncher:focus-visible" in css
    assert "flex-direction: row" in css
    assert "flex-wrap: nowrap" in css
    assert "body.agent-full" in css
    assert "body.agent-open .nav" in css
    assert ".settings-menu" in css
    assert "button.account-email" in css
    assert css.count("button.account-email") >= 2
    nav_open = css[css.index("body.agent-open .nav") : css.index("body.agent-open .nav") + 220]
    assert "position: fixed" in nav_open
    assert ".chat-voice { display: none !important; }" not in css
    assert "grid-template-columns: minmax(0, 1fr) min(440px, 42vw)" in css
    phone = css[css.index("@media (max-width: 1100px)") : css.index("@media (max-width: 640px)")]
    assert "minmax(220px, 46vh)" not in css
    assert "(hover: none) and (pointer: coarse)" in phone
    assert "position: fixed" in phone
    assert "inset: 0" in phone
    assert "display: none !important" in phone
    assert "#agentFull { display: none !important; }" in phone
    assert "#view-chat.thread-open .agent-toolbar" in phone
    assert ".lang-toggle" not in css


def test_app_js_keeps_simulator_contracts():
    js = _read("app.js")
    assert "async function boot" in js
    assert "function loadApp" in js
    assert "function toggleSettings" in js
    assert "function closeSettings" in js
    assert "box.contains(e.target)" in js
    assert "Could not load the stadium." in js
    assert "menu && !menu.classList.contains" in js
    assert "menu.contains(document.activeElement)" in js
    assert '$("#sfxToggle")?.focus()' in js
    assert 'return "Agent"' in js
    assert "Local coach" not in js
    assert '$("#aiPill")' not in js
    assert "SFX on" not in js
    assert "SFX off" not in js
    gate = js[js.index("function showAuthGate") : js.index("function hideAuthGate")]
    assert "shrinkAgent" in gate
    assert "function clearClientSession" in js
    assert "/api/chat/stream" in js
    assert "Sign in required" in js
    assert "rememberChat(null)" in js
    assert "/api/auth/login" in js
    assert "/api/auth/register" in js
    assert "/api/auth/me" in js
    assert "/api/auth/logout" in js
    assert "/api/users" in js
    assert "/api/simulate" in js
    assert "/api/trades" in js
    assert "function classifyLog" in js
    assert "function paintArena" in js
    assert "function resultPanel" in js
    assert "function resetArenaResult" in js
    assert "function bindReplay" in js
    assert "p_at_least_one" in js
    assert "function fillFight" in js
    assert "lastFightDeck" in js
    assert "deck.strategies" in js or "deckStrategies" in js
    assert "default_strategy_id" in js
    assert "Preferences" in js
    assert "Combos" in js
    assert "planA" in js
    assert "planB" in js
    assert "deck default" in js
    assert "function setPlanHtml" in js
    assert "Fight this set" in js
    assert "How this plan plays" in js
    assert "data-combo-card" in js
    assert "Save as my plan" in js
    assert "function saveSetPlan" in js
    assert "current.id && !current.deck_id" in js
    assert "rec.strategy_labels?.[side]" in js
    assert "startsWith(\"user:\")" in js
    assert "function attemptPlanName" in js
    assert "if (!da || !db) return true;" in js
    assert "function swapFightSides" in js
    swap = js[js.index("function swapFightSides") : js.index("function recalledFight")]
    assert "rememberFight()" in swap
    assert "In these combos" in js
    open_plan = js[js.index("function openSetPlan") : js.index("function isLocalDetailCard")]
    assert "ruleSets()" in open_plan
    assert "Archived sets stay out of fights." in open_plan
    assert "That set is not in the current rule." in open_plan
    assert "fillViewSet(deckId)" in open_plan
    assert "function setHoldLabel" in js
    assert "list ${index}" in js
    assert "function deckOptionLabel" in js
    assert "list ${index}" in js
    assert "function liveNameTwins" in js
    assert "starter" in js
    assert "Use as Fight default" in js
    assert "Delete this plan" in js
    assert "Fight again" in js
    assert "function rematchFight" in js
    rematch = js[js.index("async function rematchFight") : js.index("async function openLabFight")]
    assert "That recorded plan is no longer on this set." in rematch
    assert "That custom plan is not on this set." in rematch
    assert "specsClose" in rematch
    assert "state.strategies" in rematch
    assert "resolveStrat(\"a\")" in rematch
    assert "resolveStrat(\"b\")" in rematch
    assert rematch.index("resolveStrat(\"a\")") < rematch.index("applyStrat(\"a\"")
    saved_view = js[js.index("function savedStrategyView") : js.index("function libraryStrategyView")]
    assert "preferences" in saved_view
    assert "cmb_saved_keep" in saved_view
    library_view = js[js.index("function libraryStrategyView") : js.index("function guestPlanView")]
    assert "spec.protect" in library_view
    assert "spec.search_aces" in library_view
    selected = js[js.index("function selectedDeckStrategy") : js.index("function deckCardByName")]
    assert "guestPlanView" in selected
    assert "isLibraryPlanId" in selected
    guest = js[js.index("function guestPlanView") : js.index("function ensureFightStratOption")]
    assert 'startsWith("user:")' in guest
    assert "savedStrategyView" in guest
    assert "libraryStrategyView" in guest
    set_plan = js[js.index("function selectedSetStrategy") : js.index("function planSaveHtml")]
    assert "guestPlanView" in set_plan
    swap = js[js.index("function swapFightSides") : js.index("function recalledFight")]
    assert "ensureFightStratOption" in swap
    match = js[js.index("function matchDeckPlan") : js.index("function recordPlan")]
    assert "isLibraryPlanId" in match
    fill = js[js.index("function fillFight") : js.index("function renderEditor")]
    assert "ensureFightStratOption" in fill
    helper = js[js.index("function ensureFightStratOption") : js.index("function isLibraryPlanId")]
    assert 'startsWith("user:")' in helper
    assert 'row.source === "user"' in helper
    assert 'row.source === "library"' in helper
    rematch_lib = js[js.index("async function rematchFight") : js.index("async function openLabFight")]
    assert "libraryStrategyView" in rematch_lib
    assert "isLibraryPlanId" in rematch_lib
    assert 'strategy.deck_id || deck.id' in js
    assert "This saved overlay is shared across your sets." in js
    assert "This overlay is shared across your sets." in js
    assert "function matchDeckPlan" in js
    assert "rec.strategy_labels?.[side] || plan?.name || spec.name" in js
    assert "item.deck_a_id && item.deck_b_id" in js
    assert "item.kind === \"fight\" && item.deck_a_id && item.deck_b_id" in js
    assert "fightDecksPlayable(rec.decks?.a?.id, rec.decks?.b?.id)" in js
    assert "fightDecksPlayable(item.deck_a_id, item.deck_b_id)" in js
    playable = js[js.index("function fightDecksPlayable") : js.index("function fightInCurrentRule")]
    assert "cardCount(da) === wantSize" in playable
    assert "cardCount(db) === wantSize" in playable
    lab_list = js[js.index("function paintLabList") : js.index("function bindLabFilters")]
    assert "Boolean(da?.archived || db?.archived)" in lab_list
    assert "archived matchup" in lab_list
    assert "plan.deck_id !== source.id" in js
    assert "strategy_ids" in js
    assert "function applyFightPlan" in js
    assert "shared.includes(currentRule())" in js
    assert "Those sets are archived and stay out of fights." in js
    assert "Could not load that matchup into Fight." in js
    assert "function paintLabList" in js
    assert "Find a card in this set" in js
    assert "Edit this plan" in js
    assert "Open in Lab" in js
    assert "function bindResultActions" in js
    assert "function theaterBeats" in js
    assert "function renameSelectedSet" in js
    assert "function copySelectedSet" in js
    assert "Copy this set" in js
    assert "family-cup-fight" in js
    assert "<details class=\"panel\" id=\"fatePanel\"" in js
    assert "function paintSetRoster" in js
    assert "family-cup-set" in js
    assert "combo-chip missing" in js
    assert "Same set" in js
    assert "panel.dataset.loaded" in js
    assert "<details class=\"panel\" id=\"archivePanel\"" in js
    assert "family-cup-view" in js
    assert "function ruleDeckSize" in js
    assert " · incomplete" in js
    assert "plan-missing" in js
    assert "thisRule: true" in js
    assert "Starter" in js
    assert "Household" in js
    assert "function fightListsReady" in js
    assert "Each list needs" in js
    assert "function fightVisibleDecks" in js
    assert "function fightDeckHaystack" in js
    assert "function clearFightSearch" in js
    assert "fightReadyHint" in js
    assert "function openFightSet" in js
    assert "Open A in Sets" in js
    assert "Archived sets stay out of fights." in js
    assert "Add cards before Fight." in js
    assert "function fightLabTitle" in js
    assert "function rememberLab" in js
    assert "Close report" in js
    assert "family-cup-lab" in js
    assert "No fights for this rule in the loaded reports." in js
    assert "Pick two different sets." in js
    assert "function jumpToSetCard" in js
    assert "family-cup-lab-filter" in js
    assert "family-cup-games" in js
    assert "function recalledLabFilter" in js
    assert "fightThisSet" in js
    assert 'id="fightThisSet"${cardCount(deck) === ruleDeckSize() ? "" : " disabled"}' in js
    assert "family-cup-question" in js
    assert "function recalledQuestion" in js
    assert "function addMissingComboCard" in js
    assert "fightDeckHaystack(deck).includes(q)" in js
    assert "30-card Family Cup decks" not in js
    assert "function makeSetPlanDefault" in js
    assert "function deleteSetPlan" in js
    assert "/api/strategies" in js
    assert "/default-strategy" in js
    trades = js[js.index('$("#runTrades")') : js.index('$("#runTrades")') + 700]
    assert "strategy_a" in trades
    assert "strategy_b" in trades
    assert "Standard 30 cards, 2 of a name" in js
    assert "Standard 60 cards, 4 of a name" in js
    assert "30 Cards 4 of a name" in js
    assert "Pokémon = Energy" in js
    assert "No Pokémon energy" not in js
    labels = js[js.index("function rulePresetLabel") : js.index("function knownRuleKeys")]
    assert "fromApi" in labels
    assert 'if (preset === "c") return "Standard 30 cards"' not in js
    css = _read("styles.css")
    assert "width: 148px" not in css
    paint = js[js.index("function paintRules") : js.index("function syncRulePreset")]
    assert "brandTag" not in paint
    assert "inferRulePreset(rules)" in paint
    assert "currentRule()" not in paint
    assert "Rule B (Pokémon = energy)" not in js
    assert "function decksMatchingRule" in js
    assert "function currentRule" in js
    assert "function toggleDeckRule" in js
    assert "function deckRulePresets" in js
    assert "Keep at least one rule." in js
    assert "rule_presets" in js
    assert "deckRuleFilter" not in js
    assert "rule_preset" in js
    assert "ex = 2 prizes · Mega ex = 3" in js
    assert "max ${rules.max_copies_except_basic_energy} of a name" in js
    assert 'bindReplay($("#simOut"), "watchReplay", rec)' in js
    assert "function watchBoardHtml" in js
    assert "function playWatch" in js
    assert "data-watch-pause" in js
    assert "data-watch-step" in js
    assert "watch-board" in js
    assert "data-watch-board" in js
    assert "replay-stage" in js
    assert "data-watch-pile" in js
    assert "Lost Zone" in js
    assert "function paintWatchSlot" in js
    assert "function syncWatchSlots" in js
    assert "watchBenchCards" in js
    assert "watch-art" in js
    assert "playmat" in js
    assert "play-half" in js
    assert "play-bench" in js
    assert "card.tool" in js
    assert "function watchEnergyMark" in js
    assert '"Double Colorless": ["DC", "colorless"]' in js
    assert '"Double Dragon": ["DN", "dragon"]' in js
    assert "raw.includes(word)" in js
    assert "--bench-slots" in js
    assert "function watchPileCaption" in js
    title = js[js.index("function watchCardTitle") : js.index("function watchCardHtml")]
    assert "card.energy" in title
    css = _read("styles.css")
    assert ".watch-board.playmat" in css
    assert "grid-template-rows: auto minmax(0, 1fr) auto minmax(0, 1fr)" in css
    assert "aspect-ratio: 63 / 88" in css
    assert ".play-prizes" in css
    assert ".play-piles" in css
    assert "@media (max-width: 1100px)" in css
    assert "@container (max-width: 860px)" in css
    assert "@container board (max-width: 520px)" in css
    assert "container-name: card" in css
    assert "--bench-gap" in css
    bench = css[css.index(".play-bench {") : css.index(".play-active {")]
    assert "justify-content: center" in bench
    assert "space-evenly" not in bench
    assert "body:has(#view-fight.watching) #cubLauncher" in css
    assert ".watch-pile .pile-label" in css
    prize = css[css.index(".play-prizes {") : css.index(".prize-stack {")]
    assert "position: absolute" not in prize
    assert "(var(--bench-slots, 5) - 1) * var(--bench-gap, 6px)" in css
    assert css.index("@container card (max-width: 36px)") > css.index("@container board (max-width: 520px)")
    assert css.index("@container card (max-width: 20px)") > css.index("@container card (max-height: 72px)")
    assert "--watch-card-h" in css
    assert "#view-fight.watching" in css
    assert "function setFightWatching" in js
    assert "let fightWatchOpen" in js
    assert "fightWatchOpen && board" in js
    rematch = js[js.index("async function rematchFight") : js.index("async function rematchFight") + 80]
    assert "setFightWatching(false)" in rematch
    assert "watch-energy-count" in js
    assert "data-change-decks" in js
    assert "grid-template-rows: repeat(3, minmax(0, 1fr))" in css
    assert "padding: 0 8px" in css
    assert "watchSessions" in js
    paint = js[js.index("function paintWatchFrame") : js.index("function playLog")]
    assert "outerHTML" not in paint
    assert "scrollIntoView" not in paint
    assert "paintWatchBoard" in paint
    assert "scrollWatchLog" in paint
    side = js[js.index("function paintWatchSide") : js.index("function paintWatchBoard")]
    assert "innerHTML" not in side
    assert "paintWatchPiles" in side
    assert "syncWatchSlots" in side
    assert "log_index" in js
    assert 'id="watchBoard"' not in js
    assert 'String(text ?? "")' in js
    assert "i === startLog" in js
    close_lab = js[js.index("function closeLabReport") : js.index("function fightLabTitle")]
    assert "stopReplay()" in close_lab
    open_lab = js[js.index("async function openLabFight") : js.index("function showLabDetail")]
    assert "stopReplay()" in open_lab
    open_exp = js[js.index("async function openLabExperiment") : js.index("let lightboxOpener")]
    assert "stopReplay()" in open_exp
    bind = js[js.index("function bindReplay") : js.index("function burstConfetti")]
    assert "stopReplay()" in bind
    assert "in opening ${hand}" in js
    assert "Looking for win-win trades" in js
    assert "function beginStadiumRun" in js
    assert "Simulation failed" in js
    assert "${aName} takes it" in js
    assert "function prizeCount" in js
    assert "function closeLightbox" in js
    assert 'classList.toggle("busy", !!(on && withMask))' in js
    assert "function stopReplay" in js
    assert "sendChat.busy" in js
    send_fn = js[js.index("async function sendChat()") : js.index("function rememberChat")]
    unlock = send_fn.find('$("#sendChat").disabled = false')
    speak = send_fn.find("await speakReply")
    assert unlock != -1 and speak != -1 and unlock < speak
    speak_fn = js[js.index("function speakReply") : js.index("function startVoiceListen")]
    assert "function speakReply(text, fromVoice)" in js
    assert "!fromVoice" in speak_fn
    assert "speakReplies" not in js
    assert "toggleSpeakReplies" not in js
    assert "await speakReply(spoken, fromVoice)" in send_fn
    assert "settled" in speak_fn
    assert "speechSynthesis.speaking" in speak_fn
    assert "overdue" in speak_fn
    assert "fromSafety" in speak_fn
    assert "language: state.chatLang" not in js
    assert "CHAT_LANG_STORE" not in js
    assert "webkitSpeechRecognition" in js
    assert "speechSynthesis" in js
    assert "function speakReply" in js
    assert "function startVoiceListen" in js
    assert "function speakableText" in js
    assert "function speechLang" in js
    assert "function speechLangFor" in js
    speech_lang = js[js.index("function speechLang()") : js.index("function speechLangFor")]
    assert 'return "zh-CN"' in speech_lang
    assert "en-US" not in speech_lang
    assert "loadChatLang" not in js
    assert 'nav.startsWith("zh")' not in js
    listen_fn = js[js.index("function startVoiceListen") : js.index("function toggleChatMic")]
    busy = listen_fn[listen_fn.index("if (sendChat.busy") : listen_fn.index("} else {")]
    assert "fromVoice: true" in busy
    assert "sendChat.fromVoice = true" not in busy
    assert "sendChat.fromVoice = true" in listen_fn[listen_fn.index("} else {") :]
    boot_fn = js[js.index("async function boot") : js.index("function currentRule")]
    assert "paintTalkButton();" in boot_fn
    paint_talk = js[js.index("function paintTalkButton") : js.index("function speakableText")]
    assert 'hint.classList.toggle("hidden", !speechSupported())' in paint_talk
    assert "sendChat.pending" in js
    assert "function chatViewOpen" in js
    assert "CHAT_WELCOME" in js
    assert "function setChatLang" in js
    assert "function startNewChat" in js
    assert "function showThread" in js
    assert 'classList.add("thread-open")' in js
    show_fn = js[js.index("function show(view)") : js.index("function md")]
    assert "agent-open" in show_fn
    assert "stopVoiceSession" in show_fn
    assert "closeSettings" in show_fn
    assert "stopReplay()" in show_fn
    play_fn = js[js.index("function playWatch") : js.index("function bindReplay")]
    assert "session.frames.length - 1) session.index = 0" in play_fn
    assert "function openAgent" in js
    assert 'agentShrink")?.focus()' in js
    assert "function shrinkAgent" in js
    assert "function toggleAgentFull" in js
    assert "function agentSplitAllowed" in js
    assert "function syncAgentLayout" in js
    assert "function isBrowserDesktop" not in js
    assert "function voiceUiEnabled" not in js
    start_401 = js.index("if (res.status === 401)")
    chunk_401 = js[start_401 : start_401 + 220]
    assert "shrinkAgent" in chunk_401
    assert "state.chatOpened" in js
    assert "function searchHitHtml" in js
    assert 'alt="${esc(h.name || "")}"' in js
    assert "hit-code" in js
    assert "h.code || h.local_id" in js
    assert "function replaceDeckCard" in js
    assert "function fillAddToSet" in js
    assert "function fillViewSet" in js
    assert "function playableSets" in js
    assert "function renderCollection" in js
    assert "function catalogId" in js
    assert "card?.id || card?.catalog_id" in js
    assert "function isLocalDetailCard" in js
    assert "function findOwnedCard" in js
    assert "function openCardDetail" in js
    detail_fn = js[js.index("async function openCardDetail") : js.index("function closeCardSheet")]
    assert "isLocalDetailCard" in detail_fn
    assert "findOwnedCard" in detail_fn
    assert "resolvePick" in detail_fn
    assert "pickerTarget.pickingSet" in js
    assert "pickerTarget?.seq !== seq" in js
    assert "role=\"button\" tabindex=\"0\"" in js
    assert "$(\"#closeCardSheet\")?.focus()" in js
    assert "CSS.escape(openerKey)" in js
    assert 'setAttribute("inert", "")' in js
    assert "pickerTarget?.deckId" in js
    assert "function selectedSearchHit" in js
    assert "dataset.query" in js
    assert "function cardCount" in js
    assert "function categorySortRank" in js
    assert "function stageSortRank" in js
    assert "function sortedSetCards" in js
    assert 'new Intl.Collator("en", { sensitivity: "base" })' in js
    assert "SET_CARD_COLLATOR.compare" in js
    assert "function runCardSearch" in js
    assert 'lookupCards(query, "local")' in js
    assert "data-replace-deck" in js
    assert "/api/cards/search" in js
    assert "findScan" in js
    assert "async function photoForScan" in js
    assert "async function recognizePhoto" in js
    assert "/api/recognize/jobs/" in js
    assert "forceNew: true" in js
    assert 'show("decks")' in js[js.index('$("#findScan")') : js.index("async function photoForScan")]
    assert "function deleteSelectedSet" in js
    assert "startsWith(\"seed-\")" in js
    assert "data-delete-set" in js
    assert "function selectedSet" in js
    start = js.index("function setCardsHtml")
    chunk = js[start : js.index("async function deleteSelectedSet")]
    assert "selectedSet()" in chunk
    assert "sortedSetCards(deck.cards)" in chunk
    assert "cardTile(card, { deckId: deck.id, index })" in chunk
    assert "setPlanHtml(d)" in chunk
    assert "state.decks.map" not in chunk
    lab_js = js[js.index("function paintLabList") : js.index("function queryRateLine")]
    assert '$("#labSims").innerHTML' in lab_js
    assert "Open report" in lab_js
    assert "r.deck_a" in lab_js
    assert "r.strategy_a" in lab_js
    assert "Open matrix" not in js
    assert "function showLabDetail" in js
    assert "function openCardPicker" in js
    assert "function closeCardSheet" in js
    assert "cardSheetOpener" in js
    assert "function startAddCard" in js
    replace_fn = js[js.index("function startReplace") : js.index("function startAddCard")]
    assert 'show("decks")' not in replace_fn
    assert "openCardPicker" in replace_fn


def test_classify_log_labels_printed_engine_lines():
    js = _read("app.js")
    start = js.index("function classifyLog")
    chunk = js[start : start + 700]
    assert "Knocked Out" in chunk
    assert "attack" in chunk
    assert "energy" in chunk
    assert classify_log("Pikachu used Volt Tackle for 120 on Dondozo") == "attack"
    assert classify_log("Dondozo was Knocked Out") == "ko"
    assert classify_log("A attaches Sobble as Water energy to Dondozo") == "energy"
    assert classify_log("A evolves into Clefable") == "evolve"
    assert classify_log("First player: A") == "setup"
    assert classify_log("A benches Pikachu") == "play"
    assert classify_log("A used Thunder Shock and Dondozo is paralyzed") == "status"


def test_set_cards_sort_by_category_then_lower_stage_then_name():
    cards = [
        {"name": "Nest Ball", "category": "Trainer", "stage": "Item"},
        {"name": "Luminous Energy", "category": "Energy", "stage": "Special"},
        {"name": "Charizard", "category": "Pokemon", "stage": "Stage2"},
        {"name": "Pikachu", "category": "Pokemon", "stage": "Basic"},
        {"name": "Water Energy", "category": "Energy", "stage": "Basic"},
        {"name": "Charmeleon", "category": "Pokemon", "stage": "Stage 1"},
        {"name": "Charmander", "category": "Pokemon", "stage": "Basic"},
        {"name": "Boss's Orders", "category": "Trainer", "stage": "Supporter"},
        {"name": "Fire Energy", "category": "Energy", "stage": "Basic"},
    ]
    names = [card["name"] for _, card in sorted_set_cards(cards)]
    assert names == [
        "Charmander",
        "Pikachu",
        "Charmeleon",
        "Charizard",
        "Boss's Orders",
        "Nest Ball",
        "Fire Energy",
        "Water Energy",
        "Luminous Energy",
    ]


def test_set_cards_sort_keeps_original_index_for_replace():
    cards = [
        {"name": "Charizard", "category": "Pokemon", "stage": "Stage2"},
        {"name": "Charmander", "category": "Pokemon", "stage": "Basic"},
        {"name": "Charmander", "category": "Pokemon", "stage": "Basic"},
    ]
    ordered = sorted_set_cards(cards)
    assert [index for index, _ in ordered] == [1, 2, 0]
    assert ordered[0][1] is cards[1]
    assert ordered[1][1] is cards[2]


def test_markdown_tables_render_as_html_tables():
    js = _read("app.js")
    css = _read("styles.css")
    assert '<table class="data-table">' in js
    assert "function markdownTable" in js
    assert ".data-table" in css
    assert ".data-table-wrap" in css


def test_fate_panel_sections_and_labels():
    js = _read("app.js")
    for title in ("Ceilings", "Links", "Quality", "Swap table", "Compare", "Search"):
        assert f">{title}<" in js or f'"{title}"' in js or title in js
    assert 'id="fateCeilings"' in js
    assert 'id="fateLinks"' in js
    assert 'id="fateQuality"' in js
    assert 'id="fateSwaps"' in js
    assert 'id="fateCompare"' in js
    assert 'id="fateSearch"' in js
    assert "fast estimate, not a win rate" in js
    assert "luck given this fate" in js
    assert "relative improvement, not the best deck" in js
    accept = js[js.index("async function acceptFateSuggestion") : js.index("async function loadFateReadout")]
    assert 'api("/api/decks"' in accept
    assert "carrySetPlan(deck, copied)" in accept
    assert "data/lab" not in accept
    assert "seed-" not in accept
    assert "async function carrySetPlan" in js
    carry = js[js.index("async function carrySetPlan") : js.index("async function copySelectedSet")]
    assert "cloned?.id || null" in carry
    assert "|| plan.id" not in carry
    assert "clonedByKey[plan.name]" not in carry
    assert "deck_id: copied.id" in carry
    assert "but the plan did not carry." in js
    named = js[js.index("function cardNamed") : js.index("async function acceptFateSuggestion")]
    assert 'deck.kind === "spare"' in named
    assert "function fateStill" in js
    for fn in ("async function rankFate", "async function compareFate", "async function searchFate"):
        body = js[js.index(fn) : js.index(fn) + 900]
        assert "fateStill(" in body
    rank = js[js.index("async function rankFate") : js.index("async function compareFate")]
    assert "if (hasWeights) body.weights = weights" in rank
    assert "if (save) body.save = true" in rank


def test_set_cards_sort_treats_accented_names_as_base_letters():
    cards = [
        {"name": "Poké Pad", "category": "Trainer", "stage": "Item"},
        {"name": "Poke Ball", "category": "Trainer", "stage": "Item"},
        {"name": "Poké Ball", "category": "Trainer", "stage": "Item"},
    ]
    names = [card["name"] for _, card in sorted_set_cards(cards)]
    assert names == ["Poke Ball", "Poké Ball", "Poké Pad"]
