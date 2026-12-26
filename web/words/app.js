"use strict";

// A static flashcard page: no framework, no build step.
// Progress lives in localStorage, keyed by sense (card) id; it may be lost.

const STORAGE_KEY = "ite-rapa-nui:progress:v1";
const SETTINGS_KEY = "ite-rapa-nui:settings:v1";
const LANGUAGES = [
  ["en", "English"],
  ["es", "Español"],
];
const THEMES = ["system", "light", "dark"];
const DIRECTIONS = ["rap-to-gloss", "gloss-to-rap"];
const LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"];
// The topic entry that stands for the cards with no topic, in the stored list and the checkbox value.
const NO_TOPIC = "";
const DEFAULT_SETTINGS = {
  theme: "system",
  direction: "rap-to-gloss",
  languages: LANGUAGES.map(([code]) => code), // the glosses shown, at least one
  excludedLevels: [], // the levels switched off; one the data gains later starts on
  excludedTopics: [], // the topics switched off, NO_TOPIC for the cards with none
};

const state = {
  data: null,
  cardsById: new Map(),
  sentencesById: new Map(),
  view: "cards",
  currentId: null,
  flipped: false,
  progress: loadProgress(),
  settings: loadSettings(),
  conversationId: null,
  shown: 1, // lines of the conversation shown so far
  translated: new Set(), // sentence ids whose translation is open
  fromConversation: false, // a card opened from a word of the conversation
};

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === null || value === undefined || value === false) {
      continue;
    }
    node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children) {
    node.append(child);
  }
  return node;
}

// Rapa Nui text is marked lang="rap" so screen readers and fonts treat it right.
function rap(text, tag = "span", attrs = {}) {
  return el(tag, { lang: "rap", ...attrs }, text);
}

function $(id) {
  return document.getElementById(id);
}

function loadProgress() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

function saveProgress() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.progress));
  } catch {
    // storage may be full or blocked; progress is not important
  }
}

// Each field of the stored settings falls back to its default when missing or unknown.
function loadSettings() {
  let stored = null;
  try {
    stored = JSON.parse(localStorage.getItem(SETTINGS_KEY));
  } catch {
    // unreadable or blocked: use the defaults
  }
  if (stored === null || typeof stored !== "object") {
    stored = {};
  }
  const known = LANGUAGES.map(([code]) => code);
  const languages = Array.isArray(stored.languages)
    ? known.filter((code) => stored.languages.includes(code))
    : [];
  return {
    theme: THEMES.includes(stored.theme) ? stored.theme : DEFAULT_SETTINGS.theme,
    direction: DIRECTIONS.includes(stored.direction) ? stored.direction : DEFAULT_SETTINGS.direction,
    languages: languages.length > 0 ? languages : [...DEFAULT_SETTINGS.languages],
    // The raw stored lists; resolveFilters() checks them against the data.
    // Settings saved with the first filters kept `levels` and `topics` (the values that were on):
    // those fields are ignored, so such a browser starts with everything on.
    excludedLevels: Array.isArray(stored.excludedLevels) ? stored.excludedLevels : [],
    excludedTopics: Array.isArray(stored.excludedTopics) ? stored.excludedTopics : [],
  };
}

function saveSettings() {
  try {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(state.settings));
  } catch {
    // storage may be full or blocked; the settings last until the page closes
  }
}

// The languages whose glosses are shown, in the order of LANGUAGES.
function shownLanguages() {
  return LANGUAGES.filter(([code]) => state.settings.languages.includes(code));
}

// No data-theme means follow the system: the CSS media query decides.
function applyTheme() {
  if (state.settings.theme === "system") {
    delete document.documentElement.dataset.theme;
  } else {
    document.documentElement.dataset.theme = state.settings.theme;
  }
}

// ---------- filters ----------

// The topics a card can be filtered by: those in the data, sorted, then the "no topic" entry.
function knownTopics() {
  const topics = new Set(state.data.cards.flatMap((card) => card.topics));
  return [...[...topics].sort(), NO_TOPIC];
}

// Settle the stored filters against the data, once it is loaded.
// The settings store what is switched off, so a level or topic the data gains later starts on.
// A value the data does not have is dropped, and a missing list means nothing is off.
function resolveFilters() {
  const { excludedLevels, excludedTopics } = state.settings;
  state.settings.excludedLevels = LEVELS.filter((l) => excludedLevels.includes(l));
  state.settings.excludedTopics = knownTopics().filter((t) => excludedTopics.includes(t));
}

// A card matches when its level is selected and one of its topics is,
// or it has no topic and "No topic" is selected.
// A card with a null level is a hidden bucket that always matches; no card has one today.
function cardMatches(card) {
  const { excludedLevels, excludedTopics } = state.settings;
  const levelOk = card.cefr_level === null || !excludedLevels.includes(card.cefr_level);
  const topicOk =
    card.topics.length === 0
      ? !excludedTopics.includes(NO_TOPIC)
      : card.topics.some((t) => !excludedTopics.includes(t));
  return levelOk && topicOk;
}

// ---------- cards ----------

// The id of the next card among the matching ones, or null when none matches.
function pickNext() {
  const cards = state.data.cards.filter(cardMatches);
  if (cards.length === 0) {
    return null;
  }
  const weights = cards.map((card) => {
    if (cards.length > 1 && card.id === state.currentId) {
      return 0;
    }
    const entry = state.progress[card.id];
    if (!entry || entry.seen === 0) {
      return 3;
    }
    return entry.last === "again" ? 2 : 1;
  });
  const total = weights.reduce((sum, weight) => sum + weight, 0);
  let roll = Math.random() * total;
  for (let i = 0; i < cards.length; i += 1) {
    roll -= weights[i];
    if (roll < 0) {
      return cards[i].id;
    }
  }
  return cards[0].id;
}

function showCard(id, flipped) {
  state.currentId = id;
  state.flipped = flipped;
  renderCard();
}

function answer(knew) {
  if (state.view !== "cards" || !state.currentId) { // no card when none matches the filters
    return;
  }
  const entry = state.progress[state.currentId] ?? { seen: 0, known: 0, last: null };
  entry.seen += 1;
  if (knew) {
    entry.known += 1;
  }
  entry.last = knew ? "knew" : "again";
  setFromConversation(false); // the drill moves on: the next card is not from the conversation
  state.progress[state.currentId] = entry;
  saveProgress();
  showCard(pickNext(), false);
}

function flip() {
  if (state.view !== "cards" || !state.currentId) {
    return;
  }
  state.flipped = !state.flipped;
  renderCard();
}

function glossBlock(card) {
  const block = el("div", { class: "answer" });
  for (const [code, label] of shownLanguages()) {
    const entry = card.glosses[code];
    if (!entry.lead && entry.others.length === 0) {
      continue;
    }
    block.append(el("div", { class: "lang" }, label));
    if (entry.lead) {
      block.append(el("p", { class: "lead", lang: code }, entry.lead));
    }
    if (entry.others.length > 0) {
      block.append(el("p", { class: "others", lang: code }, `Also: ${entry.others.join(", ")}`));
    }
  }
  return block;
}

function rapBlock(card) {
  const block = el("div", { class: "answer" });
  block.append(rap(card.text, "p", { class: "prompt" }));
  if (card.ipa) {
    block.append(el("p", { class: "meta" }, card.ipa));
  }
  return block;
}

function renderCard() {
  const card = state.cardsById.get(state.currentId);
  const root = $("card");
  root.replaceChildren();
  for (const id of ["again", "knew"]) {
    $(id).disabled = !card;
  }
  // The card itself flips: a button while there is a card, plain text around the empty message.
  root.classList.toggle("flippable", Boolean(card));
  if (card) {
    root.setAttribute("role", "button");
    root.setAttribute("tabindex", "0");
    root.setAttribute("aria-expanded", String(state.flipped));
  } else {
    root.removeAttribute("role");
    root.removeAttribute("tabindex");
    root.removeAttribute("aria-expanded");
  }
  if (!card) {
    const settings = el("button", { type: "button", id: "open-settings", class: "secondary" }, "Open Settings");
    settings.addEventListener("click", () => {
      setFromConversation(false);
      setView("settings");
    });
    root.append(el("p", {}, "No cards match your filters."), settings);
    renderStats();
    return;
  }
  const toGloss = state.settings.direction === "rap-to-gloss";

  if (toGloss) {
    root.append(rap(card.text, "p", { class: "prompt" }));
    if (card.ipa) {
      root.append(el("p", { class: "meta" }, card.ipa));
    }
  } else {
    for (const [code, lead] of promptGlosses(card)) {
      root.append(el("p", { class: "prompt", lang: code }, lead));
    }
  }
  if (card.part_of_speech) {
    root.append(el("p", { class: "meta" }, card.part_of_speech));
  }
  if (state.flipped) {
    root.append(toGloss ? glossBlock(card) : rapBlock(card));
    if (toGloss === false) {
      root.append(glossOthers(card));
    }
    const tags = [card.cefr_level, ...card.topics].filter(Boolean).join(" · ");
    if (tags) {
      root.append(el("p", { class: "tags" }, tags));
    }
    root.append(el("p", { class: "sources" }, `Sources: ${card.sources.join(", ")}`));
  } else {
    root.append(el("p", { class: "tap-hint" }, "Tap to see the answer"));
  }
  if (card.origin === "ai_generated") {
    root.append(el("span", { class: "badge" }, "AI generated"));
  }

  renderStats();
}

// The lead glosses of the shown languages, as [code, text] pairs.
// A card with none in them falls back to every language, so the prompt is never empty.
function promptGlosses(card) {
  const leads = (languages) =>
    languages.map(([code]) => [code, card.glosses[code].lead]).filter(([, lead]) => lead);
  const shown = leads(shownLanguages());
  return shown.length > 0 ? shown : leads(LANGUAGES);
}

// The other glosses of a card shown from the Rapa Nui side of the answer.
function glossOthers(card) {
  const parts = [];
  for (const [code] of shownLanguages()) {
    const others = card.glosses[code].others;
    if (others.length > 0) {
      parts.push(`${code}: ${others.join(", ")}`);
    }
  }
  return el("p", { class: "others" }, parts.length > 0 ? `Also: ${parts.join("; ")}` : "");
}

function renderStats() {
  const cards = state.data.cards;
  const entries = cards.map((card) => state.progress[card.id]);
  const seen = entries.filter((entry) => entry && entry.seen > 0).length;
  const known = entries.filter((entry) => entry && entry.last === "knew").length;
  $("stats").textContent = `Seen ${seen} of ${cards.length} cards, ${known} marked "knew it" last time`;
}

// ---------- conversation ----------

function currentConversation() {
  return state.data.conversations.find((conv) => conv.id === state.conversationId);
}

function selectConversation(id) {
  state.conversationId = id;
  state.shown = 1;
  state.translated.clear();
  renderConversation();
}

// A card opened from a word adds a browser history entry,
// so the browser back button and the "Back" link return to the conversation.
function openCard(id) {
  history.replaceState({ view: "conversation" }, ""); // the entry to come back to
  history.pushState({ view: "cards", fromConversation: true }, "");
  setFromConversation(true);
  setView("cards");
  showCard(id, true);
}

function setFromConversation(value) {
  state.fromConversation = value;
  $("back-row").hidden = !value;
}

function backToConversation() {
  if (history.state?.fromConversation) {
    history.back(); // popstate shows the conversation
  } else {
    setFromConversation(false);
    setView("conversation");
  }
}

function onPopState(event) {
  const fromConversation = Boolean(event.state?.fromConversation);
  setFromConversation(fromConversation);
  setView(event.state?.view ?? "conversation");
}

function wordButtons(sentence) {
  const words = el("div", { class: "words" });
  const seen = new Set();
  for (const lemmaId of sentence.lemma_ids) {
    const cardId = sentence.word_cards[lemmaId];
    if (!cardId || seen.has(lemmaId)) {
      continue;
    }
    seen.add(lemmaId);
    const card = state.cardsById.get(cardId);
    const button = el("button", { type: "button" });
    button.append(rap(card.text));
    button.addEventListener("click", () => openCard(cardId));
    words.append(button);
  }
  return words;
}

function turnItem(turn, speakers) {
  const sentence = state.sentencesById.get(turn.sentence_id);
  const item = el("li", { class: `turn speaker-${speakers.indexOf(turn.speaker) % 2}` });
  item.append(el("p", { class: "speaker" }, `Speaker ${turn.speaker}`));
  const open = state.translated.has(sentence.id);
  const line = el("button", { type: "button", class: "line", "aria-expanded": String(open) });
  line.append(rap(sentence.text));
  line.addEventListener("click", () => {
    if (state.translated.has(sentence.id)) {
      state.translated.delete(sentence.id);
    } else {
      state.translated.add(sentence.id);
    }
    renderConversation();
  });
  item.append(line);
  if (open) {
    for (const [code, label] of LANGUAGES) {
      const text = sentence.translations[code];
      if (text) {
        item.append(el("p", { class: "translation", lang: code }, `${label}: ${text}`));
      }
    }
  }
  item.append(wordButtons(sentence));
  if (sentence.origin === "ai_generated") {
    item.append(el("span", { class: "badge" }, "AI generated"));
  }
  return item;
}

// A conversation title with its level, e.g. "Greeting · A1".
function titleWithLevel(conv) {
  return conv.cefr_level ? `${conv.title} · ${conv.cefr_level}` : conv.title;
}

function renderConversation() {
  const conversations = state.data.conversations;
  const picker = $("conv-picker");
  picker.replaceChildren();
  if (conversations.length === 0) {
    $("conv-turns").replaceChildren();
    picker.append(el("p", {}, "No conversation yet."));
    $("conv-next").hidden = true;
    $("conv-restart").hidden = true;
    return;
  }
  if (conversations.length > 1) {
    for (const conv of conversations) {
      const button = el("button", { type: "button", "aria-pressed": String(conv.id === state.conversationId) }, titleWithLevel(conv));
      button.addEventListener("click", () => selectConversation(conv.id));
      picker.append(button, " ");
    }
  } else {
    picker.append(el("p", { class: "meta" }, titleWithLevel(conversations[0])));
  }
  const conv = currentConversation();
  const speakers = [...new Set(conv.turns.map((turn) => turn.speaker))];
  const list = $("conv-turns");
  list.replaceChildren(
    ...conv.turns.slice(0, state.shown).map((turn) => turnItem(turn, speakers)),
  );
  const done = state.shown >= conv.turns.length;
  $("conv-next").disabled = done;
  $("conv-next").textContent = done ? "End of conversation" : "Next line";
}

function nextTurn() {
  const conv = currentConversation();
  if (state.view === "conversation" && conv && state.shown < conv.turns.length) {
    state.shown += 1;
    renderConversation();
  }
}

// ---------- sources ----------

function renderAbout() {
  const root = $("about");
  const data = state.data;
  root.replaceChildren();
  root.append(el("p", {}, "The words, glosses, sentences and conversations come from these sources."));
  const list = el("ul");
  for (const source of data.sources) {
    const item = el("li");
    const title = source.url ? el("a", { href: source.url, rel: "noopener" }, source.title) : el("span", {}, source.title);
    item.append(title, ` (${source.id}), license ${source.license}`);
    list.append(item);
  }
  root.append(list);

  const ai = {
    cards: data.cards.filter((card) => card.origin === "ai_generated").length,
    sentences: data.sentences.filter((s) => s.origin === "ai_generated").length,
    conversations: data.conversations.filter((c) => c.origin === "ai_generated").length,
  };
  root.append(
    el("h3", {}, "AI generated content"),
    el(
      "p",
      {},
      `Rows made with an AI model carry the mark "AI generated": ${ai.cards} of ${data.cards.length} cards ` +
        `(a gloss, such as a Spanish one, is AI generated), ${ai.sentences} of ${data.sentences.length} sentences ` +
        `and ${ai.conversations} of ${data.conversations.length} conversations. ` +
        "Only rows marked accepted in the data are built into this page.",
    ),
    el("h3", {}, "Licenses"),
    el("p", {}, `The data is under ${data.data_license}, as the Wiktionary content it draws on requires.`),
    el("p", {}, "The code is under the MIT License."),
  );
}

// ---------- settings ----------

function renderSettings() {
  const { theme, direction, languages, excludedLevels, excludedTopics } = state.settings;
  for (const input of document.querySelectorAll('input[name="theme"]')) {
    input.checked = input.value === theme;
  }
  for (const input of document.querySelectorAll('input[name="direction"]')) {
    input.checked = input.value === direction;
  }
  for (const input of document.querySelectorAll('input[name="lang"]')) {
    input.checked = languages.includes(input.value);
    input.disabled = input.checked && languages.length === 1; // the last one stays on
  }
  for (const input of document.querySelectorAll('input[name="level"]')) {
    input.checked = !excludedLevels.includes(input.value);
  }
  for (const input of document.querySelectorAll('input[name="topic"]')) {
    input.checked = !excludedTopics.includes(input.value);
  }
  const matching = state.data.cards.filter(cardMatches).length;
  $("match-count").textContent = `${matching} of ${state.data.cards.length} cards match`;
}

// One checkbox per value in `known`, labelled with the number of cards it holds.
// A change stores the unchecked values, in the order of `known`.
function buildFilterOptions(groupId, name, known, labelOf, countOf) {
  const group = $(groupId);
  for (const value of known) {
    const input = el("input", { type: "checkbox", name, value });
    input.addEventListener("change", () => {
      const field = name === "level" ? "excludedLevels" : "excludedTopics";
      state.settings[field] = known.filter((v) => (v === value ? !input.checked : state.settings[field].includes(v)));
      changeFilters();
    });
    group.append(el("label", {}, input, ` ${labelOf(value)} (${countOf(value)})`));
  }
}

function buildFilterGroups() {
  const cards = state.data.cards;
  buildFilterOptions(
    "level-options",
    "level",
    LEVELS,
    (level) => level,
    (level) => cards.filter((card) => card.cefr_level === level).length,
  );
  buildFilterOptions(
    "topic-options",
    "topic",
    knownTopics(),
    (topic) => (topic === NO_TOPIC ? "No topic" : topic),
    (topic) => cards.filter((card) => (topic === NO_TOPIC ? card.topics.length === 0 : card.topics.includes(topic))).length,
  );
}

// The language checkboxes come from LANGUAGES, the one list of glosses.
function buildLanguageOptions() {
  const group = $("language-options");
  for (const [code, label] of LANGUAGES) {
    const input = el("input", { type: "checkbox", name: "lang", value: code });
    input.addEventListener("change", () => {
      const next = LANGUAGES.map(([lang]) => lang).filter((lang) =>
        lang === code ? input.checked : state.settings.languages.includes(lang),
      );
      if (next.length > 0) {
        state.settings.languages = next;
      }
      changeSettings();
    });
    group.append(el("label", {}, input, ` ${label}`));
  }
}

// Save the settings and bring the page and the Settings controls in line with them.
function changeSettings() {
  saveSettings();
  applyTheme();
  renderSettings();
  redrawCard();
}

// Redraw the card, or the empty message; there is nothing to draw without cards.
function redrawCard() {
  if (state.data.cards.length > 0) {
    renderCard();
  }
}

// A filter changed: when the card on screen no longer matches (or there was none), pick another.
function changeFilters() {
  const current = state.cardsById.get(state.currentId);
  if (!current || !cardMatches(current)) {
    state.currentId = pickNext();
    state.flipped = false;
  }
  changeSettings();
}

function resetProgress() {
  if (window.confirm("Forget which cards you have seen?")) {
    state.progress = {};
    saveProgress();
    redrawCard();
  }
}

// ---------- views and wiring ----------

function setView(view) {
  state.view = view;
  for (const name of ["cards", "conversation", "about", "settings"]) {
    $(`view-${name}`).hidden = name !== view;
  }
  for (const tab of document.querySelectorAll(".tab")) {
    tab.setAttribute("aria-pressed", String(tab.dataset.view === view));
  }
}

function onKeydown(event) {
  if (event.ctrlKey || event.metaKey || event.altKey) {
    return;
  }
  const tag = event.target.tagName;
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
    return;
  }
  const onButton = tag === "BUTTON" || tag === "A";
  if (state.view === "cards") {
    if (event.key === "Escape" && state.fromConversation) {
      event.preventDefault();
      backToConversation();
    } else if (event.key === " " && !onButton) {
      event.preventDefault();
      flip();
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      answer(false);
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      answer(true);
    }
  } else if (state.view === "conversation") {
    if ((event.key === " " && !onButton) || event.key === "ArrowRight") {
      event.preventDefault();
      nextTurn();
    }
  }
}

function wire() {
  for (const tab of document.querySelectorAll(".tab")) {
    tab.addEventListener("click", () => {
      if (state.fromConversation && tab.dataset.view === "conversation") {
        backToConversation();
        return;
      }
      setFromConversation(false);
      setView(tab.dataset.view);
    });
  }
  $("back-to-conv").addEventListener("click", backToConversation);
  window.addEventListener("popstate", onPopState);
  $("card").addEventListener("click", (event) => {
    if (!event.target.closest("button")) { // the empty message's Open Settings button
      flip();
    }
  });
  $("card").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && event.target === $("card")) {
      event.preventDefault();
      flip();
    }
  });
  $("again").addEventListener("click", () => answer(false));
  $("knew").addEventListener("click", () => answer(true));
  for (const input of document.querySelectorAll('input[name="theme"]')) {
    input.addEventListener("change", () => {
      state.settings.theme = input.value;
      changeSettings();
    });
  }
  for (const input of document.querySelectorAll('input[name="direction"]')) {
    input.addEventListener("change", () => {
      state.settings.direction = input.value;
      state.flipped = false;
      changeSettings();
    });
  }
  buildLanguageOptions();
  buildFilterGroups();
  $("reset").addEventListener("click", resetProgress);
  $("conv-next").addEventListener("click", nextTurn);
  $("conv-restart").addEventListener("click", () => selectConversation(state.conversationId));
  document.addEventListener("keydown", onKeydown);
}

// The version comes from the built data; the deployed commit from build.json,
// which only the Pages deploy writes, fetched past the cache on every load.
async function renderVersion() {
  const line = $("version");
  let deploy = "local";
  try {
    const response = await fetch("../build.json", { cache: "no-store" });
    if (response.ok) {
      const build = await response.json();
      deploy = String(build.commit ?? "").slice(0, 7) || "local";
      line.title = `Deployed ${build.deployed ?? "at an unknown time"}`;
    }
  } catch {
    // no build.json: a local copy
  }
  line.textContent = `v${state.data.app_version ?? "?"} · ${deploy}`;
  $("settings-version").textContent = `Version ${line.textContent}`;
  $("settings-version").title = line.title;
}

async function start() {
  const status = $("status");
  try {
    const response = await fetch("../data/lexicon.json");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    state.data = await response.json();
  } catch (error) {
    status.textContent =
      `Could not load data/lexicon.json (${error.message}). ` +
      "Run make build, then make web, and open http://localhost:8000.";
    return;
  }
  for (const card of state.data.cards) {
    state.cardsById.set(card.id, card);
  }
  for (const sentence of state.data.sentences) {
    state.sentencesById.set(sentence.id, sentence);
  }
  resolveFilters();
  status.hidden = true;
  wire();
  if (state.data.cards.length > 0) {
    showCard(pickNext(), false);
  } else {
    $("card").textContent = "No cards yet.";
  }
  if (state.data.conversations.length > 0) {
    state.conversationId = state.data.conversations[0].id;
  }
  renderConversation();
  renderAbout();
  applyTheme();
  renderSettings();
  renderVersion();
  history.replaceState({ view: "cards" }, "");
  setView("cards");
}

start();
