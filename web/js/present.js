// How an item is shown when it is taught (meet) or read (exchange):
// the AI marks, the respelling and the notes on the glottal stop and ŋ.

import { el } from "./dom.js";
import { currentLanguage, t } from "./i18n.js";

// The small "AI" mark; the title says what it stands for.
export function aiBadge(titleKey = "badge.aiTitle") {
  return el("span", { class: "badge", title: t(titleKey) }, t("badge.ai"));
}

// The mark on an item written by an AI model, or nothing.
export function originBadge(item) {
  return item.origin === "ai_generated" ? [aiBadge()] : [];
}

// The respelling is for English readers only; a Spanish reader reads Rapa Nui as written.
// Every respelling is AI-written, so it always carries the mark.
export function respelling(item) {
  if (currentLanguage() !== "en" || !item.respelling) {
    return [];
  }
  return [el("p", { class: "respelling" }, el("span", {}, item.respelling), aiBadge("badge.respellingTitle"))];
}

// A note on ʻ and on ŋ, when the text has them.
export function soundNotes(item) {
  const notes = [];
  if (item.text.includes("ʻ")) {
    notes.push(el("p", { class: "note" }, t("note.glottal")));
  }
  if (item.text.includes("ŋ")) {
    notes.push(el("p", { class: "note" }, t("note.ng")));
  }
  return notes;
}
