const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => [...document.querySelectorAll(sel)];
let state = { decks: [], strategies: [], rulePresets: [], scanCards: [], scanCrops: [], chatId: null, history: [], chatMode: "list", chatLang: "zh", chatOpened: false, rules: null, user: null, users: [] };
let lastFightDeck = { a: "", b: "" };
const setPlanPick = {};
let setCardQuery = "";
let lastSetCardsId = "";
let labCache = [];
const CHAT_STORE = "family-cup-chat-id";
const SFX_STORE = "family-cup-sfx";
const PAD_LANG_STORE = "family-cup-lang";
const SHINY_STORE = "family-cup-shiny";
const FIGHT_STORE = "family-cup-fight";
const SET_STORE = "family-cup-set";
const VIEW_STORE = "family-cup-view";
const LAB_STORE = "family-cup-lab";
const LAB_FILTER_STORE = "family-cup-lab-filter";
const GAMES_STORE = "family-cup-games";
const QUESTION_STORE = "family-cup-question";
const labFilter = recalledLabFilter();
let setRosterQuery = "";
let fightDeckQuery = "";
let ownedCardQuery = "";
const REDUCE = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const TYPE_TINT = {
  Grass: "#3dd68c",
  Fire: "#ff6b35",
  Water: "#4aa3ff",
  Lightning: "#ffcb05",
  Psychic: "#c77dff",
  Fighting: "#d97706",
  Darkness: "#7c5cff",
  Metal: "#9aa6b8",
  Fairy: "#ff8fab",
  Dragon: "#f59e0b",
  Colorless: "#d6d3d1",
  Trainer: "#60a5fa",
  Energy: "#fbbf24",
};

const CHIPS = [
  "你好！你会什么？",
  "Hi! What can you do?",
  "暴噬龟出现在起手 7 张的概率是多少？",
  "What is the probability Dondozo appears in the first 7 cards?",
  "帮两套牌对打，谁更强？",
  "Which cards should we trade so both sets get stronger?",
];

const CHAT_WELCOME = `你好！我是招式小熊 Combo Cub，可以直接跟我说话，也可以打字。
Hi! I’m Combo Cub — talk or type here and I’ll help with Family Cup.

中文和英文都可以。English or 中文 is fine.`;

function theaterBeats() {
  const size = Number(state.rules?.deck_size) || (currentRule() === "s30" ? 30 : 60);
  const prizes = prizeCount();
  const beats = [
    `Shuffling both ${size}-card Family Cup decks…`,
    `Setting ${prizes} prize cards face-down…`,
    "Mulligan until a Basic Pokémon…",
  ];
  if (state.rules?.pokemon_as_energy) beats.push("Attaching a Pokémon as matching energy…");
  else beats.push("Attaching Energy from hand…");
  beats.push("First player skips the draw and the attack…");
  beats.push("Checking paralysis, knockouts, and prize takes…");
  return beats;
}

async function api(path, opts = {}) {
  const res = await fetch(path, opts);
  if (res.status === 401 && path !== "/api/auth/me" && path !== "/api/auth/login") {
    showAuthGate();
  }
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

function showAuthGate() {
  document.body.classList.add("signed-out");
  closeCardSheet();
  $("#authGate")?.classList.remove("hidden");
  $("#accountBox")?.classList.add("hidden");
  closeSettings();
  shrinkAgent({ focusLauncher: false });
  $("#authEmail")?.focus();
}

function hideAuthGate() {
  document.body.classList.remove("signed-out");
  $("#authGate")?.classList.add("hidden");
}

function paintAccount() {
  const user = state.user;
  if (!user) {
    showAuthGate();
    return;
  }
  hideAuthGate();
  $("#accountBox")?.classList.remove("hidden");
  if ($("#accountEmail")) $("#accountEmail").textContent = user.email;
}

function settingsOpen() {
  const menu = $("#settingsMenu");
  return !!(menu && !menu.classList.contains("hidden"));
}

function closeSettings() {
  const menu = $("#settingsMenu");
  const inside = !!(menu && document.activeElement && menu.contains(document.activeElement));
  menu?.classList.add("hidden");
  $("#accountEmail")?.setAttribute("aria-expanded", "false");
  if (inside) $("#accountEmail")?.focus();
}

function toggleSettings() {
  const menu = $("#settingsMenu");
  if (!menu) return;
  if (!menu.classList.contains("hidden")) {
    closeSettings();
    return;
  }
  menu.classList.remove("hidden");
  $("#accountEmail")?.setAttribute("aria-expanded", "true");
  $("#sfxToggle")?.focus();
}

function clearClientSession() {
  state.user = null;
  state.decks = [];
  state.users = [];
  state.chatId = null;
  state.history = [];
  state.chatOpened = false;
  state.chatMode = "list";
  rememberChat(null);
}

async function submitAuth(register) {
  const email = $("#authEmail")?.value.trim();
  const password = $("#authPassword")?.value || "";
  $("#authError")?.classList.add("hidden");
  try {
    const user = await api(register ? "/api/auth/register" : "/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    state.chatId = null;
    state.history = [];
    state.chatOpened = false;
    state.chatMode = "list";
    rememberChat(null);
    state.user = user;
    shrinkAgent();
    await loadApp();
  } catch (err) {
    if ($("#authError")) {
      $("#authError").textContent = String(err.message || err).replace(/[{}"[\]]/g, " ").trim();
      $("#authError").classList.remove("hidden");
    }
  }
}

let fightWatchOpen = false;

function setFightWatching(on) {
  const view = $("#view-fight");
  if (!view) return;
  fightWatchOpen = !!on;
  view.classList.toggle("watching", fightWatchOpen);
  if (fightWatchOpen && $("#main")) $("#main").scrollTop = 0;
}

function show(view) {
  stopReplay();
  closeSettings();
  if (view === "chat") {
    closeCardSheet();
    openAgent();
    return;
  }
  if (!document.body.classList.contains("agent-open")) stopVoiceSession(false);

  if (view === "scan") view = "cards";
  closeCardSheet();
  $$("main > section").forEach((s) => s.classList.add("hidden"));
  $(`#view-${view}`).classList.remove("hidden");
  $$(".nav button").forEach((b) => {
    const on = b.dataset.view === view;
    b.classList.toggle("active", on);
    if (on) b.setAttribute("aria-current", "page");
    else b.removeAttribute("aria-current");
  });
  if (view === "decks") {
    fillViewSet($("#viewSet")?.value);
    renderDecks();
    renderArchive();
    renderUsers();
  }
  if (view === "cards") {
    paintCardPickerChrome();
    renderCollection();
  }
  if (view === "fight") {
    fillFight();
    const board = $("#simOut")?.querySelector(".watch-board");
    $("#view-fight")?.classList.toggle("watching", !!(fightWatchOpen && board));
    if (fightWatchOpen && board && $("#main")) $("#main").scrollTop = 0;
  } else {
    $("#view-fight")?.classList.remove("watching");
  }
  if (view === "lab") renderLab();
  rememberView(view);
  ping("click");
}

function recalledView() {
  try {
    const view = localStorage.getItem(VIEW_STORE);
    if (view === "cards" || view === "decks" || view === "fight" || view === "lab") return view;
  } catch {
    /* private mode */
  }
  return "cards";
}

function rememberView(view) {
  if (view !== "cards" && view !== "decks" && view !== "fight" && view !== "lab") return;
  try {
    localStorage.setItem(VIEW_STORE, view);
  } catch {
    /* private mode */
  }
}

function markdownInline(text) {
  return String(text || "").replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
}

function splitMdCells(line) {
  return String(line || "").trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim());
}

function isMdRow(line) {
  const trimmed = String(line || "").trim();
  return trimmed.startsWith("|") && trimmed.endsWith("|") && splitMdCells(trimmed).length > 1;
}

function isMdSep(line) {
  const cells = splitMdCells(line);
  return cells.length > 1 && cells.every((cell) => /^:?-{3,}:?$/.test(cell.replace(/\s/g, "")));
}

function markdownTable(headers, rows) {
  const head = headers.map((cell) => `<th>${markdownInline(cell)}</th>`).join("");
  const body = rows.map((row) => {
    const cells = headers.map((_, index) => `<td>${markdownInline(row[index] || "")}</td>`).join("");
    return `<tr>${cells}</tr>`;
  }).join("");
  return `<div class="data-table-wrap"><table class="data-table"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function md(text) {
  const escaped = String(text || "").replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const lines = escaped.split("\n");
  const blocks = [];
  let index = 0;
  while (index < lines.length) {
    if (isMdRow(lines[index]) && isMdSep(lines[index + 1] || "")) {
      const headers = splitMdCells(lines[index]);
      index += 2;
      const rows = [];
      while (index < lines.length && isMdRow(lines[index])) {
        rows.push(splitMdCells(lines[index]));
        index += 1;
      }
      blocks.push(markdownTable(headers, rows));
      continue;
    }
    blocks.push(markdownInline(lines[index]));
    index += 1;
  }
  return blocks.join("<br>");
}

function esc(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/"/g, "&quot;");
}

function when(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString();
}

function aiLabel(ai) {
  if (ai?.chat?.configured) {
    const model = ai.chat.model || "cursor";
    if (ai.chat.ready === false) return `Cursor · ${model} (offline)`;
    return `Cursor · ${model}`;
  }
  if (ai?.vision?.configured) return `Vision · ${ai.vision.provider}`;
  if (ai?.configured) return `${ai.provider} · ${ai.model}`;
  return "Agent";
}

function typeOf(card) {
  if (!card) return "Colorless";
  if (card.energy_type) return card.energy_type;
  if (Array.isArray(card.types) && card.types[0]) return card.types[0];
  const cat = String(card.category || "").toLowerCase();
  if (cat === "trainer") return "Trainer";
  if (cat === "energy") return "Energy";
  return "Colorless";
}

function typeMix(cards) {
  const counts = {};
  for (const card of cards || []) {
    const t = typeOf(card);
    counts[t] = (counts[t] || 0) + 1;
  }
  return Object.entries(counts).sort((a, b) => b[1] - a[1]);
}

function mixHtml(cards) {
  return typeMix(cards).slice(0, 4).map(([t, n]) =>
    `<span class="type-badge" style="background:${TYPE_TINT[t] || "#2a3548"};color:#0b1220">${esc(t)} ${n}</span>`
  ).join("");
}

function aceOf(deck) {
  const cards = deck?.cards || [];
  return cards.find((c) => c.image && String(c.category || "").toLowerCase() === "pokemon")
    || cards.find((c) => c.image)
    || cards[0]
    || null;
}

function classifyLog(line) {
  const text = String(line || "");
  if (/used .+ for \d+/i.test(text)) return "attack";
  if (/Knocked Out/i.test(text)) return "ko";
  if (/attaches|as .+ energy/i.test(text)) return "energy";
  if (/paralyz|asleep|burn|poison|confus/i.test(text)) return "status";
  if (/evolves/i.test(text)) return "evolve";
  if (/benches|plays |promotes|Switch|retreats/i.test(text)) return "play";
  if (/First player/i.test(text)) return "setup";
  return "note";
}

function catalogId(card) {
  return String(card?.id || card?.catalog_id || "").trim();
}

function cardKey(card) {
  const id = catalogId(card);
  if (id) return id;
  return foldName(card?.name);
}

function cardTile(card, opts = {}) {
  const tint = TYPE_TINT[typeOf(card)] || TYPE_TINT.Colorless;
  const name = esc(card.name || "Unknown");
  const hp = card.hp ? `${card.hp} HP` : "";
  const zoom = card.image && !opts.openDetail
    ? ` data-zoom="${esc(card.image)}" data-zoom-name="${name}"`
    : "";
  const img = card.image
    ? `<img src="${esc(card.image)}" alt="${name}"${zoom}>`
    : "";
  const replace = opts.deckId != null && opts.index != null
    ? `<button type="button" class="ghost quiet card-replace" data-replace-deck="${esc(opts.deckId)}" data-replace-idx="${opts.index}">Replace</button>`
    : "";
  const open = opts.openDetail
    ? ` role="button" tabindex="0" data-open-card="${esc(cardKey(card))}" data-card-name="${esc(card.name || "")}" data-card-id="${esc(catalogId(card))}"`
    : "";
  const setsNote = opts.setsNote ? `<span>${esc(opts.setsNote)}</span>` : `<span>${esc(card.category || "")} ${esc(card.stage || "")} ${hp}</span>`;
  return `<div class="card-tile holo" style="border-color:${tint}"${open}>
    ${hp ? `<span class="hp-pip">${esc(hp)}</span>` : ""}
    ${replace}
    ${img}
    <div class="meta"><b>${name}</b>${setsNote}</div>
  </div>`;
}

function toast(msg, kind = "ok") {
  const el = $("#toast");
  if (!el) return;
  el.textContent = msg;
  el.className = `toast ${kind === "bad" ? "bad" : ""}`;
  el.classList.remove("hidden");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => el.classList.add("hidden"), 2800);
}

const sfx = {
  on: false,
  ctx: null,
  ensure() {
    if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (this.ctx.state === "suspended") this.ctx.resume();
    return this.ctx;
  },
  beep(freq, dur, type = "square", gain = 0.04) {
    if (!this.on || REDUCE) return;
    try {
      const ctx = this.ensure();
      const osc = ctx.createOscillator();
      const g = ctx.createGain();
      osc.type = type;
      osc.frequency.value = freq;
      g.gain.value = gain;
      osc.connect(g); g.connect(ctx.destination);
      osc.start();
      g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + dur);
      osc.stop(ctx.currentTime + dur);
    } catch {
      /* audio is optional stadium flavor */
    }
  },
};

function ping(kind) {
  if (kind === "click") sfx.beep(520, 0.05, "square", 0.03);
  if (kind === "win") { sfx.beep(523, 0.12, "triangle", 0.05); setTimeout(() => sfx.beep(784, 0.18, "triangle", 0.05), 90); }
  if (kind === "ko") sfx.beep(196, 0.16, "sawtooth", 0.04);
}

function paintSfx() {
  const btn = $("#sfxToggle");
  if (!btn) return;
  btn.textContent = sfx.on ? "On" : "Off";
  btn.setAttribute("aria-checked", sfx.on ? "true" : "false");
}

function setChatLang(lang) {
  state.chatLang = lang === "en" ? "en" : "zh";
  if (voice.rec) voice.rec.lang = speechLang();
}

function speechSupported() {
  return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
}

function ttsSupported() {
  return "speechSynthesis" in window;
}

function speechLang() {
  // Talk listens in Chinese so an English browser locale does not drop 中文.
  return "zh-CN";
}

function speechLangFor(text) {
  if (/[\u3400-\u9fff]/.test(text || "")) return "zh-CN";
  if (/[A-Za-z]/.test(text || "")) return "en-US";
  return speechLang();
}

const voice = { rec: null, loop: false, speaking: false };

function paintTalkButton() {
  const mic = $("#chatMic");
  const hint = $("#chatVoiceHint");
  if (hint) hint.classList.toggle("hidden", !speechSupported());
  if (!mic) return;
  if (!speechSupported()) {
    mic.disabled = true;
    mic.textContent = "Mic unavailable";
    mic.setAttribute("aria-pressed", "false");
    return;
  }
  mic.disabled = false;
  if (voice.rec) {
    mic.classList.add("active");
    mic.setAttribute("aria-pressed", "true");
    mic.textContent = "🎤 Listening… tap to stop";
  } else if (voice.speaking) {
    mic.classList.add("active");
    mic.setAttribute("aria-pressed", "true");
    mic.textContent = "🔊 Speaking… tap to interrupt";
  } else {
    mic.classList.remove("active");
    mic.setAttribute("aria-pressed", "false");
    mic.textContent = "🎤 Talk";
  }
}

function speakableText(text) {
  const plain = String(text || "")
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/[_#>]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  const bits = [];
  let buf = "";
  for (const ch of plain) {
    buf += ch;
    if ("。！？.!?".includes(ch)) {
      bits.push(buf.trim());
      buf = "";
    }
  }
  if (buf.trim()) bits.push(buf.trim());
  return (bits.slice(0, 4).join(" ") || plain).slice(0, 420);
}

function pickVoice(lang) {
  const voices = window.speechSynthesis.getVoices() || [];
  const want = (lang || "en-US").toLowerCase();
  return voices.find((v) => (v.lang || "").toLowerCase().startsWith(want.slice(0, 2))) || null;
}

function stopSpeech() {
  voice.speaking = false;
  if (ttsSupported()) window.speechSynthesis.cancel();
}

function stopVoiceListen() {
  const rec = voice.rec;
  voice.rec = null;
  if (rec) {
    try { rec.onend = null; rec.onerror = null; rec.stop(); } catch { /* already stopped */ }
  }
  paintTalkButton();
}

function chatViewOpen() {
  return document.body.classList.contains("agent-open");
}

function stopVoiceSession(keepLoop) {
  if (!keepLoop) voice.loop = false;
  sendChat.muteSpeak = true;
  sendChat.pending = null;
  stopVoiceListen();
  stopSpeech();
  paintTalkButton();
}

const AGENT_SPLIT = window.matchMedia("(min-width: 1101px) and (hover: hover) and (pointer: fine)");

function agentSplitAllowed() {
  return AGENT_SPLIT.matches;
}

function paintAgentChrome() {
  const full = $("#agentFull");
  const on = document.body.classList.contains("agent-full");
  if (full) {
    full.hidden = !agentSplitAllowed();
    full.setAttribute("aria-pressed", on ? "true" : "false");
    full.title = on ? "Split" : "Fullscreen";
    full.textContent = on ? "Split" : "Fullscreen";
  }
}

function syncAgentLayout() {
  if (document.body.classList.contains("agent-open") && !agentSplitAllowed()) {
    document.body.classList.add("agent-full");
  }
  paintAgentChrome();
}

function openAgent() {
  closeCardSheet();
  document.body.classList.add("agent-open");
  const panel = $("#agentPanel");
  if (panel) panel.hidden = false;
  $("#cubLauncher")?.setAttribute("aria-expanded", "true");
  sendChat.muteSpeak = false;
  syncAgentLayout();
  renderChat();
  ping("click");
  $("#agentShrink")?.focus();
}

function shrinkAgent(opts = {}) {
  document.body.classList.remove("agent-open", "agent-full");
  const panel = $("#agentPanel");
  if (panel) panel.hidden = true;
  $("#cubLauncher")?.setAttribute("aria-expanded", "false");
  stopVoiceSession(false);
  paintAgentChrome();
  if (opts.focusLauncher !== false && !document.body.classList.contains("signed-out")) {
    $("#cubLauncher")?.focus();
  }
}

function toggleAgentFull() {
  if (!agentSplitAllowed()) {
    if (!document.body.classList.contains("agent-open")) openAgent();
    else syncAgentLayout();
    return;
  }
  if (!document.body.classList.contains("agent-open")) openAgent();
  document.body.classList.toggle("agent-full");
  paintAgentChrome();
}

function speakReply(text, fromVoice) {
  return new Promise((resolve) => {
    if (!fromVoice || !ttsSupported() || REDUCE) {
      resolve();
      return;
    }
    const spoken = speakableText(text);
    if (!spoken) {
      resolve();
      return;
    }
    stopSpeech();
    const utter = new SpeechSynthesisUtterance(spoken);
    utter.lang = speechLangFor(spoken);
    const chosen = pickVoice(utter.lang);
    if (chosen) utter.voice = chosen;
    utter.rate = utter.lang.startsWith("zh") ? 1 : 1.02;
    let settled = false;
    let safety;
    const started = Date.now();
    const done = (fromSafety) => {
      if (settled) return;
      const overdue = Date.now() - started >= 90000;
      if (fromSafety && !overdue && ttsSupported() && window.speechSynthesis.speaking) {
        safety = setTimeout(() => done(true), 2000);
        return;
      }
      settled = true;
      clearTimeout(safety);
      if (fromSafety && ttsSupported() && window.speechSynthesis.speaking) {
        window.speechSynthesis.cancel();
      }
      voice.speaking = false;
      paintTalkButton();
      resolve();
    };
    safety = setTimeout(() => done(true), Math.min(60000, 2500 + spoken.length * 80));
    utter.onend = () => done(false);
    utter.onerror = () => done(false);
    voice.speaking = true;
    paintTalkButton();
    window.speechSynthesis.speak(utter);
  });
}

function startVoiceListen() {
  if (!speechSupported() || sendChat.streaming || voice.rec) return;
  stopSpeech();
  const Ctor = window.SpeechRecognition || window.webkitSpeechRecognition;
  const rec = new Ctor();
  rec.lang = speechLang();
  rec.interimResults = true;
  rec.maxAlternatives = 1;
  rec.continuous = false;
  rec.onresult = (ev) => {
    let finalText = "";
    let live = "";
    for (let i = ev.resultIndex; i < ev.results.length; i += 1) {
      const chunk = ev.results[i][0]?.transcript || "";
      if (ev.results[i].isFinal) finalText += chunk;
      else live += chunk;
    }
    if ($("#chatInput")) $("#chatInput").value = (finalText || live).trim();
    if (finalText.trim()) {
      if (/[\u3400-\u9fff]/.test(finalText)) setChatLang("zh");
      else if (/[A-Za-z]/.test(finalText)) setChatLang("en");
      rec.onend = () => {
        voice.rec = null;
        paintTalkButton();
      };
      try { rec.stop(); } catch { /* ignore */ }
      if (sendChat.busy || sendChat.streaming) {
        sendChat.pending = { message: finalText.trim(), fromVoice: true };
        stopSpeech();
      } else {
        sendChat.fromVoice = true;
        sendChat();
      }
    }
  };
  rec.onend = () => {
    voice.rec = null;
    paintTalkButton();
  };
  rec.onerror = () => {
    voice.rec = null;
    paintTalkButton();
  };
  voice.rec = rec;
  paintTalkButton();
  try {
    rec.start();
  } catch {
    voice.rec = null;
    paintTalkButton();
  }
}

function toggleChatMic() {
  if (voice.speaking) {
    voice.loop = true;
    stopSpeech();
    startVoiceListen();
    return;
  }
  if (voice.rec) {
    voice.loop = false;
    stopVoiceListen();
    return;
  }
  if (!speechSupported() || sendChat.streaming) return;
  voice.loop = true;
  startVoiceListen();
}

function setBusy(on, line, withMask) {
  document.body.classList.toggle("busy", !!(on && withMask));
  const mask = $("#busyMask");
  if (mask) mask.classList.toggle("hidden", !(on && withMask));
  if (line && $("#busyLine")) $("#busyLine").textContent = line;
  if (!on) {
    stopTheater();
    if ($("#theaterLine")) $("#theaterLine").textContent = "";
  } else if (withMask) {
    startTheater();
  }
}

let theaterTimer = 0;
function startTheater() {
  stopTheater();
  if (REDUCE) return;
  const line = $("#theaterLine");
  if (!line) return;
  let i = 0;
  const tick = () => {
    const extra = theaterNames();
    const pool = theaterBeats().concat(extra);
    line.textContent = pool[i % pool.length];
    i += 1;
  };
  tick();
  theaterTimer = setInterval(tick, 900);
}
function stopTheater() {
  if (theaterTimer) clearInterval(theaterTimer);
  theaterTimer = 0;
}
function theaterNames() {
  const a = state.decks.find((d) => d.id === $("#deckA")?.value);
  const b = state.decks.find((d) => d.id === $("#deckB")?.value);
  const names = [...(a?.cards || []), ...(b?.cards || [])].map((c) => c.name).filter(Boolean);
  const pick = names[Math.floor(Math.random() * Math.max(names.length, 1))] || "a Basic";
  return [
    `${pick} hits the bench…`,
    `Looking up ${pick} in the prize cards…`,
    `Wondering if ${pick} can close this game…`,
  ];
}

function paintRules(rules) {
  state.rules = rules;
  if (!rules) return;
  const strip = $("#ruleStrip");
  if (strip) {
    const chips = [
      `${rules.deck_size} cards`,
      `${rules.prize_count} prizes`,
      `hand ${rules.opening_hand}`,
      rulePresetLabel(inferRulePreset(rules)),
    ];
    if (rules.extra_prize_for_ex) {
      chips.push("ex = 2 prizes · Mega ex = 3");
    }
    if (rules.max_copies_except_basic_energy) {
      chips.push(`max ${rules.max_copies_except_basic_energy} of a name`);
    }
    strip.innerHTML = chips.map((c) => `<span class="chip">${esc(c)}</span>`).join("");
  }
  ensurePrizePips();
  syncRulePreset(rules);
}

function inferRulePreset(rules) {
  if (!rules) return "s60";
  const size = Number(rules.deck_size);
  const copies = Number(rules.max_copies_except_basic_energy);
  const prizes = Number(rules.prize_count);
  if (size === 60 && copies === 4 && prizes === 6 && rules.pokemon_as_energy === false) return "s60";
  if (size === 30 && copies === 2 && prizes === 3 && rules.pokemon_as_energy === false) return "s30";
  if (size === 30 && copies === 4 && prizes === 3 && rules.pokemon_as_energy === false) return "c";
  if (rules.pokemon_as_energy === false) return "c";
  return "s60";
}

function syncRulePreset(rules) {
  fillUserRule();
  const sel = $("#userRule");
  if (!sel || !sel.options.length) return;
  const want = currentRule() || inferRulePreset(rules);
  if ([...sel.options].some((o) => o.value === want)) sel.value = want;
}

function fillUserRule() {
  const sel = $("#userRule");
  if (!sel) return;
  const keep = sel.value || currentRule();
  sel.innerHTML = ruleChoices()
    .map((p) => `<option value="${esc(p.preset)}">${esc(p.label)}</option>`)
    .join("");
  if ([...sel.options].some((o) => o.value === keep)) sel.value = keep;
}

function prizeCount() {
  const n = Number(state.rules?.prize_count);
  return Number.isFinite(n) && n > 0 ? n : 6;
}

function ensurePrizePips() {
  const n = prizeCount();
  for (const id of ["prizesA", "prizesB"]) {
    const row = $(`#${id}`);
    if (!row) continue;
    if (row.children.length === n) continue;
    row.innerHTML = Array.from({ length: n }, () => "<i></i>").join("");
  }
}

function paintPrizes(winner) {
  ensurePrizePips();
  const n = prizeCount();
  const fill = (id, taken) => {
    $$(`#${id} i`).forEach((el, i) => el.classList.toggle("taken", i < taken));
  };
  if (winner === "a") { fill("prizesA", n); fill("prizesB", 0); }
  else if (winner === "b") { fill("prizesA", 0); fill("prizesB", n); }
  else if (winner === "tie") {
    const half = Math.floor(n / 2);
    fill("prizesA", half);
    fill("prizesB", half);
  } else {
    fill("prizesA", 0);
    fill("prizesB", 0);
  }
}

function resetArenaResult() {
  const stage = $("#arenaStage");
  if (!stage) return;
  stage.classList.remove("winner-a", "winner-b", "winner-tie");
  if ($("#vsBadge")) $("#vsBadge").textContent = "VS";
  paintPrizes(null);
}

function paintArena() {
  const stage = $("#arenaStage");
  if (!stage) return;
  const a = state.decks.find((d) => d.id === $("#deckA")?.value);
  const b = state.decks.find((d) => d.id === $("#deckB")?.value);
  const aceA = aceOf(a);
  const aceB = aceOf(b);
  const faceA = $("#faceA");
  const faceB = $("#faceB");
  if (faceA) {
    faceA.src = aceA?.image || "/static/icon.svg";
    faceA.alt = aceA?.name || "Deck A";
  }
  if (faceB) {
    faceB.src = aceB?.image || "/static/icon.svg";
    faceB.alt = aceB?.name || "Deck B";
  }
  if ($("#nameA")) $("#nameA").textContent = a?.name || "Deck A";
  if ($("#nameB")) $("#nameB").textContent = b?.name || "Deck B";
  if ($("#mixA")) $("#mixA").innerHTML = mixHtml(a?.cards);
  if ($("#mixB")) $("#mixB").innerHTML = mixHtml(b?.cards);
  const sa = selectedDeckStrategy("a");
  const sb = selectedDeckStrategy("b");
  if ($("#planNameA")) $("#planNameA").textContent = sa ? `${sa.name}${sa.default ? " · default" : ""}` : "";
  if ($("#planNameB")) $("#planNameB").textContent = sb ? `${sb.name}${sb.default ? " · default" : ""}` : "";
  if ($("#stratBlurb")) {
    const bits = [
      sa ? `A ${sa.name}` : "",
      sb ? `B ${sb.name}` : "",
    ].filter(Boolean);
    $("#stratBlurb").textContent = bits.length ? bits.join("  ·  ") : "";
  }
  paintDeckPlan("a", sa);
  paintDeckPlan("b", sb);
  if ($("#arenaHint") && a && b) {
    const winning = stage.classList.contains("winner-a") ? "a"
      : stage.classList.contains("winner-b") ? "b"
      : stage.classList.contains("winner-tie") ? "tie"
      : "";
    const size = ruleDeckSize();
    const shortA = cardCount(a) !== size;
    const shortB = cardCount(b) !== size;
    if (a.id === b.id && !winning) $("#arenaHint").textContent = "Same set";
    else if (!winning && shortA && shortB) $("#arenaHint").textContent = "Both short";
    else if (!winning && shortA) $("#arenaHint").textContent = "A short";
    else if (!winning && shortB) $("#arenaHint").textContent = "B short";
    else if (winning === "a") $("#arenaHint").textContent = `${sa?.name || "A"} wins`;
    else if (winning === "b") $("#arenaHint").textContent = `${sb?.name || "B"} wins`;
    else if (winning === "tie") $("#arenaHint").textContent = "Even match";
    else $("#arenaHint").textContent = `${sa?.name || "A"} vs ${sb?.name || "B"}`;
  }
  paintFightReady();
}

async function loadApp() {
  paintAccount();
  const health = await api("/api/health");
  if ($("#agentModel")) $("#agentModel").textContent = aiLabel(health.ai);
  state.decks = await api("/api/decks");
  state.strategies = await api("/api/strategies");
  try {
    state.rulePresets = await api("/api/rule-presets");
  } catch {
    state.rulePresets = [];
  }
  if (state.user?.role === "admin") {
    try {
      state.users = await api("/api/users");
    } catch {
      state.users = [];
    }
  } else {
    state.users = [];
  }
  const preset = state.rulePresets?.find((p) => p.preset === currentRule());
  paintRules(preset || health.rules);
  fillFight();
  if ($("#games")) $("#games").value = recalledGames();
  if ($("#simQuestion")) $("#simQuestion").value = recalledQuestion();
  renderUsers();
  const start = recalledView();
  show(start);
  if (start === "cards") showPadCatalog();
}

function renderUsers() {
  const panel = $("#userPanel");
  const list = $("#userList");
  if (!panel || !list) return;
  if (state.user?.role !== "admin") {
    panel.classList.add("hidden");
    return;
  }
  panel.classList.remove("hidden");
  list.innerHTML = (state.users || []).map((u) =>
    `<div class="tiny">${esc(u.email)} · ${esc(u.role)}</div>`
  ).join("") || `<p class="tiny">No other trainers yet.</p>`;
}

async function boot() {
  try {
    if (localStorage.getItem(SHINY_STORE) === "1") document.body.classList.add("shiny");
    sfx.on = localStorage.getItem(SFX_STORE) === "1";
  } catch {
    /* private mode */
  }
  paintSfx();
  paintTalkButton();
  CHIPS.forEach((q) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = q;
    b.onclick = () => {
      startNewChat();
      openAgent();
      $("#chatInput").value = q;
      sendChat();
    };
    $("#chips").appendChild(b);
  });
  $("#authForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    submitAuth(false);
  });
  $("#authRegister")?.addEventListener("click", () => submitAuth(true));
  $("#logoutBtn")?.addEventListener("click", async () => {
    try {
      await api("/api/auth/logout", { method: "POST" });
    } catch {
      /* already signed out */
    }
    clearClientSession();
    showAuthGate();
    shrinkAgent({ focusLauncher: false });
  });
  try {
    state.user = await api("/api/auth/me");
    await loadApp();
  } catch {
    showAuthGate();
  }
}

function currentRule() {
  const key = state.user?.rule_preset;
  if (key === "s30" || key === "s60") return key;
  return "s60";
}

function rulePresetLabel(preset, fallback) {
  const fromApi = (state.rulePresets || []).find((p) => p.preset === preset)?.label;
  if (fromApi) return fromApi;
  if (preset === "s60") return "Standard 60 cards, 4 of a name";
  if (preset === "s30") return "Standard 30 cards, 2 of a name";
  if (preset === "c") return "30 Cards 4 of a name";
  if (preset === "b") return "30 Cards 4 of a name, Pokémon = Energy";
  return fallback || preset || "";
}

function knownRuleKeys() {
  const fromApi = (state.rulePresets || []).map((p) => p.preset).filter(Boolean);
  return fromApi.length ? fromApi : ["s30", "s60"];
}

function ruleChoices() {
  const presets = state.rulePresets?.length
    ? state.rulePresets
    : [
        { preset: "s30", label: "Standard 30 cards, 2 of a name" },
        { preset: "s60", label: "Standard 60 cards, 4 of a name" },
      ];
  return presets.map((p) => ({
    preset: p.preset,
    label: p.label || rulePresetLabel(p.preset, p.label),
  }));
}

function deckRulePresets(d) {
  const allowed = new Set(knownRuleKeys());
  if (Array.isArray(d?.rule_presets) && d.rule_presets.length) {
    return d.rule_presets.filter((k) => allowed.has(k));
  }
  const r = d?.rule_preset;
  if (r === "s30") return ["s30"];
  if (r === "s60") return ["s60"];
  return ["s60"];
}

function deckRulePreset(d) {
  const keys = deckRulePresets(d);
  if (keys.length === 1) return keys[0];
  if (d?.rule_preset) return d.rule_preset;
  return "any";
}

function decksMatchingRule(preset, { includeSpare = true } = {}) {
  const key = preset || currentRule();
  return (state.decks || []).filter((d) => {
    if (d.archived) return false;
    if (!includeSpare && d.kind === "spare") return false;
    return deckRulePresets(d).includes(key);
  });
}

function deckStrategies(deck) {
  return Array.isArray(deck?.strategies) ? deck.strategies : [];
}

function applyFightPlan(deckId, strategyId) {
  if (!deckId || !strategyId) return;
  for (const side of ["a", "b"]) {
    const deckSel = $(side === "a" ? "#deckA" : "#deckB");
    const stratSel = $(side === "a" ? "#stratA" : "#stratB");
    if (deckSel?.value !== deckId || !stratSel) continue;
    if ([...stratSel.options].some((o) => o.value === strategyId)) stratSel.value = strategyId;
  }
  rememberFight();
  paintArena();
}

function savedStrategyView(row, deck) {
  if (!row) return null;
  const spec = row.spec && typeof row.spec === "object" ? row.spec : {};
  const prefKeys = [
    ["prefer_damage", "Damage"],
    ["prefer_status", "Status"],
    ["bench_fill", "Bench"],
    ["evolve_asap", "Evolve"],
    ["attach_pokemon_as_energy", "Pokémon as Energy"],
    ["item_spend", "Items"],
    ["self_preserve", "Preserve"],
  ];
  const preferences = Array.isArray(row.preferences) && row.preferences.length
    ? row.preferences
    : prefKeys.flatMap(([id, label]) => {
      const value = Number(spec[id]);
      return Number.isFinite(value) ? [{ id, label, value }] : [];
    });
  const names = new Set((deck?.cards || []).map((card) => card?.name).filter(Boolean));
  const comboFrom = (id, title, cards, preference) => {
    const wanted = (cards || []).filter(Boolean);
    if (!wanted.length) return null;
    const present = wanted.filter((name) => names.has(name));
    const missing = wanted.filter((name) => !names.has(name));
    if (!present.length && !missing.length) return null;
    return { id, title, cards: present, missing, preference };
  };
  const combos = Array.isArray(row.combos) && row.combos.length
    ? row.combos
    : [
      comboFrom("cmb_saved_keep", "Keep", spec.protect, "Saved keep list for this overlay."),
      comboFrom("cmb_saved_search", "Search", spec.search_aces, "Saved search preference."),
      comboFrom("cmb_saved_closers", "Closers", spec.closers, "Saved closers."),
    ].filter(Boolean);
  return {
    ...row,
    spec,
    description: row.description || spec.description || "",
    preferences,
    combos,
  };
}

function libraryStrategyView(row, deck) {
  if (!row) return null;
  const spec = row.spec && typeof row.spec === "object" ? row.spec : row;
  const prefKeys = [
    ["prefer_damage", "Damage"],
    ["prefer_status", "Status"],
    ["bench_fill", "Bench"],
    ["evolve_asap", "Evolve"],
    ["attach_pokemon_as_energy", "Pokémon as Energy"],
    ["item_spend", "Items"],
    ["self_preserve", "Preserve"],
  ];
  const preferences = Array.isArray(row.preferences) && row.preferences.length
    ? row.preferences
    : prefKeys.flatMap(([id, label]) => {
      const value = Number(spec[id]);
      return Number.isFinite(value) ? [{ id, label, value }] : [];
    });
  const names = new Set((deck?.cards || []).map((card) => card?.name).filter(Boolean));
  const comboFrom = (id, title, cards, preference) => {
    const wanted = (cards || []).filter(Boolean);
    if (!wanted.length) return null;
    const present = wanted.filter((name) => names.has(name));
    const missing = wanted.filter((name) => !names.has(name));
    if (!present.length && !missing.length) return null;
    return { id, title, cards: present, missing, preference };
  };
  const combos = Array.isArray(row.combos) && row.combos.length
    ? row.combos
    : [
      comboFrom(`cmb_keep_${row.name || row.id}`, "Keep", spec.protect, "Do not spend these as Energy or as cheap prizes."),
      comboFrom(`cmb_search_${row.name || row.id}`, "Search", spec.search_aces, "Search prefers these cards."),
      comboFrom(`cmb_closers_${row.name || row.id}`, "Closers", spec.closers, "This plan's closers."),
    ].filter(Boolean);
  return {
    ...row,
    id: row.id || row.name,
    name: row.name || row.id,
    source: "library",
    spec,
    description: row.description || spec.description || "",
    preferences,
    combos,
    deck_id: deck?.id || row.deck_id || null,
  };
}

function guestPlanView(strategyId, deck) {
  if (!strategyId) return null;
  if (String(strategyId).startsWith("user:")) {
    return savedStrategyView((state.strategies || []).find((row) => row.id === strategyId && row.source === "user"), deck);
  }
  return libraryStrategyView(
    (state.strategies || []).find((row) => row.source === "library" && (row.id === strategyId || row.name === strategyId)),
    deck,
  );
}

function ensureFightStratOption(sel, strategyId) {
  if (!sel || !strategyId || [...sel.options].some((o) => o.value === strategyId)) return;
  if (String(strategyId).startsWith("user:")) {
    const saved = (state.strategies || []).find((row) => row.id === strategyId && row.source === "user");
    if (!saved) return;
    const opt = document.createElement("option");
    opt.value = saved.id;
    opt.textContent = `${saved.name} (saved)`;
    sel.appendChild(opt);
    return;
  }
  const lib = (state.strategies || []).find((row) => row.source === "library" && (row.id === strategyId || row.name === strategyId));
  if (!lib) return;
  const opt = document.createElement("option");
  opt.value = lib.id || lib.name;
  opt.textContent = lib.name || strategyId;
  sel.appendChild(opt);
}

function isLibraryPlanId(planId) {
  const raw = String(planId || "");
  return Boolean(raw) && (state.strategies || []).some((row) => row.source === "library" && (row.id === raw || row.name === raw));
}

function selectedDeckStrategy(side) {
  const deckId = $(side === "a" ? "#deckA" : "#deckB")?.value;
  const stratId = $(side === "a" ? "#stratA" : "#stratB")?.value;
  const deck = (state.decks || []).find((d) => d.id === deckId);
  const plays = deckStrategies(deck);
  return plays.find((s) => s.id === stratId)
    || plays.find((s) => (s.id || s.name) === stratId && s.source !== "user")
    || (!isLibraryPlanId(stratId) ? plays.find((s) => s.name === stratId) : null)
    || guestPlanView(stratId, deck)
    || plays[0]
    || null;
}

function deckCardByName(deck, name) {
  const folded = foldName(name);
  return (deck?.cards || []).find((card) => foldName(card.name) === folded) || { name };
}

function comboCopyCount(deck, name) {
  const folded = foldName(name);
  return (deck?.cards || []).filter((card) => foldName(card.name) === folded).length;
}

function comboChip(name, deck, missing) {
  const copies = comboCopyCount(deck, name);
  const label = missing ? `${name} · missing` : (copies > 1 ? `${name} ×${copies}` : name);
  const cls = missing ? "combo-chip missing" : "combo-chip";
  return `<button type="button" class="${cls}" data-combo-card="${esc(name)}" data-combo-deck="${esc(deck?.id || "")}">${esc(label)}</button>`;
}

function comboCardsHtml(combo, deck) {
  const cards = combo.cards || [];
  const missing = combo.missing || [];
  if (!cards.length && !missing.length) return "";
  return `<div class="combo-chips">${cards.map((name) => comboChip(name, deck, false)).join("")}${missing.map((name) => comboChip(name, deck, true)).join("")}</div>`;
}

function planHtml(strategy, deck, opts = {}) {
  if (!strategy) return `<p class="tiny">This deck has no strategy yet.</p>`;
  const prefs = (strategy.preferences || []).map((pref) => {
    const pct = Math.round(Math.max(0, Math.min(1, Number(pref.value) || 0)) * 100);
    return `<div class="pref-row"><span>${esc(pref.label)}</span><i style="--w:${pct}%"></i><em>${pct}</em></div>`;
  }).join("");
  const missingCards = [...new Set((strategy.combos || []).flatMap((combo) => combo.missing || []))];
  const missNote = missingCards.length
    ? `<p class="tiny plan-missing">${missingCards.length === 1 ? "1 combo card is" : `${missingCards.length} combo cards are`} missing from this list: ${esc(missingCards.join(", "))}</p>`
    : "";
  const combos = (strategy.combos || []).map((combo) => `
    <article class="combo-card">
      <strong>${esc(combo.title || combo.id || "Combo")}</strong>
      ${comboCardsHtml(combo, deck)}
      <p class="tiny">${esc(combo.preference || "")}</p>
    </article>`).join("");
  const writeup = strategy.description
    ? `<details class="plan-writeup"><summary>How this plan plays</summary><p class="tiny">${esc(strategy.description)}</p></details>`
    : "";
  const prefBlock = opts.compact
    ? `<details class="plan-writeup"><summary>Preferences</summary><div class="pref-list">${prefs || `<p class="tiny">No preference weights on this strategy.</p>`}</div></details>`
    : `<h3>Preferences</h3><div class="pref-list">${prefs || `<p class="tiny">No preference weights on this strategy.</p>`}</div>`;
  const source = strategy.source === "user" ? "saved" : "shipped";
  const edit = opts.edit && deck
    ? `<button type="button" class="ghost" data-edit-plan="${esc(strategy.deck_id || deck.id)}" data-edit-strat="${esc(strategy.id || strategy.name || "")}">Edit this plan</button>`
    : "";
  return `
    <div class="plan-head">
      <div>
        <div class="plan-kicker">${esc(source)} plan</div>
        <strong>${esc(strategy.name || strategy.id || "Strategy")}</strong>
      </div>
      <div class="plan-head-tools">
        ${strategy.default ? `<span class="plan-default">Deck default</span>` : ""}
        ${edit}
      </div>
    </div>
    ${writeup}
    ${prefBlock}
    <h3>Combos</h3>
    ${missNote}
    <div class="combo-list">${combos || `<p class="tiny">No combo cards from this list matched.</p>`}</div>
  `;
}

function bindPlanCards(root) {
  if (!root) return;
  root.querySelectorAll("[data-combo-card]").forEach((btn) => {
    btn.onclick = () => {
      const deck = (state.decks || []).find((d) => d.id === btn.dataset.comboDeck);
      const name = btn.dataset.comboCard;
      if ($("#view-decks") && !$("#view-decks").classList.contains("hidden") && deck && $("#viewSet")?.value === deck.id) {
        jumpToSetCard(deck, name);
        return;
      }
      if (deck && btn.classList.contains("missing")) {
        addMissingComboCard(deck, name);
        return;
      }
      openCardDetail(deckCardByName(deck, name));
    };
  });
  root.querySelectorAll("[data-edit-plan]").forEach((btn) => {
    btn.onclick = () => openSetPlan(btn.dataset.editPlan, btn.dataset.editStrat);
  });
}

function fightStratChipsHtml(side, deck, current) {
  const plays = deckStrategies(deck).slice();
  if (current && !plays.some((s) => (s.id || s.name) === (current.id || current.name))) plays.push(current);
  if (plays.length < 2) return "";
  return `<div class="plan-switch">${plays.map((s) => {
    const value = s.id || s.name;
    const base = s.source === "user" ? `${s.name} (saved)` : s.name;
    const label = s.default ? `${base} · default` : base;
    const on = current && (current.id || current.name) === value;
    return `<button type="button" class="${on ? "" : "secondary"}" data-fight-side="${esc(side)}" data-fight-strat="${esc(value)}" aria-pressed="${on ? "true" : "false"}">${esc(label)}</button>`;
  }).join("")}</div>`;
}

function bindFightStratChips(root, side) {
  root?.querySelectorAll("[data-fight-strat]").forEach((btn) => {
    btn.onclick = () => {
      const sel = $(side === "a" ? "#stratA" : "#stratB");
      if (!sel) return;
      sel.value = btn.dataset.fightStrat;
      resetArenaResult();
      rememberFight();
      paintArena();
    };
  });
}

function paintFightStratChips(side, deck, current) {
  const box = $(side === "a" ? "#stratChipsA" : "#stratChipsB");
  if (!box) return;
  box.innerHTML = fightStratChipsHtml(side, deck, current);
  bindFightStratChips(box, side);
}

function paintDeckPlan(side, strategy) {
  const box = $(side === "a" ? "#planA" : "#planB");
  if (!box) return;
  const deckId = $(side === "a" ? "#deckA" : "#deckB")?.value;
  const deck = (state.decks || []).find((d) => d.id === deckId);
  box.innerHTML = planHtml(strategy, deck, { compact: true, edit: true });
  bindPlanCards(box);
  paintFightStratChips(side, deck, strategy);
}

function selectedSetStrategy(deck) {
  const plays = deckStrategies(deck);
  const picked = setPlanPick[deck?.id];
  return plays.find((s) => s.id === picked)
    || plays.find((s) => (s.id || s.name) === picked && s.source !== "user")
    || (!isLibraryPlanId(picked) ? plays.find((s) => s.name === picked) : null)
    || guestPlanView(picked, deck)
    || plays.find((s) => s.default)
    || plays[0]
    || null;
}

function planSaveHtml(deck, strategy) {
  if (!strategy) return "";
  const prefs = (strategy.preferences || []).filter((pref) => pref.id && pref.id !== "hold_as_energy");
  const sliders = prefs.map((pref) => {
    const pct = Math.round(Math.max(0, Math.min(1, Number(pref.value) || 0)) * 100);
    return `<label>${esc(pref.label)}<input type="range" min="0" max="100" value="${pct}" data-plan-pref="${esc(pref.id)}" /><em>${pct}</em></label>`;
  }).join("");
  const saveLabel = strategy.source === "user" ? "Update this plan" : "Save as my plan";
  const onSet = deckStrategies(deck).some((row) => (row.id || row.name) === (strategy.id || strategy.name));
  const defaultBtn = strategy.default || !onSet
    ? ""
    : `<button type="button" class="secondary" id="makePlanDefault">Use as Fight default</button>`;
  const deleteBtn = strategy.source === "user"
    ? `<button type="button" class="danger" id="deletePlanBtn">Delete this plan</button>`
    : "";
  return `
    <div class="plan-tools">${defaultBtn}${deleteBtn}</div>
    <details class="plan-save">
      <summary>${esc(saveLabel)}</summary>
      <p class="tiny">${strategy.source === "user" && strategy.id && !strategy.deck_id
        ? "This saved overlay is shared across your sets. Combos still come from the printed list. Saving also makes this the Fight default."
        : "Saved plans stay on this set. Combos still come from the printed list. Saving also makes this the Fight default."}</p>
      <label for="savePlanName">Name</label>
      <input id="savePlanName" value="${esc(strategy.source === "user" ? strategy.name : `${deck.name} · ${strategy.name}`)}" />
      <div class="pref-edit">${sliders || `<p class="tiny">No preference weights to edit.</p>`}</div>
      <button type="button" id="savePlanBtn">${esc(saveLabel)}</button>
    </details>`;
}

function setPlanHtml(deck) {
  const plays = deckStrategies(deck).slice();
  const current = selectedSetStrategy(deck);
  if (current && !plays.some((s) => (s.id || s.name) === (current.id || current.name))) plays.push(current);
  const chips = plays.map((s) => {
    const value = s.id || s.name;
    const base = s.source === "user" ? `${s.name} (saved)` : s.name;
    const label = s.default ? `${base} · default` : base;
    const on = current && (current.id || current.name) === value;
    return `<button type="button" class="${on ? "" : "secondary"}" data-set-plan="${esc(value)}" aria-pressed="${on ? "true" : "false"}">${esc(label)}</button>`;
  }).join("");
  return `
    <div class="panel" id="setPlanPanel" data-deck-id="${esc(deck.id)}">
      <div class="plan-head">
        <h3>Plan</h3>
        <button type="button" id="fightThisSet"${cardCount(deck) === ruleDeckSize() ? "" : " disabled"}>Fight this set</button>
      </div>
      <p class="tiny">This list's strategies travel with the deck. Fight uses the default unless you override it.</p>
      <div class="plan-switch">${chips || `<p class="tiny">No strategy on this list yet.</p>`}</div>
      <div id="setPlanBody" class="deck-plan">${planHtml(current, deck)}</div>
      ${planSaveHtml(deck, current)}
    </div>`;
}

function bindSetPlan(deck) {
  const panel = $("#setPlanPanel");
  if (!panel) return;
  bindPlanCards(panel);
  panel.querySelectorAll("[data-set-plan]").forEach((btn) => {
    btn.onclick = () => {
      setPlanPick[deck.id] = btn.dataset.setPlan;
      renderDecks();
    };
  });
  panel.querySelectorAll("[data-plan-pref]").forEach((input) => {
    input.oninput = () => {
      const em = input.parentElement?.querySelector("em");
      if (em) em.textContent = input.value;
    };
  });
  $("#fightThisSet")?.addEventListener("click", () => fightThisSet(deck.id, selectedSetStrategy(deck)?.id || selectedSetStrategy(deck)?.name));
  $("#savePlanBtn")?.addEventListener("click", () => saveSetPlan(deck));
  $("#makePlanDefault")?.addEventListener("click", () => makeSetPlanDefault(deck));
  $("#deletePlanBtn")?.addEventListener("click", () => deleteSetPlan(deck));
}

async function saveSetPlan(deck) {
  const current = selectedSetStrategy(deck);
  if (!current) return;
  const name = ($("#savePlanName")?.value || "").trim() || `${deck.name} plan`;
  const spec = { ...(current.spec || {}) };
  document.querySelectorAll("[data-plan-pref]").forEach((input) => {
    spec[input.dataset.planPref] = Math.max(0, Math.min(1, Number(input.value) / 100));
  });
  const payload = { name, spec };
  if (current.source === "user" && current.id) payload.id = current.id;
  if (!(current.source === "user" && current.id && !current.deck_id)) payload.deck_id = deck.id;
  try {
    const saved = await api("/api/strategies", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    state.decks = await api("/api/decks");
    state.strategies = await api("/api/strategies");
    setPlanPick[deck.id] = saved.id;
    try {
      await api(`/api/decks/${encodeURIComponent(deck.id)}/default-strategy`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ strategy_id: saved.id }),
      });
      state.decks = await api("/api/decks");
    } catch (err) {
      toast(err.message, "bad");
    }
    fillFight();
    applyFightPlan(deck.id, saved.id);
    renderDecks();
    toast(`Saved ${saved.name} on ${deck.name}`);
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function makeSetPlanDefault(deck) {
  const current = selectedSetStrategy(deck);
  if (!current) return;
  try {
    const saved = await api(`/api/decks/${encodeURIComponent(deck.id)}/default-strategy`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ strategy_id: current.id || current.name }),
    });
    const i = state.decks.findIndex((d) => d.id === deck.id);
    if (i >= 0) state.decks[i] = saved;
    else state.decks = await api("/api/decks");
    fillFight();
    applyFightPlan(deck.id, saved.default_strategy_id || current.id || current.name);
    renderDecks();
    toast(`${current.name} is the Fight default for ${deck.name}`);
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function deleteSetPlan(deck) {
  const current = selectedSetStrategy(deck);
  if (!current || current.source !== "user" || !current.id) return;
  const shared = !current.deck_id;
  const ask = shared
    ? `Delete ${current.name}? This overlay is shared across your sets. Fight will fall back to the shipped plan.`
    : `Delete ${current.name}? Fight will fall back to the shipped plan.`;
  if (!window.confirm(ask)) return;
  try {
    await api(`/api/strategies/${encodeURIComponent(current.id)}`, { method: "DELETE" });
    delete setPlanPick[deck.id];
    state.decks = await api("/api/decks");
    state.strategies = await api("/api/strategies");
    fillFight();
    renderDecks();
    toast(`Deleted ${current.name}`);
  } catch (err) {
    toast(err.message, "bad");
  }
}

function fightThisSet(deckId, strategyId) {
  const visible = decksMatchingRule(currentRule());
  const deck = visible.find((d) => d.id === deckId);
  if (!deck) {
    toast("That set is not in the current rule.", "bad");
    return;
  }
  if (cardCount(deck) !== ruleDeckSize()) {
    toast(`Each list needs ${ruleDeckSize()} cards for this rule.`, "bad");
    return;
  }
  show("fight");
  clearFightSearch();
  fillFight();
  const sel = $("#deckA");
  if (sel && [...sel.options].some((o) => o.value === deckId)) sel.value = deckId;
  fillFight();
  if ($("#deckB")?.value === deckId) {
    const other = visible.find((d) => d.id !== deckId && d.kind !== "spare") || visible.find((d) => d.id !== deckId);
    if (other && $("#deckB")) {
      $("#deckB").value = other.id;
      fillFight();
    }
  }
  if (strategyId && $("#stratA")) {
    ensureFightStratOption($("#stratA"), strategyId);
    if ([...$("#stratA").options].some((o) => o.value === strategyId)) {
      $("#stratA").value = strategyId;
      rememberFight();
      paintArena();
    }
  }
  $("#main")?.scrollTo({ top: 0, behavior: REDUCE ? "auto" : "smooth" });
}

function swapFightSides() {
  const deckA = $("#deckA")?.value;
  const deckB = $("#deckB")?.value;
  const stratA = $("#stratA")?.value;
  const stratB = $("#stratB")?.value;
  if ($("#deckA") && deckB) $("#deckA").value = deckB;
  if ($("#deckB") && deckA) $("#deckB").value = deckA;
  fillFight();
  ensureFightStratOption($("#stratA"), stratB);
  ensureFightStratOption($("#stratB"), stratA);
  if (stratB && $("#stratA") && [...$("#stratA").options].some((o) => o.value === stratB)) $("#stratA").value = stratB;
  if (stratA && $("#stratB") && [...$("#stratB").options].some((o) => o.value === stratA)) $("#stratB").value = stratA;
  rememberFight();
  resetArenaResult();
  paintArena();
}

function recalledFight() {
  try {
    return JSON.parse(localStorage.getItem(FIGHT_STORE) || "null");
  } catch {
    return null;
  }
}

function rememberFight() {
  try {
    localStorage.setItem(FIGHT_STORE, JSON.stringify({
      rule: currentRule(),
      a: $("#deckA")?.value || "",
      b: $("#deckB")?.value || "",
      sa: $("#stratA")?.value || "",
      sb: $("#stratB")?.value || "",
    }));
  } catch {
    /* private mode */
  }
}

function fightDeckHaystack(deck) {
  const plays = deckStrategies(deck).map((s) => s.name).join(" ");
  const cards = (deck?.cards || []).map((c) => c?.name || "").join(" ");
  return `${deck?.name || ""} ${deckDefaultName(deck)} ${plays} ${cards}`.toLowerCase();
}

function fightVisibleDecks() {
  const visible = decksMatchingRule(currentRule());
  const q = fightDeckQuery.trim().toLowerCase();
  if (!q) return visible;
  const keep = new Set([$("#deckA")?.value, $("#deckB")?.value].filter(Boolean));
  return visible.filter((deck) => keep.has(deck.id) || fightDeckHaystack(deck).includes(q));
}

function clearFightSearch() {
  fightDeckQuery = "";
  const input = $("#fightSetSearch");
  if (input) input.value = "";
}

function fightListsReady() {
  const a = (state.decks || []).find((d) => d.id === $("#deckA")?.value);
  const b = (state.decks || []).find((d) => d.id === $("#deckB")?.value);
  if (!a || !b) return "Pick two sets.";
  if (a.id === b.id) return "Pick two different sets.";
  const size = ruleDeckSize();
  if (cardCount(a) !== size || cardCount(b) !== size) return `Each list needs ${size} cards for this rule.`;
  return "";
}

function openFightSet(side) {
  const id = $(side === "a" ? "#deckA" : "#deckB")?.value;
  if (!id) return;
  show("decks");
  fillViewSet(id);
  rememberSet(id);
  renderDecks();
}

function paintFightReady() {
  const reason = fightListsReady();
  const blocked = Boolean(reason);
  for (const id of ["runSim", "watchOne", "runTrades"]) {
    const btn = $(`#${id}`);
    if (btn) btn.toggleAttribute("disabled", blocked);
  }
  const hint = $("#fightReadyHint");
  if (hint) {
    hint.hidden = !blocked;
    hint.textContent = blocked ? reason : "";
  }
  const actions = $("#fightReadyActions");
  if (!actions) return;
  const a = (state.decks || []).find((d) => d.id === $("#deckA")?.value);
  const b = (state.decks || []).find((d) => d.id === $("#deckB")?.value);
  const size = ruleDeckSize();
  const bits = [];
  if (a && cardCount(a) !== size) bits.push(`<button type="button" class="secondary" data-open-fight-set="a">Open A in Sets</button>`);
  if (b && cardCount(b) !== size) bits.push(`<button type="button" class="secondary" data-open-fight-set="b">Open B in Sets</button>`);
  actions.hidden = !bits.length;
  actions.innerHTML = bits.join("");
  actions.querySelectorAll("[data-open-fight-set]").forEach((btn) => {
    btn.onclick = () => openFightSet(btn.dataset.openFightSet);
  });
}

function fillFight() {
  const keep = {
    a: $("#deckA")?.value,
    b: $("#deckB")?.value,
    sa: $("#stratA")?.value,
    sb: $("#stratB")?.value,
  };
  const recalled = recalledFight();
  if (!keep.a && recalled && recalled.rule === currentRule()) {
    keep.a = recalled.a;
    keep.b = recalled.b;
    keep.sa = recalled.sa;
    keep.sb = recalled.sb;
    if (!lastFightDeck.a) lastFightDeck = { a: keep.a || "", b: keep.b || "" };
  }
  const pick = (sel, preferred, fallback) => {
    if (!sel) return;
    if (preferred && [...sel.options].some((o) => o.value === preferred)) sel.value = preferred;
    else if (fallback) sel.value = fallback;
  };
  const rule = currentRule();
  const visible = fightVisibleDecks();
  for (const id of ["deckA", "deckB"]) {
    const sel = $(`#${id}`);
    if (!sel) continue;
    sel.innerHTML = visible.map((d) => `<option value="${esc(d.id)}">${esc(deckOptionLabel(d))}</option>`).join("");
  }
  const lists = decksMatchingRule(rule).filter((d) => d.kind !== "spare");
  const fallbackA = rule === "s30"
    ? (lists.find((d) => d.id === "seed-t") || lists[0])
    : (lists.find((d) => d.id === "seed-c60") || lists.find((d) => d.id === "seed-g") || lists[0]);
  const fallbackB = rule === "s60"
    ? (lists.find((d) => d.id === "seed-g") || lists.find((d) => d.id === "seed-t60") || lists[1] || lists[0])
    : (lists[1] || lists[0]);
  pick($("#deckA"), keep.a, fallbackA?.id);
  pick($("#deckB"), keep.b, fallbackB?.id);
  const fillSide = (side, keepStrat) => {
    const deckId = $(side === "a" ? "#deckA" : "#deckB")?.value;
    const sel = $(side === "a" ? "#stratA" : "#stratB");
    const deck = visible.find((d) => d.id === deckId) || (state.decks || []).find((d) => d.id === deckId);
    if (!sel) return;
    const plays = deckStrategies(deck);
    sel.innerHTML = plays.map((s) => {
      const value = s.id || s.name;
      const base = s.source === "user" ? `${s.name} (saved)` : s.name;
      const label = s.default ? `${base} · default` : base;
      return `<option value="${esc(value)}">${esc(label)}</option>`;
    }).join("");
    if (keepStrat) ensureFightStratOption(sel, keepStrat);
    pick(sel, keepStrat, deck?.default_strategy_id || plays[0]?.id || plays[0]?.name || null);
  };
  fillSide("a", lastFightDeck.a && lastFightDeck.a === $("#deckA")?.value ? keep.sa : null);
  fillSide("b", lastFightDeck.b && lastFightDeck.b === $("#deckB")?.value ? keep.sb : null);
  const now = {
    a: $("#deckA")?.value,
    b: $("#deckB")?.value,
    sa: $("#stratA")?.value,
    sb: $("#stratB")?.value,
  };
  lastFightDeck = { a: now.a || "", b: now.b || "" };
  if (keep.a && (keep.a !== now.a || keep.b !== now.b || keep.sa !== now.sa || keep.sb !== now.sb)) {
    resetArenaResult();
  }
  rememberFight();
  paintArena();
  paintFightReady();
}

function renderEditor() {
  const box = $("#editor");
  if (!box) return;
  const crops = (state.scanCrops || []).filter((c) => !c.removed);
  if (!crops.length && !state.scanCards.length) {
    box.innerHTML = `<p class="tiny">No cards yet. Scan a photo or load a sample.</p>`;
    return;
  }
  const cropHtml = state.scanCrops.length ? `<div class="crop-grid">${state.scanCrops.map((c, i) => {
    if (c.removed) return "";
    const review = c.needs_review || c.name === "Unknown" ? " review" : "";
    const shown = c.name === "Unknown" ? "" : c.name;
    return `<div class="crop-tile${review}">
      <img src="data:image/jpeg;base64,${c.jpeg_b64}" alt="">
      <input data-crop="${i}" value="${esc(shown)}" placeholder="Card name">
      <div class="tiny">${Math.round(c.confidence || 0)}%${c.needs_review ? " · check" : ""}</div>
      <button class="ghost" data-drop="${i}" type="button">✕</button>
    </div>`;
  }).join("")}</div>` : "";
  box.innerHTML = cropHtml + (cropHtml ? "" : state.scanCards.map((c, i) => `
    <div class="editor-row">
      <div class="grow"><b>${esc(c.name)}</b><div class="tiny">${esc(c.category)} ${esc(c.stage || "")} ${c.hp ? c.hp + " HP" : ""}</div></div>
      <button class="ghost" data-del="${i}">✕</button>
    </div>`).join("")) + `<p class="tiny">${state.scanCards.length} named cards</p>`;
  box.querySelectorAll("[data-del]").forEach((b) => {
    b.onclick = () => { state.scanCards.splice(+b.dataset.del, 1); renderEditor(); };
  });
  box.querySelectorAll("[data-drop]").forEach((b) => {
    b.onclick = () => { state.scanCrops[+b.dataset.drop].removed = true; syncCardsFromCrops(); renderEditor(); };
  });
  box.querySelectorAll("[data-crop]").forEach((input) => {
    input.onchange = () => renameCrop(+input.dataset.crop, input.value.trim());
  });
}

function syncCardsFromCrops() {
  if (!state.scanCrops.length) return;
  state.scanCards = state.scanCrops
    .filter((c) => !c.removed && c.name && c.name !== "Unknown")
    .map((c) => c.card || { name: c.name, category: "Pokemon" });
}

async function renameCrop(index, name) {
  const crop = state.scanCrops[index];
  if (!crop) return;
  if (!name) {
    crop.name = "Unknown";
    crop.card = null;
    crop.needs_review = true;
    syncCardsFromCrops();
    renderEditor();
    return;
  }
  try {
    const card = await api("/api/cards/resolve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name }),
    });
    crop.name = card.name;
    crop.card = card;
    crop.needs_review = false;
    crop.confidence = 100;
    syncCardsFromCrops();
    renderEditor();
    if (crop.jpeg_b64) {
      api("/api/recognize/learn", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: card.name, jpeg_b64: crop.jpeg_b64 }),
      }).catch(() => {});
    }
  } catch (err) {
    toast(err.message, "bad");
  }
}

function bindZoom(root) {
  root.querySelectorAll("[data-zoom]").forEach((img) => {
    img.onclick = () => openLightbox(img.dataset.zoom, img.dataset.zoomName || "");
  });
}

function bindReplace(root) {
  root.querySelectorAll("[data-replace-deck]").forEach((btn) => {
    btn.onclick = (e) => {
      e.stopPropagation();
      startReplace(btn.dataset.replaceDeck, +btn.dataset.replaceIdx);
    };
  });
}

let pickerTarget = null;
let pickerSeq = 0;
let cardSearchTimer = 0;
let searchSeq = 0;

function cardCategory() {
  return $("#cardCatDual")?.getAttribute("aria-pressed") === "true" ? "dual" : "";
}

function dualQueryAlias(q) {
  const text = String(q || "").trim().toLowerCase();
  return text === "双属性" || text === "dual" || text === "dual type" || text === "dual-type";
}

function setCardCategory(category, opts = {}) {
  const dual = category === "dual";
  $("#cardCatAll")?.setAttribute("aria-pressed", dual ? "false" : "true");
  $("#cardCatDual")?.setAttribute("aria-pressed", dual ? "true" : "false");
  const sort = $("#dualSort");
  if (sort) sort.hidden = !dual;
  if (dual && dualQueryAlias($("#addName")?.value || "")) {
    const pad = $("#padQuery");
    const add = $("#addName");
    if (pad) pad.value = "";
    if (add) add.value = "";
  }
  if (opts.search === false) return;
  runCardSearch($("#addName")?.value || "");
}

function searchHitHtml(hits) {
  if (!hits.length) return `<p class="tiny">No matches yet. Keep typing, then tap a card.</p>`;
  const action = pickerTarget?.kind === "replace" ? "Replace" : pickerTarget?.kind === "add" ? "+" : "View";
  return hits.map((h) => {
    const code = h.code || h.local_id || "";
    const types = Array.isArray(h.types) ? h.types.join(" · ") : "";
    const attack = [h.attack_name, h.attack].filter(Boolean).join(" ");
    return `
    <button type="button" class="search-hit" data-card-id="${esc(h.id || "")}" data-card-name="${esc(h.name || "")}">
      ${h.image ? `<img src="${esc(h.image)}" alt="${esc(h.name || "")}">` : ""}
      <span>${esc(h.name || "")}</span>
      ${h.search_category ? `<span class="hit-code">${esc(h.search_category)}</span>` : ""}
      ${types ? `<span class="hit-code">${esc(types)}</span>` : ""}
      ${attack ? `<span class="hit-code">${esc(attack)}</span>` : ""}
      ${code ? `<span class="hit-code">${esc(code)}</span>` : ""}
      ${h.hp ? `<span class="hit-code">${esc(String(h.hp))} HP</span>` : ""}
      <span class="hit-add">${action}</span>
    </button>`;
  }).join("");
}

async function lookupCards(q, scope = "all") {
  const query = (q || "").trim();
  const category = cardCategory() || (dualQueryAlias(query) ? "dual" : "");
  if (!category && query.length < 2) return [];
  const params = new URLSearchParams({
    q: category && dualQueryAlias(query) ? "" : query,
    scope,
  });
  if (category) {
    params.set("category", "dual");
    params.set("sort", $("#dualSort")?.value || "attack");
  }
  return api(`/api/cards/search?${params}`);
}

async function runCardSearch(q) {
  const box = $("#addHits");
  if (!box) return;
  const query = (q || "").trim();
  const category = cardCategory() || (dualQueryAlias(query) ? "dual" : "");
  const seq = ++searchSeq;
  if (!category && query.length < 2) {
    box.hidden = true;
    box.innerHTML = "";
    box.dataset.query = "";
    return;
  }
  box.hidden = false;
  box.innerHTML = `<p class="tiny">${category ? "双属性…" : `Looking up ${esc(query)}…`}</p>`;
  try {
    if (category) {
      if (dualQueryAlias(query)) setCardCategory("dual", { search: false });
      const hits = await lookupCards(category && dualQueryAlias(query) ? "" : query, "local");
      if (seq !== searchSeq) return;
      paintHits(box, hits);
      return;
    }
    const local = await lookupCards(query, "local");
    if (seq !== searchSeq) return;
    paintHits(box, local);
    const all = await lookupCards(query, "all");
    if (seq !== searchSeq) return;
    paintHits(box, all);
  } catch (err) {
    if (seq !== searchSeq) return;
    toast(err.message, "bad");
  }
}

async function resolvePick(hit) {
  const payload = { name: hit.name };
  const id = catalogId(hit);
  if (id) payload.id = id;
  return api("/api/cards/resolve", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

function paintHits(box, hits) {
  if (!box) return;
  box.hidden = false;
  box.dataset.query = ($("#addName")?.value || "").trim();
  box.innerHTML = searchHitHtml(hits);
  box.querySelectorAll("[data-card-name]").forEach((b) => {
    b.onclick = () => applyPickedCard({ id: b.dataset.cardId, name: b.dataset.cardName });
  });
}

function cardCount(d) {
  if (!d) return 0;
  if (Number.isFinite(d.count)) return d.count;
  return (d.cards || []).length;
}

function ruleDeckSize() {
  const fromRules = Number(state.rules?.deck_size);
  if (fromRules) return fromRules;
  return currentRule() === "s30" ? 30 : 60;
}

function setSizeLabel(deck) {
  const count = cardCount(deck);
  const size = ruleDeckSize();
  return count === size ? `${count} cards` : `${count} / ${size} cards`;
}

function ruleSets() {
  return decksMatchingRule(currentRule(), { includeSpare: false });
}

function recalledSet() {
  try {
    return localStorage.getItem(SET_STORE) || "";
  } catch {
    return "";
  }
}

function rememberSet(id) {
  if (!id) return;
  try {
    localStorage.setItem(SET_STORE, id);
  } catch {
    /* private mode */
  }
}

function fillViewSet(preferred) {
  const sel = $("#viewSet");
  if (!sel) return;
  const keep = preferred || sel.value || recalledSet();
  const lists = ruleSets();
  sel.innerHTML = lists.map((d) =>
    `<option value="${esc(d.id)}">${esc(deckOptionLabel(d))}</option>`
  ).join("");
  if (keep && [...sel.options].some((o) => o.value === keep)) sel.value = keep;
  else if (lists[0]) sel.value = lists[0].id;
  rememberSet(sel.value);
  $("#openAddCard")?.toggleAttribute("disabled", !sel.value);
  paintSetRoster();
}

function paintSetRoster() {
  const box = $("#setRoster");
  if (!box) return;
  const q = setRosterQuery.trim().toLowerCase();
  const current = $("#viewSet")?.value;
  let lists = ruleSets().filter((deck) => {
    if (!q) return true;
    return fightDeckHaystack(deck).includes(q);
  });
  const currentDeck = ruleSets().find((deck) => deck.id === current);
  if (currentDeck && !lists.some((deck) => deck.id === current)) lists = [currentDeck, ...lists];
  const button = (deck) => {
    const on = deck.id === current;
    return `<button type="button" role="option" class="${on ? "" : "secondary"}" data-pick-set="${esc(deck.id)}" aria-selected="${on ? "true" : "false"}">${esc(deckOptionLabel(deck))}</button>`;
  };
  const starters = lists.filter((deck) => String(deck.id || "").startsWith("seed-"));
  const household = lists.filter((deck) => !String(deck.id || "").startsWith("seed-"));
  const group = (title, rows) => rows.length ? `<div class="set-roster-group"><span class="tiny">${esc(title)}</span>${rows.map(button).join("")}</div>` : "";
  box.innerHTML = (group("Starter", starters) + group("Household", household)) || `<p class="tiny">No sets match that search.</p>`;
  box.querySelectorAll("[data-pick-set]").forEach((btn) => {
    btn.onclick = () => {
      const sel = $("#viewSet");
      if (!sel) return;
      sel.value = btn.dataset.pickSet;
      rememberSet(sel.value);
      renderDecks();
    };
  });
}

function playableSets() {
  return (state.decks || []).filter((d) => d.kind !== "spare" && !d.archived);
}

function fillAddToSet(preferred) {
  const sel = $("#addToSet");
  if (!sel) return;
  const keep = pickerTarget?.deckId || preferred || sel.value;
  const lists = playableSets();
  sel.innerHTML = `<option value="__new__">New set…</option>`
    + lists.map((d) => `<option value="${esc(d.id)}">${esc(deckOptionLabel(d))}</option>`).join("");
  if (keep && [...sel.options].some((o) => o.value === keep)) sel.value = keep;
  else if (lists[0]) sel.value = lists[0].id;
  else sel.value = "__new__";
  sel.disabled = Boolean(pickerTarget?.deckId);
  syncNewSetWrap();
  if (pickerTarget?.kind !== "detail" && pickerTarget?.deckId && sel.value !== pickerTarget.deckId) closeCardSheet();
}

function syncNewSetWrap() {
  const wrap = $("#newSetWrap");
  if (!wrap) return;
  const locked = Boolean(pickerTarget?.deckId);
  wrap.classList.toggle("hidden", locked || $("#addToSet")?.value !== "__new__");
}

function parkCardsPanel(host) {
  const panel = $("#findPanel");
  if (panel && host && panel.parentElement !== host) host.appendChild(panel);
}

function paintCardPickerChrome() {
  const deck = pickerTarget?.deckId
    ? state.decks.find((d) => d.id === pickerTarget.deckId)
    : null;
  const current = deck && pickerTarget?.kind === "replace"
    ? deck.cards?.[pickerTarget.index]
    : null;
  const replacing = pickerTarget?.kind === "replace";
  const adding = pickerTarget?.kind === "add";
  const detailing = pickerTarget?.kind === "detail";
  $("#findPanel")?.classList.toggle("replacing", replacing);
  $("#cancelReplace")?.classList.toggle("hidden", !replacing);
  $("#cardDetailHost")?.classList.toggle("hidden", !detailing);
  $("#addToSetBar")?.classList.toggle("hidden", !(replacing || adding || (detailing && pickerTarget?.pickingSet)));
  if ($("#addCard")) $("#addCard").textContent = replacing ? "Replace card" : "Add to set";
  if ($("#cardSheetTitle")) {
    $("#cardSheetTitle").textContent = replacing
      ? (current ? `Replace ${current.name}` : "Replace a card")
      : (adding ? `Add to ${deck?.name || "this set"}` : (detailing ? (pickerTarget?.card?.name || "Card") : "Add a card"));
  }
  if ($("#findHint")) {
    if (replacing) {
      $("#findHint").textContent = current
        ? `Replacing ${current.name} in ${deck?.name || "this set"}. Search or scan, then tap a card.`
        : "Search or scan, then tap a card to replace.";
    } else if (adding) {
      $("#findHint").textContent = `Search or scan, then tap + to add a card to ${deck?.name || "this set"}.`;
    } else {
      $("#findHint").textContent = "Search or scan. A photo of several cards starts a new set.";
    }
  }
  syncNewSetWrap();
}

let cardSheetOpener = null;

function openCardPicker(target) {
  pickerTarget = { ...target, seq: ++pickerSeq };
  const seq = pickerTarget.seq;
  if (target?.deckId) fillAddToSet(target.deckId);
  else fillAddToSet($("#addToSet")?.value);
  if (pickerTarget?.seq !== seq) return;
  if ($("#cardSheet")?.classList.contains("hidden")) {
    cardSheetOpener = document.activeElement;
  }
  parkCardsPanel($("#cardSheetHost"));
  $("#cardSheet")?.classList.remove("hidden");
  document.body.classList.add("card-sheet-open");
  $(".app-shell")?.setAttribute("inert", "");
  $("#cubLauncher")?.setAttribute("inert", "");
  paintCardPickerChrome();
  $("#addName")?.focus();
}

function setsHoldingCard(card) {
  const key = cardKey(card);
  const name = foldName(card?.name);
  const seen = [];
  for (const d of state.decks || []) {
    const hits = (d.cards || []).filter((c) => cardKey(c) === key || (name && foldName(c.name) === name));
    if (hits.length) seen.push({ id: d.id, name: d.name, copies: hits.length, count: d.count, rule: (d.rule_presets || []).join("/") });
  }
  return seen;
}

function liveNameTwins(name) {
  return (state.decks || []).filter((d) => !d.archived && d.name === name);
}

function twinKindLabel(deck, twins) {
  const seed = String(deck?.id || "").startsWith("seed-");
  const seedTwins = twins.filter((d) => String(d.id || "").startsWith("seed-"));
  const copyTwins = twins.filter((d) => !String(d.id || "").startsWith("seed-"));
  if (seed && seedTwins.length === 1) return "starter";
  if (!seed && copyTwins.length === 1) return "copy";
  return "";
}

function setHoldLabel(row) {
  const twins = liveNameTwins(row.name);
  if (twins.length <= 1) return row.name;
  const bits = [row.name];
  const kind = twinKindLabel(row, twins);
  if (kind) bits.push(kind);
  if (row.count) bits.push(`${row.count} cards`);
  if (row.rule) bits.push(row.rule);
  if (!kind) {
    const same = twins.filter((d) => d.count === row.count && (d.rule_presets || []).join("/") === (row.rule || ""));
    if (same.length > 1 && row.id) {
      const index = same.findIndex((d) => d.id === row.id) + 1;
      if (index > 0) bits.push(`list ${index}`);
    }
  }
  return bits.join(" · ");
}

function deckDefaultName(deck) {
  const plays = deckStrategies(deck);
  const picked = plays.find((s) => (s.id || s.name) === deck?.default_strategy_id)
    || plays.find((s) => s.default)
    || plays[0];
  return picked?.name || "";
}

function deckOptionLabel(deck) {
  if (!deck) return "";
  const count = cardCount(deck);
  const twins = liveNameTwins(deck.name);
  const plan = deckDefaultName(deck);
  const planBit = plan ? ` · ${plan}` : "";
  const incomplete = count === ruleDeckSize() ? "" : " · incomplete";
  if (twins.length <= 1) return `${deck.name}${planBit} (${count})${incomplete}`;
  const kind = twinKindLabel(deck, twins);
  if (kind) return `${deck.name} · ${kind}${planBit} (${count})${incomplete}`;
  const rule = (deck.rule_presets || []).join("/");
  const same = twins.filter((d) => (d.count || cardCount(d)) === count && (d.rule_presets || []).join("/") === rule);
  const pool = same.length > 1 ? same : twins;
  const index = pool.findIndex((d) => d.id === deck.id) + 1;
  return index > 0 ? `${deck.name} · list ${index}${planBit} (${count})${incomplete}` : `${deck.name}${planBit} (${count})${incomplete}`;
}

function ownedCardEntries() {
  const map = new Map();
  for (const d of state.decks || []) {
    for (const c of d.cards || []) {
      if (!c?.name) continue;
      const key = cardKey(c);
      let rec = map.get(key);
      if (!rec) {
        rec = { key, card: c, sets: [], copies: 0 };
        map.set(key, rec);
      }
      rec.copies += 1;
      if (!rec.sets.some((s) => s.id === d.id)) rec.sets.push({ id: d.id, name: d.name });
    }
  }
  return [...map.values()].sort((a, b) => String(a.card.name || "").localeCompare(String(b.card.name || "")));
}

function renderCollection() {
  const host = $("#ownedGrid");
  if (!host) return;
  const q = ownedCardQuery.trim().toLowerCase();
  const entries = ownedCardEntries().filter((e) => !q || String(e.card?.name || "").toLowerCase().includes(q) || e.sets.some((s) => String(s.name || "").toLowerCase().includes(q)));
  if (!ownedCardEntries().length) {
    host.innerHTML = `<div class="panel"><p class="tiny">No cards in your sets yet. Search or scan, tap a card, then Add to set.</p></div>`;
    return;
  }
  if (!entries.length) {
    host.innerHTML = `<div class="panel"><p class="tiny">No owned cards match that search.</p></div>`;
    return;
  }
  host.innerHTML = entries.map((e) => cardTile(e.card, {
    openDetail: true,
    setsNote: e.sets.length === 1 ? `In ${e.sets[0].name}` : `In ${e.sets.length} sets`,
  })).join("");
  host.querySelectorAll("[data-open-card]").forEach((el) => {
    const rec = entries.find((e) => e.key === el.dataset.openCard);
    const open = () => openCardDetail(rec?.card || { id: el.dataset.cardId, name: el.dataset.cardName });
    el.onclick = open;
    el.onkeydown = (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        open();
      }
    };
  });
}

function combosUsingCard(card) {
  const folded = foldName(card?.name);
  if (!folded) return [];
  const hits = [];
  const seen = new Set();
  for (const deck of state.decks || []) {
    for (const strategy of deckStrategies(deck)) {
      for (const combo of strategy.combos || []) {
        const named = [...(combo.cards || []), ...(combo.missing || [])];
        if (!named.some((name) => foldName(name) === folded)) continue;
        const key = `${deck.id}|${strategy.id || strategy.name}|${combo.id || combo.title}`;
        if (seen.has(key)) continue;
        seen.add(key);
        hits.push({
          deckId: deck.id,
          strategyId: strategy.id || strategy.name,
          deck: setHoldLabel({
            id: deck.id,
            name: deck.name,
            count: deck.count,
            rule: (deck.rule_presets || []).join("/"),
          }),
          strategy: strategy.name,
          combo: combo.title || combo.id || "Combo",
        });
      }
    }
  }
  return hits;
}

function paintCardDetail(card) {
  const host = $("#cardDetailHost");
  if (!host || !card) return;
  const sets = setsHoldingCard(card);
  const combos = combosUsingCard(card);
  const hp = card.hp ? `${card.hp} HP` : "";
  const types = Array.isArray(card.types) && card.types.length ? card.types.join(" · ") : typeOf(card);
  const dual = Array.isArray(card.types) && card.types.length >= 2 ? "双属性" : "";
  const attacks = (card.attacks || []).map((attack) => {
    const cost = Array.isArray(attack.cost) ? attack.cost.join(" ") : (attack.cost || "");
    const damage = attack.printed_damage || (attack.damage ? String(attack.damage) : "");
    const text = attack.text ? `<br>${esc(attack.text)}` : "";
    return `<p class="tiny"><b>${esc(attack.name || "Attack")}</b> ${esc(cost)} ${esc(damage)}${text}</p>`;
  }).join("");
  host.innerHTML = `
    <div class="card-detail">
      ${card.image ? `<img src="${esc(card.image)}" alt="${esc(card.name || "")}">` : ""}
      <div>
        <b>${esc(card.name || "")}</b>
        <p class="tiny">${esc(dual)} ${esc(card.category || "")} ${esc(card.stage || "")} ${esc(hp)} ${esc(types)}</p>
        ${card.text ? `<p class="tiny">${esc(card.text)}</p>` : ""}
        ${attacks}
        ${sets.length
          ? `<p class="tiny">In these sets</p><ul class="set-list">${sets.map((s) => `<li>${esc(setHoldLabel(s))}${s.copies > 1 ? ` ×${s.copies}` : ""}</li>`).join("")}</ul>`
          : `<p class="tiny">Not in a set yet.</p>`}
        ${combos.length
          ? `<p class="tiny">In these combos</p><ul class="set-list">${combos.map((row) => `<li><button type="button" class="combo-link" data-open-set="${esc(row.deckId)}" data-open-plan="${esc(row.strategyId || "")}">${esc(row.combo)} · ${esc(row.strategy)} · ${esc(row.deck)}</button></li>`).join("")}</ul>`
          : ""}
        <button id="openAddToSet" type="button">Add to set</button>
      </div>
    </div>`;
  $("#openAddToSet")?.addEventListener("click", () => {
    if (pickerTarget) pickerTarget.pickingSet = true;
    fillAddToSet();
    paintCardPickerChrome();
    $("#addToSet")?.focus();
  });
  host.querySelectorAll("[data-open-set]").forEach((btn) => {
    btn.onclick = () => openSetPlan(btn.dataset.openSet, btn.dataset.openPlan);
  });
}

function openSetPlan(deckId, strategyId) {
  if (!deckId) return;
  const deck = (state.decks || []).find((d) => d.id === deckId);
  if (!deck) {
    toast("That set is not available.", "bad");
    return;
  }
  if (deck.archived) {
    toast("Archived sets stay out of fights.", "bad");
    return;
  }
  if (!ruleSets().some((row) => row.id === deckId)) {
    toast("That set is not in the current rule.", "bad");
    return;
  }
  closeCardSheet();
  show("decks");
  fillViewSet(deckId);
  if (strategyId) setPlanPick[deckId] = strategyId;
  renderDecks();
  $("#setPlanPanel")?.scrollIntoView({ block: "start", behavior: REDUCE ? "auto" : "smooth" });
}

function isLocalDetailCard(card) {
  return Boolean(
    card
    && card.name
    && (card.category || card.hp || (Array.isArray(card.attacks) && card.attacks.length)),
  );
}

function findOwnedCard(hit) {
  const id = catalogId(hit);
  const name = foldName(hit?.name);
  for (const d of state.decks || []) {
    for (const c of d.cards || []) {
      if (id && catalogId(c) === id) return c;
      if (!id && name && foldName(c.name) === name) return c;
    }
  }
  return null;
}

async function openCardDetail(hit) {
  if (!hit?.name) return;
  if ($("#cardSheet")?.classList.contains("hidden")) {
    cardSheetOpener = document.activeElement;
  }
  const seq = ++pickerSeq;
  pickerTarget = { kind: "detail", seq, pickingSet: false, card: hit };
  parkCardsPanel($("#cardsHost"));
  $("#cardSheet")?.classList.remove("hidden");
  document.body.classList.add("card-sheet-open");
  const local = isLocalDetailCard(hit) ? hit : findOwnedCard(hit);
  if (local && isLocalDetailCard(local)) {
    pickerTarget.card = local;
    paintCardDetail(local);
    paintCardPickerChrome();
    $(".app-shell")?.setAttribute("inert", "");
    $("#cubLauncher")?.setAttribute("inert", "");
    $("#openAddToSet")?.focus();
    return;
  }
  if ($("#cardDetailHost")) $("#cardDetailHost").innerHTML = `<p class="tiny">Loading ${esc(hit.name)}…</p>`;
  paintCardPickerChrome();
  $(".app-shell")?.setAttribute("inert", "");
  $("#cubLauncher")?.setAttribute("inert", "");
  $("#closeCardSheet")?.focus();
  try {
    const card = await resolvePick(hit);
    if (pickerTarget?.kind !== "detail" || pickerTarget?.seq !== seq) return;
    pickerTarget.card = card;
    paintCardDetail(card);
    paintCardPickerChrome();
    $("#openAddToSet")?.focus();
  } catch (err) {
    if (pickerTarget?.seq === seq) {
      toast(err.message, "bad");
      if ($("#cardDetailHost")) $("#cardDetailHost").innerHTML = `<p class="tiny">Could not load that card.</p>`;
    }
  }
}

function closeCardSheet() {
  const sheet = $("#cardSheet");
  const wasOpen = Boolean(sheet && !sheet.classList.contains("hidden"));
  const focusInSheet = Boolean(sheet && document.activeElement && sheet.contains(document.activeElement));
  pickerTarget = null;
  $("#cardSheet")?.classList.add("hidden");
  document.body.classList.remove("card-sheet-open");
  $(".app-shell")?.removeAttribute("inert");
  $("#cubLauncher")?.removeAttribute("inert");
  const sel = $("#addToSet");
  if (sel) sel.disabled = false;
  const openerKey = cardSheetOpener?.dataset?.openCard || "";
  const openerEl = cardSheetOpener;
  parkCardsPanel($("#cardsHost"));
  $("#cardDetailHost")?.classList.add("hidden");
  if ($("#cardDetailHost")) $("#cardDetailHost").innerHTML = "";
  $("#addToSetBar")?.classList.add("hidden");
  paintCardPickerChrome();
  renderCollection();
  if (wasOpen && focusInSheet) {
    const tile = openerKey ? document.querySelector(`[data-open-card="${CSS.escape(openerKey)}"]`) : null;
    if (tile && typeof tile.focus === "function") tile.focus();
    else if (openerEl && document.contains(openerEl) && typeof openerEl.focus === "function") openerEl.focus();
  }
  cardSheetOpener = null;
  return wasOpen;
}

function startReplace(deckId, index) {
  fillViewSet(deckId);
  openCardPicker({ kind: "replace", deckId, index });
}

function startAddCard(deckId) {
  if (!deckId) {
    toast("Pick a set first.", "bad");
    return;
  }
  fillViewSet(deckId);
  openCardPicker({ kind: "add", deckId });
}

async function takeCard(card, session = pickerTarget) {
  const seq = session?.seq;
  if (session?.kind === "replace") {
    await replaceDeckCard(session.deckId, session.index, card);
    if (pickerTarget?.seq === seq) closeCardSheet();
    toast(`Replaced with ${card.name}`);
    return;
  }
  await addCardsToSet([card], session);
  if (session?.kind !== "detail" && session && pickerTarget?.seq === seq) closeCardSheet();
}

async function addCardsToSet(cards, session = pickerTarget, opts = {}) {
  const named = (cards || []).filter((c) => c && c.name && c.name !== "Unknown");
  if (!named.length) throw new Error("No named cards to add");
  if (session?.kind === "replace") {
    await takeCard(named[0], session);
    return;
  }
  const sel = opts.forceNew ? "__new__" : $("#addToSet")?.value;
  if (!sel || sel === "__new__") {
    const fallback = named.length > 1 ? "Scanned set" : "New set";
    const name = ($("#newSetName")?.value || fallback).trim() || fallback;
    const saved = await api("/api/decks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, cards: named, source: named.length > 1 ? "scan" : "search", rule_presets: [currentRule()] }),
    });
    state.decks = await api("/api/decks");
    fillAddToSet(saved.id);
    fillViewSet(saved.id);
    renderDecks();
    renderCollection();
    if (session?.kind === "detail") {
      session.pickingSet = false;
      paintCardDetail(named[0]);
      paintCardPickerChrome();
    }
    toast(`Started ${saved.name} with ${named.length === 1 ? named[0].name : named.length + " cards"}`);
    return;
  }
  const deck = state.decks.find((d) => d.id === sel);
  if (!deck) throw new Error("Pick a set first");
  const next = (deck.cards || []).concat(named);
  const saved = await api(`/api/decks/${encodeURIComponent(deck.id)}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: deck.name, cards: next, source: deck.source }),
  });
  const i = state.decks.findIndex((d) => d.id === deck.id);
  if (i >= 0) state.decks[i] = saved;
  fillAddToSet(saved.id);
  fillViewSet(saved.id);
  renderDecks();
  renderCollection();
  fillFight();
  if (session?.kind === "detail") {
    session.pickingSet = false;
    paintCardDetail(named[0]);
    paintCardPickerChrome();
  }
  toast(`Added ${named.length === 1 ? named[0].name : named.length + " cards"} to ${saved.name}`);
}

function foldName(s) {
  return String(s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
}

function selectedSearchHit() {
  const typed = $("#addName")?.value.trim() || "";
  const bound = foldName($("#addHits")?.dataset.query || "");
  const rows = $$("#addHits [data-card-name]").map((b) => ({
    id: b.dataset.cardId || "",
    name: b.dataset.cardName || "",
  })).filter((h) => h.name);
  const folded = foldName(typed);
  const live = Boolean(folded && bound === folded);
  if (live) {
    const exact = rows.find((h) => foldName(h.name) === folded);
    if (exact) return exact;
    if (rows[0]) return rows[0];
  }
  if (typed) return { name: typed };
  return null;
}

let addBusy = false;
async function applyPickedCard(hit) {
  if (!hit || !hit.name || addBusy) return;
  if (!pickerTarget || pickerTarget.kind === "detail") {
    await openCardDetail(hit);
    return;
  }
  const session = pickerTarget;
  addBusy = true;
  $("#addCard")?.setAttribute("disabled", "true");
  try {
    await takeCard(await resolvePick(hit), session);
  } catch (err) {
    toast(err.message, "bad");
  } finally {
    addBusy = false;
    $("#addCard")?.removeAttribute("disabled");
  }
}

async function replaceDeckCard(deckId, index, card) {
  const deck = state.decks.find((d) => d.id === deckId);
  if (!deck || !deck.cards || index < 0 || index >= deck.cards.length) {
    throw new Error("Card not found in that set");
  }
  const cards = deck.cards.slice();
  cards[index] = card;
  const saved = await api(`/api/decks/${encodeURIComponent(deckId)}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: deck.name, cards, source: deck.source }),
  });
  const i = state.decks.findIndex((d) => d.id === deckId);
  if (i >= 0) state.decks[i] = saved;
  renderDecks();
  renderCollection();
}

function selectedSet() {
  const id = $("#viewSet")?.value;
  if (!id) return null;
  return (state.decks || []).find((d) => d.id === id) || null;
}

function categorySortRank(card) {
  const cat = String(card?.category || "").toLowerCase();
  if (cat === "pokemon") return 0;
  if (cat === "trainer") return 1;
  if (cat === "energy") return 2;
  return 3;
}

function stageSortRank(card) {
  const cat = String(card?.category || "").toLowerCase();
  const stage = String(card?.stage || "").toLowerCase().replace(/[\s_-]+/g, "");
  if (cat === "energy") {
    if (!stage || stage === "basic") return 0;
    if (stage === "special") return 1;
    return 2;
  }
  if (cat !== "pokemon") return 0;
  if (!stage || stage === "basic" || stage === "baby") return 0;
  if (stage === "stage1") return 1;
  if (stage === "stage2") return 2;
  return 3;
}

const SET_CARD_COLLATOR = new Intl.Collator("en", { sensitivity: "base" });

function sortedSetCards(cards) {
  return (cards || []).map((card, index) => ({ card, index })).sort((a, b) => {
    const cat = categorySortRank(a.card) - categorySortRank(b.card);
    if (cat) return cat;
    const stage = stageSortRank(a.card) - stageSortRank(b.card);
    if (stage) return stage;
    const name = SET_CARD_COLLATOR.compare(String(a.card?.name || ""), String(b.card?.name || ""));
    if (name) return name;
    return a.index - b.index;
  });
}

function renderArchive() {
  const box = $("#archiveList");
  if (!box) return;
  const archived = (state.decks || []).filter((d) => d.archived);
  if (!archived.length) {
    box.innerHTML = "";
    return;
  }
  const rows = archived.map((d) => {
    const names = (Array.isArray(d.rule_presets) ? d.rule_presets : [])
      .map((k) => rulePresetLabel(k))
      .filter(Boolean)
      .join(" · ");
    return `<div class="tiny">${esc(d.name)} · ${cardCount(d)} cards${names ? ` · ${esc(names)}` : ""}</div>`;
  }).join("");
  box.innerHTML = `<details class="panel" id="archivePanel"><summary>Archived · ${archived.length}</summary><p class="tiny">Archived sets stay out of fights.</p>${rows}</details>`;
}

const FATE_ECOLOGIES = [
  "early_equal_hands",
  "main_line",
  "secondary_closers",
  "energy_budget",
  "control",
  "prize_race",
  "consistency",
];
const fateState = { deckId: null, search: null, load: 0 };

function fateNum(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return "";
  return esc(String(Math.round(n * 10000) / 10000));
}

function fatePct(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return "";
  return esc(`${(n * 100).toFixed(1)}%`);
}

function dataTable(headers, rows) {
  const head = headers.map((cell) => `<th>${esc(cell)}</th>`).join("");
  const body = (rows || []).map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("");
  if (!body) return `<p class="tiny">Nothing to show yet.</p>`;
  return `<div class="data-table-wrap"><table class="data-table"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function fateDeckOptions(currentId) {
  return decksMatchingRule(currentRule(), { includeSpare: false })
    .filter((deck) => deck.id !== currentId)
    .map((deck) => `<option value="${esc(deck.id)}">${esc(deckOptionLabel(deck))}</option>`)
    .join("");
}

function fateWeightFields() {
  return `<div class="fate-weights">${FATE_ECOLOGIES.map((name) => `
    <label>${esc(name)}<input type="number" step="0.01" data-fate-weight="${esc(name)}" /></label>
  `).join("")}</div>`;
}

function fatePanelHtml(deck) {
  return `
    <details class="panel" id="fatePanel" data-deck-id="${esc(deck.id)}">
      <summary>Fate</summary>
      <p class="tiny">${esc(deck.name)}. Copy ceilings, links, quality, a fast swap estimate, a comparison, and one bounded search.</p>
      <h3 id="fateCeilings">Ceilings</h3>
      <div id="fateCeilingsBody"><p class="tiny">Loading ceilings…</p></div>
      <h3 id="fateLinks">Links</h3>
      <div id="fateLinksBody"><p class="tiny">Loading links…</p></div>
      <h3 id="fateQuality">Quality</h3>
      <div id="fateQualityBody"><p class="tiny">Loading quality…</p></div>
      <h3 id="fateSwaps">Swap table</h3>
      <p class="tiny">fast estimate, not a win rate</p>
      <div class="row">
        <div class="grow"><label for="fateAdd">Add</label><input id="fateAdd" placeholder="Mega Clefable ex" /></div>
        <button type="button" id="fateRank" class="secondary">Rank cuts</button>
        <button type="button" id="fateSaveWeights" class="secondary">Save weights and rank</button>
      </div>
      ${fateWeightFields()}
      <div id="fateSwapsBody"></div>
      <h3 id="fateCompare">Compare</h3>
      <p class="tiny">luck given this fate</p>
      <div class="row">
        <div class="grow"><label for="fateOther">Other set</label><select id="fateOther">${fateDeckOptions(deck.id)}</select></div>
        <div><label for="fateGames">Games</label><input id="fateGames" type="number" min="1" value="20" /></div>
        <button type="button" id="fateCompareRun" class="secondary">Compare</button>
      </div>
      <div id="fateCompareBody"></div>
      <h3 id="fateSearch">Search</h3>
      <p class="tiny">relative improvement, not the best deck. The win rate column is luck given this fate.</p>
      <div class="row">
        <div class="grow"><label for="fatePool">Add only these names</label><input id="fatePool" placeholder="Boss's Orders" /></div>
        <div class="grow"><label for="fateLocks">Do not cut</label><input id="fateLocks" placeholder="Clefairy" /></div>
      </div>
      <div class="row">
        <div><label for="fateMax">Max candidates</label><input id="fateMax" type="number" min="1" max="24" value="8" /></div>
        <div><label for="fateTop">Keep</label><input id="fateTop" type="number" min="1" max="3" value="1" /></div>
        <div><label for="fateSearchGames">Games each</label><input id="fateSearchGames" type="number" min="1" max="12" value="2" /></div>
        <button type="button" id="fateSearchRun" class="secondary">Search one swap</button>
      </div>
      <div id="fateSearchBody"></div>
    </details>`;
}

function fillFateWeights(weights) {
  const ecos = (weights && weights.ecologies) || {};
  document.querySelectorAll("[data-fate-weight]").forEach((input) => {
    if (ecos[input.dataset.fateWeight] !== undefined) input.value = ecos[input.dataset.fateWeight];
  });
}

function readFateWeights() {
  const ecologies = {};
  document.querySelectorAll("[data-fate-weight]").forEach((input) => {
    if (input.value !== "") ecologies[input.dataset.fateWeight] = Number(input.value);
  });
  return { ecologies };
}

function renderCeilings(report) {
  const host = $("#fateCeilingsBody");
  if (!host) return;
  const rows = (report.names || []).map((row) => [
    esc(row.name),
    fateNum(row.copies),
    row.copy_cap == null ? "—" : fateNum(row.copy_cap),
    fatePct(row.p_opening),
    fatePct(row.p_seen),
  ]);
  host.innerHTML = `<p class="tiny">Opening hand ${esc(report.opening_hand)}. Effective seen cards ${esc(report.effective_seen)}. Deck ${esc(report.deck_size)}.</p>`
    + dataTable(["Card", "Copies", "Cap", "P in opening hand", "P at seen cards"], rows);
}

function renderLinks(report) {
  const host = $("#fateLinksBody");
  if (!host) return;
  const names = {};
  (report.nodes || []).forEach((node) => { names[node.id] = node.name; });
  const rows = (report.edges || []).map((edge) => [
    esc(names[edge.src] || edge.src),
    esc(names[edge.dst] || edge.dst),
    esc(edge.kind),
    esc(edge.source || ""),
  ]);
  host.innerHTML = dataTable(["From", "To", "Link", "Printed text"], rows);
}

function renderQuality(report) {
  const host = $("#fateQualityBody");
  if (!host) return;
  const rows = (report.nodes || [])
    .filter((row) => String(row.category || "").toLowerCase() === "pokemon")
    .map((row) => [
      esc(row.name),
      fateNum(row.copies),
      esc(row.lead_attack || ""),
      fateNum(row.lead_damage),
      fateNum(row.energy_lead),
      fateNum(row.dpe_lead),
      row.isolated ? "yes" : "no",
      esc((row.searchers || []).join(", ")),
    ]);
  host.innerHTML = dataTable(
    ["Pokémon", "Copies", "Lead attack", "Damage", "Energy", "Damage per energy", "Isolated", "Linked from"],
    rows,
  );
}

function renderSwaps(report) {
  const host = $("#fateSwapsBody");
  if (!host) return;
  fillFateWeights(report.weights);
  const ecos = Object.keys((report.rows && report.rows[0] && report.rows[0].ecologies) || {});
  const headers = ["Rank", "Cut", "Copies", "Score"].concat(ecos);
  const rows = (report.rows || []).map((row) => [
    fateNum(row.rank),
    esc(row.cut),
    fateNum(row.copies),
    fateNum(row.delta_s),
    ...ecos.map((name) => fateNum(row.ecologies[name])),
  ]);
  const weightText = FATE_ECOLOGIES
    .filter((name) => report.weights && report.weights.ecologies && report.weights.ecologies[name] !== undefined)
    .map((name) => `${name} ${report.weights.ecologies[name]}`)
    .join(" · ");
  host.innerHTML = `<p class="tiny">${esc(report.label || "fast estimate, not a win rate")}. Add ${esc(report.add)}. Weights: ${esc(weightText)}</p>`
    + dataTable(headers, rows);
}

function renderCompare(report, nameA, nameB) {
  const host = $("#fateCompareBody");
  if (!host) return;
  const rows = [
    [esc(nameA), fateNum(report.a.mean), fateNum(report.a.variance), fateNum(report.a.brick_rate), fateNum(report.a.chain_break_rate), esc(report.a.sim_id)],
    [esc(nameB), fateNum(report.b.mean), fateNum(report.b.variance), fateNum(report.b.brick_rate), fateNum(report.b.chain_break_rate), esc(report.b.sim_id)],
  ];
  host.innerHTML = `<p class="tiny">luck given this fate. ${esc(report.reason || "")}</p>`
    + dataTable(["Set", report.output || "mean", "Variance", "Brick", "Broken chain", "Simulation"], rows);
}

function renderSearch(report) {
  const host = $("#fateSearchBody");
  if (!host) return;
  fateState.search = report;
  const survivors = (report.survivors || []).map((row, index) => [
    fateNum(row.rank),
    esc(row.cut),
    esc(row.add),
    fateNum(row.delta_s),
    fateNum(row.win_rate),
    esc(row.reason || ""),
    `<button type="button" class="quiet" data-fate-accept="${index}">Save as new set</button>`,
  ]);
  const pruned = (report.pruned || []).map((row) => [esc(row.cut), esc(row.add), fateNum(row.delta_s)]);
  host.innerHTML = `<p class="tiny">${esc(report.label || "relative improvement, not the best deck")}. Win rate is luck given this fate.</p>`
    + dataTable(["Rank", "Cut", "Add", "Score", "Win rate", "Reason", ""], survivors)
    + `<h4>Pruned</h4>`
    + dataTable(["Cut", "Add", "Score"], pruned);
  host.querySelectorAll("[data-fate-accept]").forEach((button) => {
    button.onclick = () => acceptFateSuggestion(Number(button.dataset.fateAccept));
  });
}

function cardNamed(name, preferDeckId) {
  const decks = state.decks || [];
  const ordered = [];
  const current = decks.find((deck) => deck.id === preferDeckId);
  if (current) ordered.push(current);
  for (const deck of decks) {
    if (deck === current || deck.archived || deck.kind === "spare") continue;
    ordered.push(deck);
  }
  for (const deck of ordered) {
    for (const card of deck.cards || []) {
      if (card.name === name) return card;
    }
  }
  return null;
}

async function acceptFateSuggestion(index) {
  const deck = (state.decks || []).find((item) => item.id === fateState.deckId);
  const row = fateState.search && fateState.search.survivors && fateState.search.survivors[index];
  if (!deck || !row) return;
  const added = cardNamed(row.add, deck.id);
  if (!added) {
    toast(`${row.add} is not in a set you own.`, "bad");
    return;
  }
  const cards = (deck.cards || []).map((card) => JSON.parse(JSON.stringify(card)));
  const cutAt = cards.findIndex((card) => card.name === row.cut);
  if (cutAt < 0) {
    toast(`${row.cut} is not in this set.`, "bad");
    return;
  }
  cards.splice(cutAt, 1);
  cards.push(JSON.parse(JSON.stringify(added)));
  try {
    const saved = await api("/api/decks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: `${deck.name} · cut ${row.cut}`,
        cards,
        rule_presets: deckRulePresets(deck),
      }),
    });
    state.decks = await api("/api/decks");
    let copied = state.decks.find((d) => d.id === saved.id) || saved;
    let carried = true;
    try {
      copied = (await carrySetPlan(deck, copied)) || copied;
    } catch (err) {
      carried = false;
      toast(err.message, "bad");
    }
    fillAddToSet(copied.id);
    fillViewSet(copied.id);
    fillFight();
    renderDecks();
    renderCollection();
    if (carried) toast(`Saved ${saved.name}`);
    else toast(`Saved ${saved.name}, but the plan did not carry.`, "bad");
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function loadFateReadout(deckId) {
  const token = ++fateState.load;
  fateState.deckId = deckId;
  try {
    const [ceilings, kg, metrics] = await Promise.all([
      api(`/api/decks/${encodeURIComponent(deckId)}/fate/ceilings`),
      api(`/api/decks/${encodeURIComponent(deckId)}/fate/kg`),
      api(`/api/decks/${encodeURIComponent(deckId)}/fate/metrics`),
    ]);
    if (token !== fateState.load || $("#fatePanel")?.dataset.deckId !== deckId) return;
    renderCeilings(ceilings);
    renderLinks(kg);
    renderQuality(metrics);
  } catch (err) {
    if (token !== fateState.load) return;
    const message = `<p class="tiny">${esc(err.message)}</p>`;
    for (const id of ["fateCeilingsBody", "fateLinksBody", "fateQualityBody"]) {
      const host = document.getElementById(id);
      if (host) host.innerHTML = message;
    }
  }
}

function fateStill(deckId) {
  return $("#fatePanel")?.dataset.deckId === deckId;
}

function bindFate(deck) {
  if (fateState.deckId !== deck.id) fateState.search = null;
  $("#fateRank").onclick = () => rankFate(deck, false);
  $("#fateSaveWeights").onclick = () => rankFate(deck, true);
  $("#fateCompareRun").onclick = () => compareFate(deck);
  $("#fateSearchRun").onclick = () => searchFate(deck);
  const panel = $("#fatePanel");
  panel?.addEventListener("toggle", () => {
    if (panel.open && panel.dataset.loaded !== deck.id) {
      panel.dataset.loaded = deck.id;
      loadFateReadout(deck.id);
    }
  });
}

async function rankFate(deck, save) {
  const add = $("#fateAdd").value.trim();
  if (!add) return toast("Name the card to add.", "bad");
  const weights = readFateWeights();
  const hasWeights = Object.keys(weights.ecologies).length > 0;
  if (save && !hasWeights) return toast("Enter weights before saving.", "bad");
  const body = { add };
  if (hasWeights) body.weights = weights;
  if (save) body.save = true;
  const deckId = deck.id;
  $("#fateSwapsBody").innerHTML = `<p class="tiny">Ranking cuts for ${esc(add)}…</p>`;
  try {
    const report = await api(`/api/decks/${encodeURIComponent(deckId)}/fate/swaps`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!fateStill(deckId)) return;
    renderSwaps(report);
  } catch (err) {
    if (!fateStill(deckId)) return;
    $("#fateSwapsBody").innerHTML = `<p class="tiny">${esc(err.message)}</p>`;
  }
}

async function compareFate(deck) {
  const other = $("#fateOther").value;
  if (!other) return toast("Pick another set.", "bad");
  const otherDeck = (state.decks || []).find((item) => item.id === other);
  const deckId = deck.id;
  $("#fateCompareBody").innerHTML = `<p class="tiny">Comparing…</p>`;
  try {
    const report = await api("/api/fate/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        deck_a_id: deckId,
        deck_b_id: other,
        games: Number($("#fateGames").value) || 20,
      }),
    });
    if (!fateStill(deckId)) return;
    renderCompare(report, deck.name, otherDeck ? otherDeck.name : other);
  } catch (err) {
    if (!fateStill(deckId)) return;
    $("#fateCompareBody").innerHTML = `<p class="tiny">${esc(err.message)}</p>`;
  }
}

function splitNames(value) {
  return String(value || "").split(",").map((name) => name.trim()).filter(Boolean);
}

async function searchFate(deck) {
  const body = {
    budget: {
      max_candidates: Number($("#fateMax").value) || 8,
      top_k: Number($("#fateTop").value) || 1,
      games_per_candidate: Number($("#fateSearchGames").value) || 2,
      depth: 1,
    },
    seed: 7,
  };
  const pool = splitNames($("#fatePool").value);
  const locks = splitNames($("#fateLocks").value);
  if (pool.length) body.pool = pool;
  if (locks.length) body.locks = locks;
  const deckId = deck.id;
  $("#fateSearchBody").innerHTML = `<p class="tiny">Searching one swap…</p>`;
  try {
    const report = await api(`/api/decks/${encodeURIComponent(deckId)}/fate/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!fateStill(deckId)) return;
    renderSearch(report);
  } catch (err) {
    if (!fateStill(deckId)) return;
    $("#fateSearchBody").innerHTML = `<p class="tiny">${esc(err.message)}</p>`;
  }
}

function setCardCategory(card) {
  if (card?.category === "Energy") return "Energy";
  if (card?.category === "Trainer") return "Trainer";
  return "Pokémon";
}

function setCardsHtml(deck) {
  const q = setCardQuery.trim().toLowerCase();
  const comboNames = new Set();
  if (q) {
    for (const strategy of deckStrategies(deck)) {
      for (const combo of strategy.combos || []) {
        const blob = `${combo.title || ""} ${(combo.cards || []).join(" ")} ${(combo.missing || []).join(" ")}`.toLowerCase();
        if (!blob.includes(q)) continue;
        for (const name of combo.cards || []) comboNames.add(foldName(name));
      }
    }
  }
  const rows = sortedSetCards(deck.cards).filter(({ card }) => {
    if (!q) return true;
    if (String(card?.name || "").toLowerCase().includes(q)) return true;
    return comboNames.has(foldName(card?.name));
  });
  const groups = ["Pokémon", "Trainer", "Energy"].map((title) => [title, rows.filter((row) => setCardCategory(row.card) === title)]);
  const html = groups.filter(([, group]) => group.length).map(([title, group]) => `
    <h3 class="set-group">${esc(title)} · ${group.length}</h3>
    <div class="grid">${group.map(({ card, index }) => cardTile(card, { deckId: deck.id, index })).join("")}</div>
  `).join("");
  return html || `<p class="tiny">No cards match that search.</p>`;
}

function addMissingComboCard(deck, name) {
  if (!deck || !name) return;
  startAddCard(deck.id);
  const input = $("#addName");
  if (input) input.value = name;
  runCardSearch(name);
}

function jumpToSetCard(deck, name) {
  if (!deck || !name) return;
  if (!comboCopyCount(deck, name)) {
    addMissingComboCard(deck, name);
    return;
  }
  setCardQuery = name;
  const input = $("#setCardSearch");
  if (input) input.value = name;
  paintSetCards(deck);
  const tile = [...document.querySelectorAll("#setCardGrid .card-tile")].find((el) => foldName(el.querySelector(".meta b")?.textContent) === foldName(name));
  tile?.classList.add("card-jump");
  (tile || $("#setCardGrid"))?.scrollIntoView({ behavior: REDUCE ? "auto" : "smooth", block: "center" });
}

function paintSetCards(deck) {
  const box = $("#setCardGrid");
  if (!box || !deck) return;
  box.innerHTML = setCardsHtml(deck);
  bindZoom(box);
  bindReplace(box);
}

function renderDecks() {
  const d = selectedSet();
  const box = $("#deckList");
  if (!box) return;
  if (!d) {
    box.innerHTML = `<div class="panel"><p class="tiny">No set for this rule yet. Open Cards and start a new set, or tap Add a card after you have one.</p></div>`;
    return;
  }
  const have = deckRulePresets(d);
  const ruleNames = have.map((k) => rulePresetLabel(k)).join(" · ");
  const planName = deckDefaultName(d);
  const counts = { Pokémon: 0, Trainer: 0, Energy: 0 };
  for (const card of d.cards || []) counts[setCardCategory(card)] += 1;
  const mixLine = `Pokémon ${counts.Pokémon} · Trainer ${counts.Trainer} · Energy ${counts.Energy}`;
  const role = String(d.id || "").startsWith("seed-") ? "starter" : (d.kind === "spare" ? "leftover pile" : "household");
  const size = ruleDeckSize();
  const shortNote = cardCount(d) === size ? "" : `<p class="tiny plan-missing">This list has ${cardCount(d)} / ${size} cards. Add cards before Fight.</p>`;
  if (d.id !== lastSetCardsId) {
    setCardQuery = "";
    lastSetCardsId = d.id;
  }
  box.innerHTML = `
    <div class="panel">
      <div class="list-item">
        <div>
          <b>${esc(d.name)}</b>
          <div class="tiny">${esc(setSizeLabel(d))} · ${esc(mixLine)} · ${esc(ruleNames)} · ${esc(role)}${planName ? ` · Fight default ${esc(planName)}` : ""}</div>
          ${shortNote}
          ${ruleToggleHtml(d)}
          <div class="type-mix" style="justify-content:flex-start;margin-top:6px">${mixHtml(d.cards)}</div>
          <div class="row set-manage">
            <div class="grow"><label for="setNameEdit">Set name</label><input id="setNameEdit" value="${esc(d.name)}" /></div>
            <button type="button" id="renameSet" class="secondary">Rename</button>
            <button type="button" id="copySet" class="secondary">Copy this set</button>
          </div>
        </div>
        ${String(d.id || "").startsWith("seed-") ? "" : `<button class="danger" type="button" data-delete-set="${esc(d.id)}">Delete set</button>`}
      </div>
    </div>
    ${setPlanHtml(d)}
    <div class="panel">
      <label for="setCardSearch">Find a card in this set</label>
      <input id="setCardSearch" value="${esc(setCardQuery)}" placeholder="Clefairy, Nest Ball, Water Energy…" autocomplete="off" />
      <div id="setCardGrid">${setCardsHtml(d)}</div>
    </div>
    ${fatePanelHtml(d)}`;
  bindZoom(box);
  bindReplace(box);
  bindSetPlan(d);
  bindFate(d);
  $("#setCardSearch")?.addEventListener("input", (ev) => {
    setCardQuery = ev.target.value || "";
    paintSetCards(d);
  });
  $("#renameSet")?.addEventListener("click", () => renameSelectedSet(d));
  $("#copySet")?.addEventListener("click", () => copySelectedSet(d));
  box.querySelectorAll("[data-delete-set]").forEach((btn) => {
    btn.onclick = () => deleteSelectedSet(btn.dataset.deleteSet);
  });
  box.querySelectorAll("[data-rule-key]").forEach((input) => {
    input.onchange = () => toggleDeckRule(d.id, input.dataset.ruleKey, input.checked);
  });
  paintSetRoster();
}

function ruleToggleHtml(d) {
  const have = new Set(deckRulePresets(d));
  return `<div class="rule-tags" role="group" aria-label="Rules this set follows">${ruleChoices().map((p) => `
    <label class="rule-tag"><input type="checkbox" data-rule-key="${esc(p.preset)}" ${have.has(p.preset) ? "checked" : ""} /> ${esc(p.label)}</label>
  `).join("")}</div>`;
}

async function toggleDeckRule(deckId, key, on) {
  const deck = (state.decks || []).find((d) => d.id === deckId);
  if (!deck) return;
  const have = new Set(deckRulePresets(deck));
  if (on) have.add(key);
  else have.delete(key);
  const next = ruleChoices().map((p) => p.preset).filter((k) => have.has(k));
  if (!next.length) {
    toast("Keep at least one rule.", "bad");
    renderDecks();
    return;
  }
  try {
    const saved = await api(`/api/decks/${encodeURIComponent(deckId)}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: deck.name, source: deck.source, rule_presets: next }),
    });
    const i = state.decks.findIndex((d) => d.id === deckId);
    if (i >= 0) state.decks[i] = saved;
    fillAddToSet(saved.id);
    fillViewSet(saved.id);
    fillFight();
    renderDecks();
    renderCollection();
    if (!deckRulePresets(saved).includes(currentRule())) {
      toast(`${saved.name} is no longer under this rule`);
    }
  } catch (err) {
    toast(err.message, "bad");
    renderDecks();
  }
}

async function renameSelectedSet(deck) {
  const name = ($("#setNameEdit")?.value || "").trim();
  if (!deck || !name) {
    toast("Give this set a name.", "bad");
    return;
  }
  if (name === deck.name) return;
  try {
    const saved = await api(`/api/decks/${encodeURIComponent(deck.id)}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, source: deck.source, rule_presets: deckRulePresets(deck) }),
    });
    const i = state.decks.findIndex((d) => d.id === deck.id);
    if (i >= 0) state.decks[i] = saved;
    else state.decks = await api("/api/decks");
    fillAddToSet(saved.id);
    fillViewSet(saved.id);
    fillFight();
    renderDecks();
    renderCollection();
    toast(`Renamed to ${saved.name}`);
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function carrySetPlan(source, copied) {
  if (!source || !copied) return copied;
  const plans = deckStrategies(source);
  const clonedByKey = {};
  for (const plan of plans) {
    if (plan?.source !== "user" || !plan.spec || plan.deck_id !== source.id) continue;
    const cloned = await api("/api/strategies", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: plan.name, spec: plan.spec, deck_id: copied.id }),
    });
    clonedByKey[plan.id] = cloned;
  }
  const plan = plans.find((s) => s.default) || selectedSetStrategy(source);
  let strategyId = null;
  if (plan?.source === "user") {
    let cloned = clonedByKey[plan.id];
    if (!cloned && plan.spec) {
      cloned = await api("/api/strategies", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: plan.name, spec: plan.spec, deck_id: copied.id }),
      });
      clonedByKey[plan.id] = cloned;
    }
    strategyId = cloned?.id || null;
  } else if (plan && (plan.id || plan.name)) {
    const plays = deckStrategies(copied);
    const match = plays.find((s) => s.id === plan.id || s.name === plan.name || s.id === plan.name);
    strategyId = match ? (match.id || match.name) : null;
  }
  if (strategyId) {
    const pinned = await api(`/api/decks/${encodeURIComponent(copied.id)}/default-strategy`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ strategy_id: strategyId }),
    });
    const i = state.decks.findIndex((d) => d.id === copied.id);
    if (i >= 0) state.decks[i] = pinned;
    return pinned;
  }
  if (Object.keys(clonedByKey).length) {
    const refreshed = await api(`/api/decks/${encodeURIComponent(copied.id)}`);
    const i = state.decks.findIndex((d) => d.id === copied.id);
    if (i >= 0) state.decks[i] = refreshed;
    return refreshed;
  }
  return copied;
}

async function copySelectedSet(deck) {
  if (!deck) return;
  const cards = (deck.cards || []).map((card) => JSON.parse(JSON.stringify(card)));
  try {
    const saved = await api("/api/decks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: `${deck.name} copy`,
        cards,
        source: deck.source,
        rule_presets: deckRulePresets(deck),
      }),
    });
    state.decks = await api("/api/decks");
    let copied = state.decks.find((d) => d.id === saved.id) || saved;
    let carried = true;
    try {
      copied = (await carrySetPlan(deck, copied)) || copied;
    } catch (err) {
      carried = false;
      toast(err.message, "bad");
    }
    fillAddToSet(copied.id);
    fillViewSet(copied.id);
    fillFight();
    renderDecks();
    renderCollection();
    if (carried) toast(`Copied to ${saved.name}`);
    else toast(`Copied to ${saved.name}, but the plan did not carry.`, "bad");
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function deleteSelectedSet(deckId) {
  const deck = (state.decks || []).find((d) => d.id === deckId);
  if (!deck) return;
  if (String(deckId).startsWith("seed-")) {
    toast("Starter sets cannot be deleted.", "bad");
    return;
  }
  if (!window.confirm(`Delete ${deck.name}? This cannot be undone.`)) return;
  try {
    await api(`/api/decks/${encodeURIComponent(deckId)}`, { method: "DELETE" });
  } catch (err) {
    toast(err.message, "bad");
    return;
  }
  state.decks = state.decks.filter((d) => d.id !== deckId);
  closeCardSheet();
  fillAddToSet();
  fillViewSet();
  fillFight();
  renderDecks();
  renderCollection();
  toast(`${deck.name} deleted`);
}

$("#addCard").onclick = async () => {
  if (pickerTarget?.kind === "detail") {
    if (!pickerTarget.pickingSet || !pickerTarget.card?.name || addBusy) return;
    addBusy = true;
    $("#addCard")?.setAttribute("disabled", "true");
    try {
      await takeCard(pickerTarget.card, pickerTarget);
    } catch (err) {
      toast(err.message, "bad");
    } finally {
      addBusy = false;
      $("#addCard")?.removeAttribute("disabled");
    }
    return;
  }
  const hit = selectedSearchHit();
  if (!hit) return toast("Search a card first.", "bad");
  await applyPickedCard(hit);
};

$("#addName")?.addEventListener("input", () => {
  clearTimeout(cardSearchTimer);
  const box = $("#addHits");
  if (box) box.dataset.query = "";
  const q = $("#addName").value.trim();
  cardSearchTimer = setTimeout(() => runCardSearch(q), 120);
});
$("#addName")?.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    $("#addCard")?.click();
  }
});
$("#cardCatAll")?.addEventListener("click", () => setCardCategory(""));
$("#cardCatDual")?.addEventListener("click", () => setCardCategory("dual"));
$("#dualSort")?.addEventListener("change", () => runCardSearch($("#addName")?.value || ""));
$("#addToSet")?.addEventListener("change", () => {
  syncNewSetWrap();
});
$("#viewSet")?.addEventListener("change", () => {
  rememberSet($("#viewSet")?.value);
  renderDecks();
});
$("#setRosterSearch")?.addEventListener("input", (ev) => {
  setRosterQuery = ev.target.value || "";
  paintSetRoster();
});
$("#ownedSearch")?.addEventListener("input", (ev) => {
  ownedCardQuery = ev.target.value || "";
  renderCollection();
});
$("#openAddCard")?.addEventListener("click", () => startAddCard($("#viewSet")?.value));
$("#closeCardSheet")?.addEventListener("click", () => closeCardSheet());
$("#cardSheet")?.addEventListener("click", (e) => {
  if (e.target.id === "cardSheet") closeCardSheet();
});
$("#cancelReplace")?.addEventListener("click", () => closeCardSheet());
$("#findScan")?.addEventListener("change", async (e) => {
  const file = e.target.files?.[0];
  e.target.value = "";
  if (!file) return;
    setBusy(true, "Reading the photo…", true);
  try {
    const result = await recognizePhoto(file);
    const cards = (result.cards || []).filter((c) => c.name && c.name !== "Unknown");
    if (!cards.length) throw new Error("Could not read that photo. Search by name instead.");
    const session = pickerTarget;
    if (session?.kind === "add" || session?.kind === "replace") {
      await addCardsToSet(cards, session);
      if (session && pickerTarget?.seq === session.seq) closeCardSheet();
    } else if (cards.length === 1) {
      await openCardDetail(cards[0]);
    } else {
      await addCardsToSet(cards, null, { forceNew: true });
      show("decks");
    }
  } catch (err) {
    toast(err.message, "bad");
  } finally {
    setBusy(false);
  }
});

async function recognizePhoto(file) {
  const fd = new FormData();
  fd.append("file", await photoForScan(file));
  const started = await api("/api/recognize", { method: "POST", body: fd });
  if (started.cards) return started;
  const jobId = started.job_id;
  if (!jobId) throw new Error("Could not start that scan.");
  const deadline = Date.now() + 180000;
  while (Date.now() < deadline) {
    await new Promise((resolve) => setTimeout(resolve, 900));
    const job = await api(`/api/recognize/jobs/${encodeURIComponent(jobId)}`);
    if (job.status === "done") return job;
    if (job.status === "error") throw new Error(job.error || "Could not read that photo. Search by name instead.");
    setBusy(true, "Still reading the photo…", true);
  }
  throw new Error("That photo took too long. Try a closer shot or search by name.");
}

async function photoForScan(file) {
  if (file.size < 1_200_000 && !String(file.type || "").toLowerCase().includes("heic") && !String(file.type || "").toLowerCase().includes("heif") && !/\.heic$/i.test(file.name || "")) {
    return file;
  }
  try {
    const bmp = await createImageBitmap(file);
    const maxSide = 1600;
    const scale = Math.min(1, maxSide / Math.max(bmp.width, bmp.height));
    if (scale >= 1 && file.size < 2_500_000) {
      bmp.close?.();
      return file;
    }
    const w = Math.max(1, Math.round(bmp.width * scale));
    const h = Math.max(1, Math.round(bmp.height * scale));
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d");
    if (!ctx) {
      bmp.close?.();
      return file;
    }
    ctx.drawImage(bmp, 0, 0, w, h);
    bmp.close?.();
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.8));
    if (!blob) return file;
    const base = String(file.name || "scan").replace(/\.[^.]+$/, "");
    return new File([blob], `${base}.jpg`, { type: "image/jpeg" });
  } catch {
    return file;
  }
}

function pct(n) {
  return Math.round((n || 0) * 100);
}

function winnerOf(rec) {
  const r = rec.results || {};
  if ((r.win_rate_a || 0) > (r.win_rate_b || 0) + 0.002) return "a";
  if ((r.win_rate_b || 0) > (r.win_rate_a || 0) + 0.002) return "b";
  return "tie";
}

function specsClose(left, right) {
  if (!left || !right || left.name !== right.name) return false;
  const nums = ["prefer_damage", "prefer_status", "bench_fill", "evolve_asap", "attach_pokemon_as_energy", "item_spend", "self_preserve", "insurance_bench", "max_ace_copies"];
  if (nums.some((key) => Number(left[key] ?? 0) !== Number(right[key] ?? 0))) return false;
  const flags = ["hold_as_energy", "prefer_chip", "one_mew", "insurance_non_fuel"];
  if (flags.some((key) => Boolean(left[key]) !== Boolean(right[key]))) return false;
  if ((left.reflip_heads_at_most ?? null) !== (right.reflip_heads_at_most ?? null)) return false;
  const lists = ["protect", "search_aces", "status_targets", "backups", "insurance", "closers"];
  if (lists.some((key) => JSON.stringify(left[key] || []) !== JSON.stringify(right[key] || []))) return false;
  return JSON.stringify(left.when || []) === JSON.stringify(right.when || []);
}

function matchDeckPlan(deck, recordedId, spec) {
  const plays = deckStrategies(deck);
  if (recordedId) {
    const byId = plays.find((s) => s.id === recordedId);
    if (byId) return byId;
    if (String(recordedId).startsWith("user:")) return null;
    if (!isLibraryPlanId(recordedId)) {
      const byName = plays.find((s) => s.name === recordedId);
      if (byName) return byName;
    }
  }
  if (spec) {
    const bySpec = plays.find((s) => specsClose(s.spec, spec));
    if (bySpec) return bySpec;
    const specName = spec.name;
    return plays.find((s) => s.name === specName || s.id === specName)
      || plays.find((s) => s.spec?.name === specName)
      || null;
  }
  return null;
}

function recordPlan(rec, side) {
  const deckId = rec.decks?.[side]?.id;
  const deck = (state.decks || []).find((d) => d.id === deckId);
  return matchDeckPlan(deck, rec.strategy_ids?.[side], rec.strategies?.[side]);
}

function resultPlanHtml(rec, side) {
  const spec = rec.strategies?.[side] || {};
  const plan = recordPlan(rec, side);
  const combos = (plan?.combos || []).map((combo) => combo.title || combo.id).filter(Boolean);
  const writeup = spec.description
    ? `<details class="plan-writeup"><summary>How ${side.toUpperCase()} plays</summary><p class="tiny">${esc(spec.description)}</p></details>`
    : "";
  return `
    <div class="result-plan">
      <b>${side.toUpperCase()}: ${esc(rec.strategy_labels?.[side] || plan?.name || spec.name || side.toUpperCase())}</b>
      ${combos.length ? `<p class="tiny">${esc(combos.join(" · "))}</p>` : ""}
      ${writeup}
    </div>`;
}

function resultPanel(rec, opts = {}) {
  const r = rec.results || {};
  const a = pct(r.win_rate_a);
  const b = pct(r.win_rate_b);
  const t = pct(r.tie_rate);
  const learn = rec.learning || {};
  const win = winnerOf(rec);
  const aName = rec.decks?.a?.name || "A";
  const bName = rec.decks?.b?.name || "B";
  const banner = win === "tie"
    ? "Too close to call"
    : `${esc(win === "a" ? aName : bName)} takes the Cup`;
  const combo = learn.combo
    ? `<p class="ok">Pikachu paralyzed Dondozo in ${((learn.combo.p_games_with_success ?? learn.combo.p_landed_per_game) * 100).toFixed(1)}% of games.</p>`
    : "";
  const first = r.win_rate_a_going_first != null
    ? `<div class="split">
        <div><div class="tiny">A going first</div><b>${pct(r.win_rate_a_going_first)}%</b></div>
        <div><div class="tiny">A going second</div><b>${pct(r.win_rate_a_going_second)}%</b></div>
      </div>`
    : "";
  const hand = rec.method?.rules?.opening_hand || state.rules?.opening_hand || 7;
  const odds = r.opening_probabilities
    ? Object.entries(r.opening_probabilities).map(([name, sides]) =>
      `<div class="tiny">${esc(name)} in opening ${hand} — A ${(((sides.deck_a && sides.deck_a.p_at_least_one) || 0) * 100).toFixed(0)}% · B ${(((sides.deck_b && sides.deck_b.p_at_least_one) || 0) * 100).toFixed(0)}%</div>`
    ).join("")
    : "";
  const replay = opts.replayHtml || "";
  return `
    <div class="panel">
      <div class="banner">${banner}</div>
      <div class="stat">${a}% / ${b}%</div>
      <p>A wins vs B wins · ${rec.method?.games?.toLocaleString()} games · ${rec.elapsed_seconds}s · seed ${rec.method?.seed}</p>
      <div class="bar"><div class="a" style="width:${a}%"></div><div class="b" style="width:${b}%"></div><div class="t" style="width:${t}%"></div></div>
      ${first}
      <p><b>Method</b><br>${esc(rec.method?.how || "")}</p>
      <p><b>Strategies</b></p>
      ${resultPlanHtml(rec, "a")}
      ${resultPlanHtml(rec, "b")}
      <p><b>What the AI learned</b></p>
      ${(learn.insights || []).map((i) => `<div class="insight">${esc(i)}</div>`).join("")}
      ${combo}
      ${odds}
      <p class="tiny">Lab id ${esc(rec.id)}</p>
      ${opts.fightActions && rec.id ? `<div class="row result-actions">
        <button type="button" class="secondary" data-open-lab="${esc(rec.id)}">Open in Lab</button>
        <button type="button" class="ghost" data-rematch="${esc(rec.id)}">Fight again</button>
        <button type="button" class="ghost" data-change-decks>Change decks</button>
      </div>` : ""}
      ${replay}
    </div>`;
}

function bindResultActions(root) {
  if (!root) return;
  root.querySelectorAll("[data-open-lab]").forEach((btn) => {
    btn.onclick = async () => {
      show("lab");
      await renderLab();
      openLabFight(btn.dataset.openLab);
    };
  });
  root.querySelectorAll("[data-rematch]").forEach((btn) => {
    btn.onclick = () => rematchFight(btn.dataset.rematch);
  });
  root.querySelectorAll("[data-change-decks]").forEach((btn) => {
    btn.onclick = () => setFightWatching(false);
  });
}

function beginStadiumRun(hint) {
  stopReplay();
  setFightWatching(false);
  resetArenaResult();
  if ($("#arenaHint") && hint) $("#arenaHint").textContent = hint;
}

function applyArenaResult(rec) {
  const stage = $("#arenaStage");
  if (!stage) return;
  const win = winnerOf(rec);
  const aName = rec.decks?.a?.name || $("#nameA")?.textContent || "A";
  const bName = rec.decks?.b?.name || $("#nameB")?.textContent || "B";
  stage.classList.remove("winner-a", "winner-b", "winner-tie");
  stage.classList.add(`winner-${win}`);
  paintPrizes(win);
  if ($("#vsBadge")) $("#vsBadge").textContent = win === "tie" ? "TIE" : "VS";
  if ($("#arenaHint")) {
    if (win === "tie") $("#arenaHint").textContent = "Even match";
    else if (win === "a") $("#arenaHint").textContent = `${aName} takes it`;
    else $("#arenaHint").textContent = `${bName} takes it`;
  }
  if (win !== "tie") {
    ping("win");
    burstConfetti();
  }
}

function watchCardKey(card, opts = {}) {
  if (!card) return `empty:${opts.empty || ""}:${opts.active ? 1 : 0}:${opts.faceDown ? 1 : 0}:${opts.count ?? ""}`;
  return [
    card.card_i ?? "",
    card.name || "",
    card.image || "",
    card.hp ?? "",
    card.remaining ?? "",
    card.tool || "",
    (card.energy || []).join(","),
    (card.status || []).join(","),
    opts.active ? 1 : 0,
  ].join("|");
}

function watchEnergyMark(name) {
  const raw = String(name || "").replace(/ Energy$/i, "").trim();
  const specials = {
    "Double Colorless": ["DC", "colorless"],
    "Double Turbo": ["DT", "turbo"],
    "Double Dragon": ["DN", "dragon"],
    Prism: ["Pr", "rainbow"],
    Spiky: ["Sk", "colorless"],
    Boomerang: ["Bo", "colorless"],
  };
  if (specials[raw]) return { mark: specials[raw][0], kind: specials[raw][1] };
  const types = [
    ["Lightning", "L", "lightning"],
    ["Psychic", "P", "psychic"],
    ["Fighting", "F", "fighting"],
    ["Darkness", "D", "darkness"],
    ["Colorless", "C", "colorless"],
    ["Dragon", "N", "dragon"],
    ["Grass", "G", "grass"],
    ["Fire", "R", "fire"],
    ["Water", "W", "water"],
    ["Metal", "M", "metal"],
    ["Fairy", "Y", "fairy"],
  ];
  const hit = types.find(([word]) => raw.includes(word));
  if (hit && raw === hit[0]) return { mark: hit[1], kind: hit[2] };
  if (hit) {
    const initial = raw.replace(hit[0], "").replace(/[^A-Za-z]/g, "").slice(0, 1);
    return { mark: `${initial}${hit[1]}`, kind: hit[2] };
  }
  const letters = raw.replace(/[^A-Za-z]/g, "");
  return { mark: letters.slice(0, 2) || "?", kind: "colorless" };
}

function watchCardTitle(card) {
  if (!card) return "";
  const bits = [card.name || ""];
  if (Number.isFinite(Number(card.hp))) bits.push(`${card.remaining}/${card.hp}`);
  if (card.tool) bits.push(card.tool);
  if ((card.energy || []).length) bits.push((card.energy || []).join(" · "));
  if ((card.status || []).length) bits.push((card.status || []).join(" · "));
  return bits.filter(Boolean).join(" · ");
}

function watchCardHtml(card, opts = {}) {
  const key = esc(watchCardKey(card, opts));
  if (opts.faceDown) {
    return `<div class="watch-slot watch-pile-back" data-watch-key="${key}" aria-label="${esc(opts.empty || "Pile")} ${esc(opts.count ?? "")}"><span>${esc(opts.count ?? "")}</span></div>`;
  }
  if (!card) return `<div class="watch-slot empty" data-watch-key="${key}"><span>${esc(opts.empty || "")}</span></div>`;
  const img = card.image
    ? `<img src="${esc(card.image)}" alt="${esc(card.name || "")}">`
    : `<span class="watch-fallback">${esc(card.name || "")}</span>`;
  const hpBar = Number.isFinite(Number(card.hp))
    ? `<div class="watch-hp" title="${esc(card.remaining)}/${esc(card.hp)}"><i style="width:${Math.max(0, Math.min(100, (Number(card.remaining) / Math.max(1, Number(card.hp))) * 100))}%"></i></div><b class="watch-hp-num">${esc(card.remaining)}</b>`
    : "";
  const energy = (card.energy || []).length
    ? `<div class="watch-energy">${(card.energy || []).map((name) => {
        const mark = watchEnergyMark(name);
        return `<b class="${esc(mark.kind)}" title="${esc(name)}">${esc(mark.mark)}</b>`;
      }).join("")}<i class="watch-energy-count">${(card.energy || []).length}</i></div>`
    : "";
  const tool = card.tool ? `<em class="watch-tool" title="${esc(card.tool)}">${esc(card.tool)}</em>` : "";
  const status = (card.status || []).length
    ? `<em class="watch-status" title="${esc((card.status || []).join(" · "))}">${esc((card.status || []).join(" · "))}</em>`
    : "";
  return `<div class="watch-slot${opts.active ? " active" : ""}" data-watch-key="${key}" title="${esc(watchCardTitle(card))}"><div class="watch-art">${img}${hpBar}${energy}${tool}${status}</div></div>`;
}

function paintWatchSlot(slot, card, opts = {}) {
  if (!slot) return;
  const key = watchCardKey(card, opts);
  if (slot.dataset.watchKey === key) return;
  const wrap = document.createElement("div");
  wrap.innerHTML = watchCardHtml(card, opts);
  const next = wrap.firstElementChild;
  const prevImg = slot.querySelector("img");
  const nextImg = next?.querySelector("img");
  if (prevImg && nextImg && prevImg.getAttribute("src") === nextImg.getAttribute("src")) {
    nextImg.replaceWith(prevImg);
  }
  slot.replaceWith(next);
}

function watchLostTop(side) {
  const zone = side?.lost_zone || [];
  return zone.length ? zone[zone.length - 1] : null;
}

function watchPileCaption(label, count) {
  return `${label} ${count}`;
}

function watchPileHtml(kind, label, count, top, faceDown) {
  const body = faceDown
    ? watchCardHtml(null, { faceDown: true, empty: label, count })
    : watchCardHtml(top, { empty: "" });
  return `<div class="watch-pile" data-watch-pile="${esc(kind)}">
    <span class="pile-label">${esc(watchPileCaption(label, count))}</span>
    <b class="pile-count">${esc(count)}</b>
    ${body}
  </div>`;
}

function watchPilesHtml(side) {
  return [
    watchPileHtml("deck", "Deck", side?.deck_count ?? 0, null, true),
    watchPileHtml("discard", "Discard", side?.discard_count ?? 0, side?.discard_top, false),
    watchPileHtml("lost", "Lost Zone", side?.lost_zone_count ?? 0, watchLostTop(side), false),
  ].join("");
}

function watchPrizeHtml(count) {
  const n = Math.max(0, Number(count) || 0);
  const cards = Array.from({ length: n }, () => `<i class="prize-card"></i>`).join("");
  return `<div class="play-prizes" data-watch-pile="prizes" aria-label="Prizes ${esc(n)}">
    <span class="pile-label">Prizes</span>
    <div class="prize-stack" data-watch-prizes>${cards}</div>
  </div>`;
}

function watchBenchCards(side) {
  const bench = [...(side?.bench || [])];
  const slots = Math.max(5, bench.length);
  while (bench.length < slots) bench.push(null);
  return bench;
}

function watchSideHtml(side, label) {
  const benchCards = watchBenchCards(side);
  const bench = benchCards.map((mon) => watchCardHtml(mon, { empty: "Bench" })).join("");
  const handCards = side?.hand || [];
  const hand = handCards.length
    ? handCards.map((card) => watchCardHtml(card)).join("")
    : watchCardHtml(null, { empty: "Hand" });
  const active = `<div class="play-active" data-watch-active>${watchCardHtml(side?.active, { active: true, empty: "Active" })}</div>`;
  const benchRow = `<div class="play-bench" data-watch-bench style="--bench-slots:${benchCards.length}">${bench}</div>`;
  const field = label.toLowerCase() === "b"
    ? `${benchRow}${active}`
    : `${active}${benchRow}`;
  const handRow = `<div class="play-hand" data-watch-hand>${hand}</div>`;
  const row = `<div class="play-row">
      ${watchPrizeHtml(side?.prizes_left)}
      <div class="play-center">${field}</div>
      <div class="play-piles" data-watch-piles>${watchPilesHtml(side)}</div>
    </div>`;
  const body = label.toLowerCase() === "b" ? `${handRow}${row}` : `${row}${handRow}`;
  return `<section class="play-half" data-side="${esc(label.toLowerCase())}" data-watch-side="${esc(label.toLowerCase())}">
    <header>
      <b>${esc(label)}</b>
      <span class="tiny">Hand ${esc(side?.hand_count ?? 0)}</span>
    </header>
    ${body}
  </section>`;
}

function watchMetaText(frame) {
  const turn = frame?.turn ? `Turn ${frame.turn}` : "Setup";
  const who = frame?.current ? ` · ${String(frame.current).toUpperCase()} to play` : "";
  const stadium = frame?.stadium ? ` · ${frame.stadium}` : "";
  return turn + who + stadium;
}

function watchBoardHtml(frame, boxId) {
  if (!frame) return "";
  return `<div class="watch-board playmat" data-watch-board="${esc(boxId || "")}" aria-live="off">
    <div class="watch-top">
      <div class="watch-meta tiny" data-watch-meta>${esc(watchMetaText(frame))}</div>
      <div class="watch-caption" data-watch-caption="${esc(boxId || "")}" title="${esc(frame.log || "Setup complete")}">${esc(frame.log || "Setup complete")}</div>
    </div>
    ${watchSideHtml(frame.b, "B")}
    <div class="watch-stadium tiny" data-watch-stadium>${esc(frame.stadium || "No Stadium")}</div>
    ${watchSideHtml(frame.a, "A")}
  </div>`;
}

function syncWatchSlots(container, cards, opts = {}) {
  if (!container) return;
  const wanted = cards.length ? cards : [null];
  while (container.children.length < wanted.length) {
    const holder = document.createElement("div");
    holder.innerHTML = watchCardHtml(null, { empty: opts.empty || "Empty", active: !!opts.active });
    container.appendChild(holder.firstElementChild);
  }
  while (container.children.length > wanted.length) container.lastElementChild.remove();
  wanted.forEach((card, index) => {
    paintWatchSlot(container.children[index], card, {
      empty: opts.empty || "Empty",
      active: !!opts.active,
    });
  });
}

function paintWatchPiles(container, side) {
  if (!container) return;
  const piles = [
    ["deck", "Deck", side?.deck_count ?? 0, null, true],
    ["discard", "Discard", side?.discard_count ?? 0, side?.discard_top, false],
    ["lost", "Lost Zone", side?.lost_zone_count ?? 0, watchLostTop(side), false],
  ];
  piles.forEach(([kind, label, count, top, faceDown]) => {
    const pile = container.querySelector(`[data-watch-pile="${kind}"]`);
    if (!pile) return;
    const caption = pile.querySelector(".pile-label");
    if (caption) caption.textContent = watchPileCaption(label, count);
    const badge = pile.querySelector(".pile-count");
    if (badge) badge.textContent = String(count);
    paintWatchSlot(pile.querySelector(".watch-slot"), faceDown ? null : top, {
      faceDown,
      empty: "",
      count,
    });
  });
}

function paintWatchSide(section, side) {
  if (!section) return;
  const prizeRow = section.querySelector("[data-watch-prizes]");
  const prizeCount = Math.max(0, Number(side?.prizes_left) || 0);
  if (prizeRow && prizeRow.childElementCount !== prizeCount) {
    prizeRow.replaceChildren(...Array.from({ length: prizeCount }, () => {
      const card = document.createElement("i");
      card.className = "prize-card";
      return card;
    }));
  }
  paintWatchPiles(section.querySelector("[data-watch-piles]"), side);
  syncWatchSlots(section.querySelector("[data-watch-active]"), [side?.active || null], { active: true, empty: "Active" });
  const benchCards = watchBenchCards(side);
  const benchEl = section.querySelector("[data-watch-bench]");
  if (benchEl) benchEl.style.setProperty("--bench-slots", String(benchCards.length));
  syncWatchSlots(benchEl, benchCards, { empty: "Bench" });
  syncWatchSlots(section.querySelector("[data-watch-hand]"), side?.hand || [], { empty: "Hand" });
  const handCount = section.querySelector("header .tiny");
  if (handCount) handCount.textContent = `Hand ${side?.hand_count ?? 0}`;
}

function paintWatchBoard(board, frame, boxId) {
  if (!board || !frame) return;
  const meta = board.querySelector("[data-watch-meta]");
  if (meta) meta.textContent = watchMetaText(frame);
  paintWatchSide(board.querySelector('[data-watch-side="b"]'), frame.b);
  const stadium = board.querySelector("[data-watch-stadium]");
  if (stadium) stadium.textContent = frame.stadium || "No Stadium";
  const caption = board.querySelector("[data-watch-caption]");
  if (caption) {
    const text = frame.log || "Setup complete";
    caption.textContent = text;
    caption.title = text;
  }
  paintWatchSide(board.querySelector('[data-watch-side="a"]'), frame.a);
  board.dataset.watchBoard = boxId || "";
}

function scrollWatchLog(box, line) {
  if (!box || !line) return;
  const boxRect = box.getBoundingClientRect();
  const lineRect = line.getBoundingClientRect();
  if (lineRect.top < boxRect.top) box.scrollTop -= boxRect.top - lineRect.top;
  else if (lineRect.bottom > boxRect.bottom) box.scrollTop += lineRect.bottom - boxRect.bottom;
}

function replayHtml(rec, boxId) {
  const sample = rec.sample_games?.[0] || {};
  const log = sample.log || [];
  const frames = sample.frames || [];
  if (!log.length && !frames.length) return "";
  const board = frames.length ? watchBoardHtml(frames[0], boxId) : "";
  const startLog = frames.length
    ? (Number.isInteger(frames[0].log_index) ? frames[0].log_index : -1)
    : 0;
  const controls = frames.length
    ? `<button type="button" data-watch-play="${boxId}">Play</button>
      <button class="secondary" type="button" data-watch-pause="${boxId}">Pause</button>
      <button class="ghost" type="button" data-watch-step="${boxId}">Step</button>
      <button class="ghost" type="button" data-watch-back="${boxId}">Back</button>
      <button class="ghost" type="button" data-watch-restart="${boxId}">Restart</button>`
    : `<button class="secondary" type="button" data-replay="${boxId}">Play log</button>`;
  const logHtml = `<div class="replay" id="${boxId}" aria-live="off">${log.map((line, i) =>
      `<div class="log-line ${classifyLog(line)}${i === startLog ? " current" : ""}">${esc(line)}</div>`
    ).join("")}</div>`;
  const stage = frames.length
    ? `<div class="replay-stage">${board}${logHtml}</div>`
    : logHtml;
  return `<div class="replay-wrap" data-watch-box="${boxId}">
    <div class="tiny">Sample game · ${esc(sample.turns)} turns · winner ${esc(sample.winner)} · ${esc(sample.reason || "")}</div>
    ${stage}
    <div class="replay-controls">${controls}</div>
  </div>`;
}

let replayTimer = 0;
let replayGen = 0;
const watchSessions = new Map();
function stopReplay() {
  replayGen += 1;
  if (replayTimer) clearTimeout(replayTimer);
  replayTimer = 0;
}
function paintWatchFrame(boxId, index) {
  const session = watchSessions.get(boxId);
  if (!session?.frames.length) return;
  session.index = Math.max(0, Math.min(session.frames.length - 1, index));
  const frame = session.frames[session.index];
  const wrap = document.querySelector(`[data-watch-box="${boxId}"]`);
  const board = wrap?.querySelector("[data-watch-board]");
  if (board) paintWatchBoard(board, frame, boxId);
  const box = document.getElementById(boxId);
  const lines = [...(box?.querySelectorAll(".log-line") || [])];
  const logIndex = Number.isInteger(frame?.log_index) ? frame.log_index : -1;
  lines.forEach((el, idx) => el.classList.toggle("current", idx === logIndex));
  const kind = classifyLog(frame?.log);
  if (kind === "ko") ping("ko");
  else if (kind === "attack") ping("click");
  if (logIndex >= 0) scrollWatchLog(box, lines[logIndex]);
}
function playLog(boxId) {
  const box = document.getElementById(boxId);
  if (!box) return;
  const gen = ++replayGen;
  if (replayTimer) clearTimeout(replayTimer);
  const lines = [...box.querySelectorAll(".log-line")];
  let i = 0;
  const step = () => {
    if (gen !== replayGen) return;
    lines.forEach((el, idx) => el.classList.toggle("current", idx === i));
    const kind = classifyLog(lines[i]?.textContent);
    if (kind === "ko") ping("ko");
    else if (kind === "attack") ping("click");
    lines[i]?.scrollIntoView({ block: "nearest" });
    i += 1;
    if (i < lines.length) replayTimer = setTimeout(step, REDUCE ? 80 : 520);
  };
  step();
}
function playWatch(boxId) {
  const session = watchSessions.get(boxId);
  if (!session?.frames.length) {
    playLog(boxId);
    return;
  }
  if (session.index >= session.frames.length - 1) session.index = 0;
  const gen = ++replayGen;
  if (replayTimer) clearTimeout(replayTimer);
  const step = () => {
    if (gen !== replayGen) return;
    paintWatchFrame(boxId, session.index);
    if (session.index < session.frames.length - 1) {
      replayTimer = setTimeout(() => {
        if (gen !== replayGen) return;
        session.index += 1;
        step();
      }, REDUCE ? 80 : 700);
    }
  };
  step();
}
function bindReplay(root, boxId, rec) {
  stopReplay();
  const frames = rec?.sample_games?.[0]?.frames || [];
  watchSessions.set(boxId, { frames, index: 0 });
  root?.querySelector("[data-replay]")?.addEventListener("click", () => playLog(boxId));
  root?.querySelector("[data-watch-play]")?.addEventListener("click", () => playWatch(boxId));
  root?.querySelector("[data-watch-pause]")?.addEventListener("click", () => stopReplay());
  root?.querySelector("[data-watch-step]")?.addEventListener("click", () => {
    stopReplay();
    const session = watchSessions.get(boxId);
    paintWatchFrame(boxId, (session?.index || 0) + 1);
  });
  root?.querySelector("[data-watch-back]")?.addEventListener("click", () => {
    stopReplay();
    const session = watchSessions.get(boxId);
    paintWatchFrame(boxId, (session?.index || 0) - 1);
  });
  root?.querySelector("[data-watch-restart]")?.addEventListener("click", () => {
    stopReplay();
    paintWatchFrame(boxId, 0);
  });
}

function burstConfetti() {
  const canvas = $("#confetti");
  if (!canvas || REDUCE) return;
  canvas.classList.remove("hidden");
  const ctx = canvas.getContext("2d");
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  const bits = Array.from({ length: 80 }, () => ({
    x: Math.random() * canvas.width,
    y: -20 - Math.random() * 80,
    r: 3 + Math.random() * 4,
    vx: -1.4 + Math.random() * 2.8,
    vy: 2 + Math.random() * 3.2,
    color: ["#ffcb05", "#ee1515", "#3d7dca", "#3dd68c", "#c77dff"][Math.floor(Math.random() * 5)],
  }));
  let frames = 0;
  const tick = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    bits.forEach((p) => {
      p.x += p.vx; p.y += p.vy; p.vy += 0.05;
      ctx.fillStyle = p.color;
      ctx.fillRect(p.x, p.y, p.r, p.r * 1.6);
    });
    frames += 1;
    if (frames < 90) requestAnimationFrame(tick);
    else canvas.classList.add("hidden");
  };
  tick();
}

function simPayload(games) {
  return {
    deck_a_id: $("#deckA").value,
    deck_b_id: $("#deckB").value,
    strategy_a: $("#stratA").value,
    strategy_b: $("#stratB").value,
    rule_preset: currentRule(),
    games,
    question: $("#simQuestion").value,
  };
}

$("#fightSetSearch")?.addEventListener("input", (ev) => {
  fightDeckQuery = ev.target.value || "";
  fillFight();
});

$("#runSim").onclick = async () => {
  const blocked = fightListsReady();
  if (blocked) {
    toast(blocked, "bad");
    return;
  }
  beginStadiumRun("Shuffling both sets…");
  $("#simOut").innerHTML = `<div class="panel">Running ${$("#games").value} games…</div>`;
  setBusy(true, `Running ${Number($("#games").value).toLocaleString()} Family Cup games…`, true);
  try {
    const rec = await api("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(simPayload(+$("#games").value)),
    });
    $("#simOut").innerHTML = resultPanel(rec, { replayHtml: replayHtml(rec, "fightReplay"), fightActions: true });
    bindReplay($("#simOut"), "fightReplay", rec);
    bindResultActions($("#simOut"));
    applyArenaResult(rec);
  } catch (err) {
    resetArenaResult();
    if ($("#arenaHint")) $("#arenaHint").textContent = "Simulation failed";
    $("#simOut").innerHTML = `<div class="panel">${esc(err.message)}</div>`;
  } finally {
    setBusy(false);
  }
};

$("#watchOne").onclick = async () => {
  const blocked = fightListsReady();
  if (blocked) {
    toast(blocked, "bad");
    return;
  }
  beginStadiumRun("Playing one honest game…");
  $("#simOut").innerHTML = `<div class="panel">Playing one honest game…</div>`;
  setBusy(true, "Playing one Family Cup game on the stadium floor…", true);
  try {
    const rec = await api("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(simPayload(1)),
    });
    $("#simOut").innerHTML = resultPanel(rec, { replayHtml: replayHtml(rec, "watchReplay"), fightActions: true });
    bindReplay($("#simOut"), "watchReplay", rec);
    bindResultActions($("#simOut"));
    applyArenaResult(rec);
    setFightWatching(true);
    playWatch("watchReplay");
  } catch (err) {
    resetArenaResult();
    if ($("#arenaHint")) $("#arenaHint").textContent = "Simulation failed";
    $("#simOut").innerHTML = `<div class="panel">${esc(err.message)}</div>`;
  } finally {
    setBusy(false);
  }
};

$("#runTrades").onclick = async () => {
  const blocked = fightListsReady();
  if (blocked) {
    toast(blocked, "bad");
    return;
  }
  beginStadiumRun("Looking for win-win trades");
  $("#simOut").innerHTML = `<div class="panel">Searching win-win trades…</div>`;
  setBusy(true, "Trying 1-for-1 swaps that help both sets…", true);
  try {
    const rec = await api("/api/trades", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        deck_a_id: $("#deckA").value,
        deck_b_id: $("#deckB").value,
        strategy_a: $("#stratA").value,
        strategy_b: $("#stratB").value,
        rule_preset: currentRule(),
      }),
    });
    const rows = (rec.recommendations || []).map((t) =>
      `<div class="list-item"><div><b>${esc(t.give_a)} ⇄ ${esc(t.give_b)}</b><div class="tiny">${esc(t.why_a)}. ${esc(t.why_b)}</div></div><div>${Math.round(t.win_rate_a_after * 100)}% A</div></div>`
    ).join("");
    $("#simOut").innerHTML = `<div class="panel"><p>${esc(rec.method)}</p><p>A needs ${esc((rec.needs_a || []).join(", ") || "—")}. B needs ${esc((rec.needs_b || []).join(", ") || "—")}.</p>${rows || "No helpful 1-for-1 found."}</div>`;
  } catch (err) {
    $("#simOut").innerHTML = `<div class="panel">${esc(err.message)}</div>`;
  } finally {
    setBusy(false);
  }
};

async function sendChat() {
  const message = $("#chatInput").value.trim();
  if (!message || sendChat.busy) return;
  const fromVoice = !!sendChat.fromVoice;
  sendChat.fromVoice = false;
  if (!fromVoice) voice.loop = false;
  stopVoiceListen();
  sendChat.busy = true;
  sendChat.streaming = true;
  $("#sendChat").disabled = true;
  showThread();
  $("#chatLog").insertAdjacentHTML("beforeend", `<div class="msg user">${md(message)}</div>`);
  $("#chatInput").value = "";
  const bot = document.createElement("div");
  bot.className = "msg bot live";
  const trace = document.createElement("div");
  trace.className = "tiny trace";
  const body = document.createElement("div");
  body.innerHTML = "正在想… / Thinking…";
  bot.appendChild(trace);
  bot.appendChild(body);
  $("#chatLog").appendChild(bot);
  $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
  setBusy(true, "正在想… / Thinking…");
  let answer = "";
  try {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, chat_id: state.chatId, history: state.history }),
    });
    if (res.status === 401) {
      clearClientSession();
      showAuthGate();
      shrinkAgent({ focusLauncher: false });
      throw new Error("Sign in required");
    }
    if (!res.ok || !res.body) throw new Error(await res.text());
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split("\n\n");
      buffer = parts.pop() || "";
      for (const part of parts) {
        for (const line of part.split("\n")) {
          if (!line.startsWith("data: ")) continue;
          const event = JSON.parse(line.slice(6));
          if (event.type === "status" && event.text) {
            trace.textContent = event.text;
            if ($("#busyLine")) $("#busyLine").textContent = event.text;
          } else if (event.type === "tool") {
            const name = event.tool || event.name || "tool";
            trace.textContent = `${name} ${event.status || ""}`.trim();
          } else if (event.type === "text" && event.text) {
            answer += event.text;
            body.innerHTML = md(answer);
          } else if (event.type === "done") {
            state.chatId = event.chat_id;
            state.history = event.messages;
            rememberChat(event.chat_id);
            answer = event.answer || answer;
            body.innerHTML = md(answer);
            $("#chatTitle").textContent = threadTitle(event.messages);
            if (event.coach && event.coach !== "cursor" && event.coach !== "local") {
              trace.textContent = event.coach;
            } else {
              trace.remove();
            }
          }
        }
      }
      $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
    }
    bot.classList.remove("live");
  } catch (err) {
    body.innerHTML = md(String(err.message || err));
    bot.classList.remove("live");
  } finally {
    sendChat.streaming = false;
    sendChat.busy = false;
    setBusy(false);
    if ($("#sendChat")) $("#sendChat").disabled = false;
    renderChatThreads();
    const pending = sendChat.pending;
    sendChat.pending = null;
    const spoken = answer || body.textContent || "";
    try {
      if (chatViewOpen() && !sendChat.muteSpeak) await speakReply(spoken, fromVoice);
    } finally {
      sendChat.muteSpeak = false;
      if (pending?.message) {
        $("#chatInput").value = pending.message;
        sendChat.fromVoice = !!pending.fromVoice;
        sendChat();
      } else if (voice.loop && fromVoice && chatViewOpen() && !voice.rec
          && !(ttsSupported() && window.speechSynthesis.speaking)) {
        startVoiceListen();
      }
    }
  }
}

function rememberChat(chatId) {
  try {
    if (chatId) localStorage.setItem(CHAT_STORE, chatId);
    else localStorage.removeItem(CHAT_STORE);
  } catch {
    /* private mode */
  }
}

function threadTitle(messages) {
  const first = (messages || []).find((m) => m.role === "user" && m.content);
  const text = (first?.content || "New chat · 新对话").replace(/\s+/g, " ").trim();
  return text.length > 60 ? `${text.slice(0, 57)}…` : text;
}

function renderChatLog(messages) {
  $("#chatLog").innerHTML = (messages || [])
    .filter((m) => m.role === "user" || m.role === "assistant")
    .map((m) => `<div class="msg ${m.role === "user" ? "user" : "bot"}">${md(m.content || "")}</div>`)
    .join("");
  $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
}

function showThread() {
  state.chatMode = "thread";
  $("#chatThreads").classList.add("hidden");
  $("#chatThread").classList.remove("hidden");
  $("#view-chat")?.classList.add("thread-open");
}

function showThreadList() {
  state.chatMode = "list";
  $("#chatThread").classList.add("hidden");
  $("#chatThreads").classList.remove("hidden");
  $("#view-chat")?.classList.remove("thread-open");
  renderChatThreads();
}

function startNewChat() {
  state.chatId = null;
  state.history = [];
  rememberChat(null);
  $("#chatTitle").textContent = "New chat · 新对话";
  $("#chatLog").innerHTML = `<div class="msg bot welcome">${md(CHAT_WELCOME)}</div>`;
  $("#chatInput").value = "";
  showThread();
}

async function openThread(chatId) {
  const chat = await api(`/api/chats/${chatId}`);
  state.chatId = chat.id;
  state.history = chat.messages || [];
  rememberChat(chat.id);
  $("#chatTitle").textContent = chat.title || threadTitle(chat.messages);
  renderChatLog(chat.messages);
  showThread();
}

async function renderChatThreads() {
  const q = ($("#chatSearch")?.value || "").trim();
  const rows = await api(`/api/chats${q ? `?q=${encodeURIComponent(q)}` : ""}`);
  const box = $("#chatThreads");
  if (!rows.length) {
    box.innerHTML = `<div class="panel"><p class="tiny">${q ? "No threads match. / 没有找到对话。" : "No threads yet. Tap New. / 还没有对话，点「新对话」。"}</p></div>`;
    return;
  }
  box.innerHTML = rows.map((row) => `
    <div class="panel thread${row.id === state.chatId ? " active" : ""}" data-open="${esc(row.id)}">
      <div class="list-item">
        <div>
          <b>${esc(row.title)}</b>
          <div class="tiny">${esc(row.preview || "")}</div>
          <div class="tiny">${esc(when(row.updated_at))} · ${row.turns || 0} turn${row.turns === 1 ? "" : "s"}</div>
        </div>
        <button class="ghost" data-del="${esc(row.id)}" type="button">✕</button>
      </div>
    </div>`).join("");
  box.querySelectorAll("[data-open]").forEach((el) => {
    el.onclick = (ev) => {
      if (ev.target.closest("[data-del]")) return;
      openThread(el.dataset.open).catch((err) => { box.innerHTML = `<div class="panel">${esc(err.message)}</div>`; });
    };
  });
  box.querySelectorAll("[data-del]").forEach((btn) => {
    btn.onclick = async (ev) => {
      ev.stopPropagation();
      await api(`/api/chats/${btn.dataset.del}`, { method: "DELETE" });
      if (state.chatId === btn.dataset.del) {
        state.chatId = null;
        state.history = [];
        rememberChat(null);
      }
      showThreadList();
    };
  });
}

async function renderChat() {
  if (state.chatMode === "thread") {
    showThread();
    return;
  }
  if (state.chatOpened) {
    showThreadList();
    return;
  }
  state.chatOpened = true;
  let remembered = null;
  try { remembered = localStorage.getItem(CHAT_STORE); } catch { remembered = null; }
  if (!state.chatId && remembered) {
    try {
      await openThread(remembered);
      return;
    } catch {
      rememberChat(null);
    }
  }
  startNewChat();
}

$("#sendChat").onclick = sendChat;
$("#newChat").onclick = () => {
  startNewChat();
  $("#chatInput").focus();
};
$("#backToThreads").onclick = () => showThreadList();
$("#chatMic").onclick = toggleChatMic;
$("#cubLauncher").onclick = () => openAgent();
$("#agentShrink").onclick = () => shrinkAgent();
$("#agentFull").onclick = () => toggleAgentFull();
if (typeof AGENT_SPLIT.addEventListener === "function") {
  AGENT_SPLIT.addEventListener("change", syncAgentLayout);
} else if (typeof AGENT_SPLIT.addListener === "function") {
  AGENT_SPLIT.addListener(syncAgentLayout);
}
if (ttsSupported()) {
  window.speechSynthesis.onvoiceschanged = () => {};
}
let searchTimer = 0;
$("#chatSearch").oninput = () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    showThreadList();
  }, 180);
};
$("#chatInput").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendChat();
  }
});

function insightPreview(learning) {
  if (Array.isArray(learning)) return learning.filter(Boolean).join(" · ");
  if (learning && Array.isArray(learning.insights)) return learning.insights.filter(Boolean).join(" · ");
  return "";
}

function lastAttemptInsight(exp) {
  const attempts = exp.attempts || [];
  for (let i = attempts.length - 1; i >= 0; i -= 1) {
    const first = (attempts[i].insights || []).find(Boolean);
    if (first) return String(first);
  }
  return "";
}

function questionConclusion(exp) {
  const stored = (exp.conclusion || "").trim();
  if (stored) return { text: stored, from: "written" };
  const fromRun = lastAttemptInsight(exp);
  if (fromRun) return { text: fromRun, from: "last-run" };
  return { text: "", from: "none" };
}

function formatWhen(iso) {
  const when = new Date(iso);
  if (Number.isNaN(when.getTime())) return iso || "";
  return when.toLocaleString(undefined, { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
}

function fightDecksPlayable(deckAId, deckBId) {
  const da = (state.decks || []).find((d) => d.id === deckAId);
  const db = (state.decks || []).find((d) => d.id === deckBId);
  if (!da || !db || da.archived || db.archived) return false;
  const shared = deckRulePresets(da).filter((key) => deckRulePresets(db).includes(key));
  if (!shared.length) return false;
  const wantRule = shared.includes(currentRule()) ? currentRule() : shared[0];
  const wantSize = wantRule === "s30" ? 30 : 60;
  return cardCount(da) === wantSize && cardCount(db) === wantSize;
}

function fightInCurrentRule(item) {
  const da = (state.decks || []).find((d) => d.id === item.deck_a_id);
  const db = (state.decks || []).find((d) => d.id === item.deck_b_id);
  if (!da || !db) return true;
  const ids = new Set(decksMatchingRule(currentRule()).map((d) => d.id));
  return ids.has(item.deck_a_id) && ids.has(item.deck_b_id);
}

function labWinBar(rate) {
  const a = Math.max(0, Math.min(100, Math.round((Number(rate) || 0) * 100)));
  return `<div class="bar lab-bar" aria-hidden="true"><div class="a" style="width:${a}%"></div><div class="b" style="width:${100 - a}%"></div></div>`;
}

function paintLabFilters() {
  $$("#labKindSwitch [data-lab-kind-filter]").forEach((btn) => {
    const on = btn.dataset.labKindFilter === labFilter.kind;
    btn.classList.toggle("secondary", !on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
  });
  const ruleBtn = $("#labThisRule");
  if (ruleBtn) {
    ruleBtn.classList.toggle("secondary", !labFilter.thisRule);
    ruleBtn.setAttribute("aria-pressed", labFilter.thisRule ? "true" : "false");
  }
}

function recalledLabFilter() {
  const fallback = { kind: "all", q: "", thisRule: true };
  try {
    const raw = JSON.parse(localStorage.getItem(LAB_FILTER_STORE) || "null");
    if (!raw || typeof raw !== "object") return fallback;
    const kind = raw.kind === "fight" || raw.kind === "question" ? raw.kind : "all";
    return { kind, q: String(raw.q || ""), thisRule: raw.thisRule !== false };
  } catch {
    return fallback;
  }
}

function rememberLabFilter() {
  try {
    localStorage.setItem(LAB_FILTER_STORE, JSON.stringify(labFilter));
  } catch {
    /* private mode */
  }
}

function recalledGames() {
  try {
    const value = localStorage.getItem(GAMES_STORE);
    if (value === "200" || value === "1000" || value === "10000") return value;
  } catch {
    /* private mode */
  }
  return "10000";
}

function rememberGames() {
  const value = $("#games")?.value;
  if (!value) return;
  try {
    localStorage.setItem(GAMES_STORE, value);
  } catch {
    /* private mode */
  }
}

function recalledQuestion() {
  try {
    const value = localStorage.getItem(QUESTION_STORE);
    if (value && value.trim()) return value;
  } catch {
    /* private mode */
  }
  return "What is the win rate?";
}

function rememberQuestion() {
  const value = ($("#simQuestion")?.value || "").trim() || "What is the win rate?";
  try {
    localStorage.setItem(QUESTION_STORE, value);
  } catch {
    /* private mode */
  }
}

function rememberedLab() {
  try {
    const raw = JSON.parse(localStorage.getItem(LAB_STORE) || "null");
    if (raw && (raw.kind === "fight" || raw.kind === "question") && raw.id) return raw;
  } catch {
    /* private mode */
  }
  return null;
}

function rememberLab(kind, id) {
  try {
    if (!kind || !id) localStorage.removeItem(LAB_STORE);
    else localStorage.setItem(LAB_STORE, JSON.stringify({ kind, id }));
  } catch {
    /* private mode */
  }
}

function closeLabReport() {
  stopReplay();
  rememberLab("", "");
  const detail = $("#labDetail");
  if (detail) detail.innerHTML = "";
  paintLabList();
}

function fightLabTitle(row) {
  if (row?.deck_a && row?.deck_b) {
    const plans = row.strategy_a && row.strategy_b ? ` · ${row.strategy_a} vs ${row.strategy_b}` : "";
    return `${row.deck_a} vs ${row.deck_b}${plans}`;
  }
  return row?.question || "Fight matchup";
}

function paintLabList() {
  const q = labFilter.q.trim().toLowerCase();
  const open = rememberedLab();
  const items = labCache.filter((item) => {
    if (open && open.kind === item.kind && open.id === item.id) return true;
    if (labFilter.kind !== "all" && item.kind !== labFilter.kind) return false;
    if (labFilter.thisRule && item.kind === "fight" && item.deck_a_id && item.deck_b_id && !fightInCurrentRule(item)) return false;
    if (!q) return true;
    return `${item.title || ""} ${item.question} ${item.meta} ${item.preview || ""}`.toLowerCase().includes(q);
  });
  const hiddenFights = labFilter.thisRule
    ? labCache.filter((item) => item.kind === "fight" && item.deck_a_id && item.deck_b_id && !fightInCurrentRule(item)).length
    : 0;
  const visibleFights = items.filter((item) => item.kind === "fight").length;
  const ruleNote = labFilter.thisRule && labFilter.kind !== "question" && !visibleFights && hiddenFights
    ? `<div class="panel"><p class="tiny">No fights for this rule in the loaded reports. Turn off This rule to see other matchups.</p></div>`
    : "";
  const cards = items.map((item) => {
    const da = (state.decks || []).find((d) => d.id === item.deck_a_id);
    const db = (state.decks || []).find((d) => d.id === item.deck_b_id);
    const archived = item.kind === "fight" && Boolean(da?.archived || db?.archived);
    const selected = open && open.kind === item.kind && open.id === item.id;
    return `
    <div class="panel${selected ? " lab-open" : ""}">
      <div class="list-item">
        <div><b>${esc(item.title || item.question)}</b>
        <div class="tiny">${esc(formatWhen(item.at))} · ${esc(item.meta)}${archived ? " · archived matchup" : ""}</div>
        ${item.kind === "fight" ? labWinBar(item.win_rate_a) : ""}
        ${item.preview ? `<div class="tiny">${esc(item.preview)}</div>` : ""}</div>
        <div class="lab-row-actions">
          <button class="secondary" data-lab-kind="${esc(item.kind)}" data-lab-id="${esc(item.id)}">Open report</button>
          ${item.kind === "fight" && fightDecksPlayable(item.deck_a_id, item.deck_b_id) ? `<button class="ghost" type="button" data-rematch="${esc(item.id)}">Fight again</button>` : ""}
        </div>
      </div>
    </div>`;
  }).join("");
  $("#labList").innerHTML = (ruleNote + cards) || `<div class="panel">${labCache.length ? "No reports match that filter." : "No questions yet. Ask Combo Cub, or Fight a matchup — it will land here."}</div>`;
  $("#labSims").innerHTML = "";
  $$("#labList [data-lab-id]").forEach((b) => {
    b.onclick = () => {
      if (b.dataset.labKind === "question") openLabExperiment(b.dataset.labId);
      else openLabFight(b.dataset.labId);
    };
  });
  $$("#labList [data-rematch]").forEach((b) => {
    b.onclick = () => rematchFight(b.dataset.rematch);
  });
}

function bindLabFilters() {
  const box = $("#labKindSwitch");
  if (!box || box.dataset.bound === "1") return;
  box.dataset.bound = "1";
  const search = $("#labSearch");
  search?.addEventListener("input", () => {
    labFilter.q = search.value || "";
    rememberLabFilter();
    paintLabList();
  });
  $$("#labKindSwitch [data-lab-kind-filter]").forEach((btn) => {
    btn.onclick = () => {
      labFilter.kind = btn.dataset.labKindFilter || "all";
      rememberLabFilter();
      paintLabFilters();
      paintLabList();
    };
  });
  $("#labThisRule")?.addEventListener("click", () => {
    labFilter.thisRule = !labFilter.thisRule;
    rememberLabFilter();
    paintLabFilters();
    paintLabList();
  });
}

async function renderLab() {
  const experiments = await api("/api/lab/experiments").catch(() => []);
  const rows = await api("/api/simulations").catch(() => []);
  const questions = (experiments || []).map((exp) => {
    const n = (exp.attempts || exp.cells || []).length;
    const conc = questionConclusion(exp);
    return {
      kind: "question",
      id: exp.id,
      at: exp.updated_at || exp.created_at || "",
      title: exp.question || "Untitled question",
      question: exp.question || "Untitled question",
      meta: `${n} ${n === 1 ? "run" : "runs"}`,
      preview: conc.text,
    };
  });
  const fights = (rows || []).map((r) => ({
    kind: "fight",
    id: r.id,
    at: r.created_at || "",
    title: fightLabTitle(r),
    question: r.question || "Fight matchup",
    meta: [
      r.question || "",
      `${r.games} games · A win ${((r.win_rate_a || 0) * 100).toFixed(1)}%`,
    ].filter(Boolean).join(" · "),
    preview: insightPreview(r.learning),
    deck_a_id: r.deck_a_id,
    deck_b_id: r.deck_b_id,
    strategy_a: r.strategy_a,
    strategy_b: r.strategy_b,
    win_rate_a: r.win_rate_a,
  }));
  labCache = [...questions, ...fights].sort((a, b) => String(b.at).localeCompare(String(a.at)));
  if ($("#labSearch") && $("#labSearch").value !== labFilter.q) $("#labSearch").value = labFilter.q;
  bindLabFilters();
  paintLabFilters();
  paintLabList();
  const recalled = rememberedLab();
  if (recalled && labCache.some((item) => item.kind === recalled.kind && item.id === recalled.id)) {
    if (recalled.kind === "question") await openLabExperiment(recalled.id);
    else await openLabFight(recalled.id);
  }
}

async function rematchFight(simId) {
  setFightWatching(false);
  try {
    const rec = await api(`/api/simulations/${encodeURIComponent(simId)}`);
    const deckA = rec.decks?.a?.id;
    const deckB = rec.decks?.b?.id;
    if (!deckA || !deckB) {
      toast("That fight is missing a set.", "bad");
      return;
    }
    const da = (state.decks || []).find((d) => d.id === deckA);
    const db = (state.decks || []).find((d) => d.id === deckB);
    if (!da || !db) {
      toast("Those sets are no longer in this household.", "bad");
      return;
    }
    if (da.archived || db.archived) {
      toast("Those sets are archived and stay out of fights.", "bad");
      return;
    }
    const shared = deckRulePresets(da).filter((key) => deckRulePresets(db).includes(key));
    if (!shared.length) {
      toast("Those sets do not share a current rule.", "bad");
      return;
    }
    const wantRule = shared.includes(currentRule()) ? currentRule() : shared[0];
    const wantSize = wantRule === "s30" ? 30 : 60;
    if (cardCount(da) !== wantSize || cardCount(db) !== wantSize) {
      toast(`Each list needs ${wantSize} cards for this rule.`, "bad");
      return;
    }
    if (wantRule && wantRule !== currentRule()) await saveUserRule(wantRule);
    show("fight");
    clearFightSearch();
    fillFight();
    if ($("#deckA") && [...$("#deckA").options].some((o) => o.value === deckA)) $("#deckA").value = deckA;
    if ($("#deckB") && [...$("#deckB").options].some((o) => o.value === deckB)) $("#deckB").value = deckB;
    fillFight();
    if ($("#deckA")?.value !== deckA || $("#deckB")?.value !== deckB) {
      toast("Could not load that matchup into Fight.", "bad");
      return;
    }
    const recordedPlanId = (side) => {
      const raw = String(rec.strategy_ids?.[side] || "");
      if (!raw || raw.startsWith("{") || raw.startsWith("[")) return "";
      return raw;
    };
    const resolveStrat = (side) => {
      const deckId = $(side === "a" ? "#deckA" : "#deckB")?.value;
      const deck = (state.decks || []).find((d) => d.id === deckId);
      const recordedId = recordedPlanId(side);
      let play = recordedId
        ? (deckStrategies(deck).find((s) => s.id === recordedId) || null)
        : (deckStrategies(deck).find((s) => specsClose(s.spec, rec.strategies?.[side])) || null);
      if (!play && recordedId && !recordedId.startsWith("user:") && !isLibraryPlanId(recordedId)) {
        play = deckStrategies(deck).find((s) => s.name === recordedId) || null;
      }
      if (!recordedId && rec.strategies?.[side] && !play) {
        return { error: "That custom plan is not on this set." };
      }
      if (!play && recordedId && recordedId.startsWith("user:")) {
        play = savedStrategyView(
          (state.strategies || []).find((row) => row.id === recordedId && row.source === "user"),
          deck,
        );
      }
      if (!play && recordedId && !recordedId.startsWith("user:")) {
        play = libraryStrategyView(
          (state.strategies || []).find((row) => row.source === "library" && (row.id === recordedId || row.name === recordedId)),
          deck,
        );
      }
      if (recordedId && !play) return { error: "That recorded plan is no longer on this set." };
      return { play };
    };
    const resolvedA = resolveStrat("a");
    const resolvedB = resolveStrat("b");
    if (resolvedA.error || resolvedB.error) {
      toast(resolvedA.error || resolvedB.error, "bad");
      return;
    }
    const applyStrat = (side, play) => {
      const sel = $(side === "a" ? "#stratA" : "#stratB");
      if (play && sel) {
        const value = play.id || play.name;
        if (value && ![...sel.options].some((o) => o.value === value)) {
          const opt = document.createElement("option");
          opt.value = value;
          opt.textContent = play.name || value;
          sel.appendChild(opt);
        }
        if ([...sel.options].some((o) => o.value === value)) sel.value = value;
      }
    };
    applyStrat("a", resolvedA.play);
    applyStrat("b", resolvedB.play);
    resetArenaResult();
    rememberFight();
    paintArena();
    $("#main")?.scrollTo({ top: 0, behavior: REDUCE ? "auto" : "smooth" });
  } catch (err) {
    toast(err.message, "bad");
  }
}

async function openLabFight(simId) {
  stopReplay();
  rememberLab("fight", simId);
  paintLabList();
  try {
    const rec = await api(`/api/simulations/${simId}`);
    $("#labDetail").innerHTML = `<div class="row lab-detail-tools"><button type="button" class="ghost" id="closeLabReport">Close report</button></div>`
      + resultPanel(rec, { replayHtml: replayHtml(rec, "labReplay") })
      + (fightDecksPlayable(rec.decks?.a?.id, rec.decks?.b?.id) ? `<div class="panel"><button type="button" id="labRematch">Fight again</button></div>` : "")
      + `<div class="panel"><b>Sample game</b><p class="tiny">${(rec.sample_games?.[0]?.log || []).map((l) => esc(l)).join("<br>")}</p></div>`;
    bindReplay($("#labDetail"), "labReplay", rec);
    $("#labRematch")?.addEventListener("click", () => rematchFight(simId));
    $("#closeLabReport")?.addEventListener("click", () => closeLabReport());
    showLabDetail();
  } catch (err) {
    $("#labDetail").innerHTML = `<div class="panel">${esc(err.message)}</div>`;
    showLabDetail();
  }
}

function showLabDetail() {
  $("#labDetail")?.scrollIntoView({ behavior: REDUCE ? "auto" : "smooth", block: "start" });
}

function queryRateLine(queries) {
  const entries = Object.entries(queries || {});
  if (!entries.length) return "—";
  return entries.map(([key, value]) => `${esc(key)} ${(((Number(value) || 0) * 100).toFixed(1))}%`).join("<br>");
}

function stratLabel(spec) {
  if (!spec) return "";
  if (typeof spec === "string") return spec;
  return spec.name || "";
}

function deckDefaultPlanName(deckId) {
  const deck = (state.decks || []).find((d) => d.id === deckId);
  const plan = deckStrategies(deck).find((s) => s.default) || deckStrategies(deck)[0];
  return plan?.name || "";
}

function attemptPlanName(input, attempt, side) {
  const labeled = attempt?.strategy_labels?.[side];
  if (labeled) return labeled;
  const raw = input?.[`strategy_${side}`];
  if (raw) {
    const deck = (state.decks || []).find((d) => d.id === input?.[`deck_${side}_id`]);
    const plan = matchDeckPlan(deck, typeof raw === "string" ? raw : null, typeof raw === "object" ? raw : null);
    return plan?.name || stratLabel(raw);
  }
  return deckDefaultPlanName(input?.[`deck_${side}_id`]) || "deck default";
}

function attemptSetupHtml(input, attempt) {
  if (!input) return "";
  const sa = attemptPlanName(input, attempt, "a");
  const sb = attemptPlanName(input, attempt, "b");
  const bits = [`A ${esc(sa)} vs B ${esc(sb)}`];
  if (input.patch_a || input.patch_b) bits.push("deck patch");
  if (input.card_overlay || input.card_overlay_a || input.card_overlay_b) bits.push("card overlay");
  return `<details><summary>How this run was set up</summary><p class="tiny">${bits.join(" · ")}</p></details>`;
}

function attemptReportHtml(attempt, seed, games, exp) {
  const ran = attempt.win_rate_a != null;
  const a = Math.round((attempt.win_rate_a || 0) * 100);
  const b = Math.round((attempt.win_rate_b || 0) * 100);
  const t = Math.round((attempt.tie_rate || 0) * 100);
  const insights = (attempt.insights || []).map((line) => `<div class="insight">${esc(line)}</div>`).join("");
  const bar = ran
    ? `<div class="stat">${a}% / ${b}%</div>
       <p>A wins vs B wins · ${esc(games ?? "—")} games · seed ${esc(seed ?? "—")}</p>
       <div class="bar"><div class="a" style="width:${a}%"></div><div class="b" style="width:${b}%"></div><div class="t" style="width:${t}%"></div></div>`
    : `<p class="tiny">Not run yet.</p>`;
  const queries = ran ? `<p class="tiny">${queryRateLine(attempt.queries)}</p>` : "";
  const locked = exp?.locked_cell_id && String(exp.locked_cell_id) === String(attempt.id);
  const lockBtn = ran && exp?.id
    ? `<button type="button" class="secondary" data-lock-exp="${esc(exp.id)}" data-lock-cell="${esc(attempt.id)}">${locked ? "Locked" : "Lock this run"}</button>`
    : "";
  return `<div class="panel lab-attempt">
    <h4>${esc(attempt.title || "This run")}</h4>
    ${bar}
    ${insights ? `<p><b>What we learned</b></p>${insights}` : ""}
    ${queries}
    ${attemptSetupHtml(attempt.input, attempt)}
    ${lockBtn}
  </div>`;
}

function experimentReportHtml(exp) {
  const attempts = exp.attempts || [];
  const conc = questionConclusion(exp);
  const seed = exp.results?.seed ?? exp.seed;
  const games = exp.results?.games ?? exp.games;
  let conclusionNote = "";
  if (conc.from === "last-run") {
    conclusionNote = `<p class="tiny">From the last run — ask Combo Cub to rewrite it if that was wrong.</p>`;
  } else if (conc.from === "none") {
    conclusionNote = `<p class="tiny">No conclusion yet. Ask Combo Cub to write one after a run.</p>`;
  }
  const history = attempts.length
    ? attempts.map((attempt) => attemptReportHtml(attempt, seed, games, exp)).join("")
    : `<p class="tiny">No runs yet. Ask Combo Cub to add one, then run this.</p>`;
  return `
    <p><b>Conclusion</b></p>
    <div class="lab-conclusion">${esc(conc.text || "No conclusion yet.")}</div>
    ${conclusionNote}
    <p><b>What we tried</b></p>
    ${history}
  `;
}

async function openLabExperiment(expId) {
  stopReplay();
  rememberLab("question", expId);
  paintLabList();
  let exp;
  try {
    exp = await api(`/api/lab/experiments/${expId}`);
  } catch (err) {
    $("#labDetail").innerHTML = `<div class="panel">${esc(err.message)}</div>`;
    showLabDetail();
    return;
  }
  const ranBefore = (exp.attempts || []).some((attempt) => attempt.win_rate_a != null);
  const runLabel = ranBefore ? "Run this again" : "Run this";
  $("#labDetail").innerHTML = `
    <div class="row lab-detail-tools"><button type="button" class="ghost" id="closeLabReport">Close report</button></div>
    <div class="panel">
      <b>${esc(exp.question || "Untitled question")}</b>
      ${experimentReportHtml(exp)}
      <div class="row" style="margin-top:12px">
        <button type="button" data-run-exp="${esc(exp.id)}">${runLabel}</button>
      </div>
    </div>`;
  $("#closeLabReport")?.addEventListener("click", () => closeLabReport());
  showLabDetail();
  $("#labDetail [data-run-exp]")?.addEventListener("click", async (ev) => {
    const btn = ev.currentTarget;
    btn.disabled = true;
    btn.textContent = "Running…";
    try {
      const ran = await api(`/api/lab/experiments/${exp.id}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      await openLabExperiment(ran.id);
      renderLab();
    } catch (err) {
      btn.disabled = false;
      btn.textContent = runLabel;
      $("#labDetail").insertAdjacentHTML("beforeend", `<div class="panel">${esc(err.message)}</div>`);
    }
  });
  $$("#labDetail [data-lock-cell]").forEach((btn) => {
    btn.addEventListener("click", async (ev) => {
      const lockBtn = ev.currentTarget;
      lockBtn.disabled = true;
      try {
        await api(`/api/lab/experiments/${lockBtn.dataset.lockExp}/lock`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ cell_id: lockBtn.dataset.lockCell }),
        });
        state.strategies = await api("/api/strategies");
        state.decks = await api("/api/decks");
        fillFight();
        await openLabExperiment(exp.id);
        renderLab();
      } catch (err) {
        lockBtn.disabled = false;
        $("#labDetail").insertAdjacentHTML("beforeend", `<div class="panel">${esc(err.message)}</div>`);
      }
    });
  });
}

let lightboxOpener = null;
function openLightbox(src, name) {
  lightboxOpener = document.activeElement;
  $("#lightboxImg").src = src;
  $("#lightboxImg").alt = name;
  $("#lightboxCap").textContent = name;
  $("#lightbox").classList.remove("hidden");
  $("#lightboxClose")?.focus();
}
function closeLightbox() {
  if ($("#lightbox").classList.contains("hidden")) return;
  $("#lightbox").classList.add("hidden");
  if (lightboxOpener && typeof lightboxOpener.focus === "function") lightboxOpener.focus();
  lightboxOpener = null;
}
$("#lightboxClose").onclick = () => closeLightbox();
$("#lightbox").addEventListener("click", (e) => {
  if (e.target.id === "lightbox") closeLightbox();
});

["deckA", "deckB"].forEach((id) => {
  $(`#${id}`)?.addEventListener("change", () => {
    resetArenaResult();
    fillFight();
  });
});
["stratA", "stratB"].forEach((id) => {
  $(`#${id}`)?.addEventListener("change", () => {
    resetArenaResult();
    rememberFight();
    paintArena();
  });
});
$("#swapFight")?.addEventListener("click", () => swapFightSides());
$("#games")?.addEventListener("change", () => rememberGames());
$("#simQuestion")?.addEventListener("change", () => rememberQuestion());
$("#simQuestion")?.addEventListener("input", () => rememberQuestion());

$("#userRule")?.addEventListener("change", () => {
  const preset = $("#userRule").value;
  saveUserRule(preset).catch((err) => {
    toast(err.message, "bad");
    syncRulePreset(state.rules);
  });
});

async function saveUserRule(preset) {
  const saved = await api("/api/me/rule", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ preset }),
  });
  state.user = { ...(state.user || {}), ...saved };
  const match = (state.rulePresets || []).find((p) => p.preset === saved.rule_preset);
  if (match) paintRules(match);
  fillFight();
  fillAddToSet($("#addToSet")?.value);
  fillViewSet($("#viewSet")?.value);
  renderDecks();
  renderArchive();
  renderCollection();
  resetArenaResult();
  paintArena();
}

$("#accountEmail")?.addEventListener("click", (e) => {
  e.stopPropagation();
  toggleSettings();
});
document.addEventListener("click", (e) => {
  const box = $("#accountBox");
  if (box && box.contains(e.target)) return;
  closeSettings();
}, true);

$("#sfxToggle").onclick = () => {
  sfx.on = !sfx.on;
  try { localStorage.setItem(SFX_STORE, sfx.on ? "1" : "0"); } catch { /* private mode */ }
  paintSfx();
  ping("click");
};

let brandHits = 0;
$("#brandTap").onclick = () => {
  brandHits += 1;
  if (brandHits < 5) return;
  brandHits = 0;
  document.body.classList.toggle("shiny");
  try {
    localStorage.setItem(SHINY_STORE, document.body.classList.contains("shiny") ? "1" : "0");
  } catch { /* private mode */ }
  toast(document.body.classList.contains("shiny") ? "Shiny mode" : "Stadium lights normal");
};

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (!$("#cardSheet")?.classList.contains("hidden")) {
      closeCardSheet();
      return;
    }
    const lightboxOpen = !$("#lightbox")?.classList.contains("hidden");
    closeLightbox();
    if (lightboxOpen) return;
    if (settingsOpen()) {
      closeSettings();
      return;
    }
    if (document.body.classList.contains("agent-open")) {
      if (agentSplitAllowed() && document.body.classList.contains("agent-full")) {
        document.body.classList.remove("agent-full");
        paintAgentChrome();
      } else {
        shrinkAgent();
      }
    }
    return;
  }
  if (e.target && /input|textarea|select/i.test(e.target.tagName)) return;
  const map = { 1: "cards", 2: "decks", 3: "fight", 4: "lab" };
  if (map[e.key]) show(map[e.key]);
});

function padLang() {
  try {
    return localStorage.getItem(PAD_LANG_STORE) === "en" ? "en" : "zh-hans";
  } catch {
    return "zh-hans";
  }
}

function padList(preferred, fallback) {
  return preferred && preferred.length ? preferred : (fallback || []);
}

function padFields(entry) {
  const en = padLang() === "en";
  return {
    name: en ? (entry.name_en || entry.name || "") : (entry.name || entry.name_en || ""),
    other: en
      ? (entry.name && entry.name !== (entry.name_en || entry.name) ? entry.name : "")
      : (entry.name_en && entry.name_en !== (entry.name || entry.name_en) ? entry.name_en : ""),
    category: en ? (entry.category_en || entry.category || "") : (entry.category || ""),
    flavor: en ? (entry.flavor_en || "") : (entry.flavor || ""),
    types: padList(en ? entry.types_en : entry.types, entry.types),
    abilities: padList(en ? entry.abilities_en : entry.abilities, entry.abilities),
    speech: en ? (entry.speech_en || entry.speech_text || "") : (entry.speech_text || ""),
  };
}

function setPadMode(mode) {
  const device = $("#padDevice");
  if (!device) return;
  const next = mode === "card" ? "card" : "pokemon";
  device.dataset.mode = next;
  $("#padModePokemon")?.setAttribute("aria-pressed", next === "pokemon" ? "true" : "false");
  $("#padModeCard")?.setAttribute("aria-pressed", next === "card" ? "true" : "false");
  const query = $("#padQuery");
  if (query) {
    query.placeholder = next === "card" ? "Pikachu, Nest Ball, Water Energy…" : "皮卡丘, Pikachu, 25";
  }
  $("#padCamera")?.setAttribute("aria-label", next === "card" ? "Scan photo" : "Photo");
  if (next === "card") {
    parkCardsPanel($("#cardsHost"));
    renderCollection();
    const card = $("#addName");
    if (query && card && card.value !== query.value) {
      card.value = query.value;
      card.dispatchEvent(new Event("input", { bubbles: true }));
    } else if (cardCategory() === "dual") {
      runCardSearch(card?.value || "");
    }
  } else if (query?.value.trim()) {
    searchPad(query.value);
  } else if (!padEntry && !padListRows) {
    showPadCatalog();
  }
}

let padSpeaking = false;
let padSeq = 0;
let padEntry = null;
let padListRows = null;
let padBackRows = null;
let padCatalog = null;
let padScroll = 0;

function stopPadSpeech() {
  if (window.speechSynthesis) speechSynthesis.cancel();
  padSpeaking = false;
}

function clearPadScreen() {
  stopPadSpeech();
  padEntry = null;
  padListRows = null;
  padBackRows = null;
  const glass = $("#padGlass");
  if (glass) glass.hidden = false;
  const idle = $("#padIdle");
  const img = $("#padSprite");
  if (idle) idle.hidden = false;
  if (img) {
    img.hidden = true;
    img.removeAttribute("src");
  }
  const box = $("#padReadout");
  if (box) box.innerHTML = "";
  const device = $("#padDevice");
  if (device) {
    delete device.dataset.speech;
    delete device.dataset.cry;
  }
  const cry = $("#padCry");
  if (cry) cry.removeAttribute("src");
  const hits = $("#padHits");
  if (hits) {
    hits.hidden = true;
    hits.innerHTML = "";
    hits.classList.remove("pad-dex");
  }
  paintPadBack(false);
}

function renderPadEntry(entry) {
  if (!entry) return;
  padEntry = entry;
  padListRows = null;
  stopPadSpeech();
  const fields = padFields(entry);
  const glass = $("#padGlass");
  if (glass) glass.hidden = false;
  const idle = $("#padIdle");
  const img = $("#padSprite");
  if (idle) idle.hidden = true;
  if (img) {
    img.hidden = false;
    img.alt = fields.name || "";
    img.src = entry.artwork_url || entry.animation_url || "";
  }
  const box = $("#padReadout");
  if (box) {
    const sep = padLang() === "en" ? ", " : "、";
    const types = (fields.types || []).join(sep);
    const abilities = (fields.abilities || []).join(sep);
    const other = fields.other ? `<p>${esc(fields.other)}</p>` : "";
    box.innerHTML = `<b>#${esc(entry.id)} ${esc(fields.name || "")}</b>
      ${other}
      <p>${esc(types)} ${esc(fields.category || "")}</p>
      <p>${esc(entry.height_m)} m · ${esc(entry.weight_kg)} kg · ${esc(abilities)}</p>
      <p>${esc(fields.flavor || "")}</p>`;
  }
  const device = $("#padDevice");
  if (device) {
    device.dataset.speech = fields.speech || "";
    device.dataset.cry = entry.cry_url || "";
  }
  const cry = $("#padCry");
  if (cry) {
    if (entry.cry_url) cry.src = entry.cry_url;
    else cry.removeAttribute("src");
  }
  const hits = $("#padHits");
  const scroller = $("#main");
  if (scroller && hits && !hits.hidden) padScroll = scroller.scrollTop;
  if (scroller) scroller.scrollTop = 0;
  if (hits) {
    hits.hidden = true;
    hits.innerHTML = "";
  }
  paintPadBack(true);
}

function paintPadBack(show) {
  const back = $("#padBack");
  if (!back) return;
  back.hidden = !show;
  if (!show) return;
  const en = padLang() === "en";
  const fromList = padBackRows && padBackRows !== padCatalog;
  back.textContent = fromList ? (en ? "Back" : "返回") : (en ? "Pokédex" : "图鉴");
}

function renderPadList(results, kind) {
  const hits = $("#padHits");
  if (!hits) return;
  stopPadSpeech();
  padListRows = results || [];
  padBackRows = padListRows;
  padEntry = null;
  const device = $("#padDevice");
  if (device) {
    delete device.dataset.speech;
    delete device.dataset.cry;
  }
  const cry = $("#padCry");
  if (cry) cry.removeAttribute("src");
  const dex = kind === "dex";
  hits.classList.toggle("pad-dex", dex);
  const glass = $("#padGlass");
  if (glass) glass.hidden = true;
  paintPadBack(false);
  const box = $("#padReadout");
  if (box) box.innerHTML = "";
  hits.hidden = false;
  const en = padLang() === "en";
  hits.innerHTML = (results || []).map((row) => {
    const primary = en ? (row.name_en || row.name || row.id) : (row.name || row.name_en || row.id);
    const secondary = en
      ? (row.name && row.name !== primary ? row.name : "")
      : (row.name_en && row.name_en !== primary ? row.name_en : "");
    const thumb = row.thumb_url
      ? `<img src="${esc(row.thumb_url)}" alt="" loading="lazy" decoding="async" />`
      : "";
    const label = dex
      ? `<b>#${esc(String(row.id).padStart(4, "0"))}</b><small>${esc(primary)}</small>`
      : `<b>${esc(primary)}</b><small>${esc(secondary)}</small>`;
    return `<button type="button" class="pad-hit" data-pad-id="${esc(row.id)}">${thumb}<span>${label}</span></button>`;
  }).join("");
  hits.querySelectorAll("[data-pad-id]").forEach((b) => {
    b.onclick = () => openPadId(b.dataset.padId);
  });
  const scroller = $("#main");
  if (scroller) scroller.scrollTop = 0;
}

function showPadCatalog() {
  if ($("#padDevice")?.dataset.mode === "card") return;
  if ($("#padQuery")?.value.trim()) return;
  const seq = ++padSeq;
  if (padCatalog) {
    renderPadList(padCatalog, "dex");
    return;
  }
  clearPadScreen();
  api("/api/pad/dex").then((data) => {
    if (seq !== padSeq) return;
    if ($("#padQuery")?.value.trim() || $("#padDevice")?.dataset.mode === "card") return;
    padCatalog = data.results || [];
    renderPadList(padCatalog, "dex");
  }).catch(() => {
    if (seq !== padSeq) return;
  });
}

function backPad() {
  const y = padScroll;
  const query = $("#padQuery");
  const fromList = padBackRows && padBackRows !== padCatalog;
  if (fromList) {
    renderPadList(padBackRows);
  } else {
    if (query) query.value = "";
    showPadCatalog();
  }
  const scroller = $("#main");
  if (scroller) scroller.scrollTop = y;
}

async function openPadId(id) {
  const seq = ++padSeq;
  try {
    const data = await api(`/api/pad/species/${encodeURIComponent(id)}`);
    if (seq !== padSeq) return;
    renderPadEntry(data.entry);
  } catch (err) {
    if (seq !== padSeq) return;
    const hits = $("#padHits");
    if (hits) {
      hits.hidden = true;
      hits.innerHTML = "";
    }
    const box = $("#padReadout");
    if (box) box.textContent = "没找到。";
  }
}

async function searchPad(query) {
  const text = (query || "").trim();
  if (!text) {
    showPadCatalog();
    return;
  }
  const seq = ++padSeq;
  try {
    const data = await api(`/api/pad/species?q=${encodeURIComponent(text)}`);
    if (seq !== padSeq) return;
    if (data.match === "many") {
      clearPadScreen();
      renderPadList(data.results);
    } else {
      padBackRows = null;
      renderPadEntry(data.entry);
    }
  } catch (err) {
    if (seq !== padSeq) return;
    clearPadScreen();
    const box = $("#padReadout");
    if (box) box.textContent = "没找到。";
  }
}

function togglePadSpeech() {
  const text = $("#padDevice")?.dataset.speech || "";
  if (!window.speechSynthesis) return;
  if (padSpeaking) {
    speechSynthesis.cancel();
    padSpeaking = false;
    return;
  }
  if (!text) return;
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "zh-CN";
  if (padLang() === "en") utter.lang = "en-US";
  utter.onend = () => { padSpeaking = false; };
  padSpeaking = true;
  speechSynthesis.cancel();
  speechSynthesis.speak(utter);
  const cry = $("#padCry");
  if (cry && cry.getAttribute("src")) cry.play().catch(() => {});
}

let padTimer = 0;
$("#padQuery")?.addEventListener("input", () => {
  clearTimeout(padTimer);
  const value = $("#padQuery").value;
  if ($("#padDevice")?.dataset.mode === "card") {
    const card = $("#addName");
    if (card && card.value !== value) {
      card.value = value;
      card.dispatchEvent(new Event("input", { bubbles: true }));
    }
    return;
  }
  padTimer = setTimeout(() => searchPad(value), 250);
});
$("#padQuery")?.addEventListener("keydown", (e) => {
  if ($("#padDevice")?.dataset.mode !== "card" || e.key !== "Enter") return;
  e.preventDefault();
  $("#addCard")?.click();
});
$("#padSpeak")?.addEventListener("click", togglePadSpeech);
$("#padBack")?.addEventListener("click", backPad);
const padLangSelect = $("#padLang");
if (padLangSelect) {
  padLangSelect.value = padLang();
  padLangSelect.addEventListener("change", () => {
    try { localStorage.setItem(PAD_LANG_STORE, padLangSelect.value === "en" ? "en" : "zh-hans"); } catch { /* private mode */ }
    const y = $("#main")?.scrollTop || 0;
    if (padEntry) renderPadEntry(padEntry);
    else if (padListRows) renderPadList(padListRows, $("#padHits")?.classList.contains("pad-dex") ? "dex" : "");
    if (!padEntry && $("#main")) $("#main").scrollTop = y;
  });
}

async function searchPadPhoto(file) {
  const seq = ++padSeq;
  const fd = new FormData();
  fd.append("file", file);
  try {
    const data = await api("/api/pad/photo", { method: "POST", body: fd });
    if (seq !== padSeq) return;
    if (data.match === "many") {
      clearPadScreen();
      renderPadList(data.results);
      return;
    }
    if (data.match === "one" && data.entry) {
      padBackRows = null;
      renderPadEntry(data.entry);
      return;
    }
    clearPadScreen();
    const box = $("#padReadout");
    if (box) box.textContent = "没找到。";
  } catch (err) {
    if (seq !== padSeq) return;
    clearPadScreen();
    const box = $("#padReadout");
    if (box) box.textContent = "没找到。";
  }
}

$("#padPhoto")?.addEventListener("change", async (e) => {
  const file = e.target.files?.[0];
  e.target.value = "";
  if (!file) return;
  await searchPadPhoto(file);
});
$("#padCamera")?.addEventListener("click", () => {
  const cardMode = $("#padDevice")?.dataset.mode === "card";
  $(cardMode ? "#findScan" : "#padPhoto")?.click();
});

$$("[data-pad-mode]").forEach((b) => {
  b.onclick = () => setPadMode(b.dataset.padMode);
});

$$(".nav button").forEach((b) => b.onclick = () => show(b.dataset.view));
boot().catch((err) => {
  console.error(err);
  toast("Could not load the stadium.");
});
