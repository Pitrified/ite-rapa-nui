// The path view: the lessons and reviews in order, each a link with its emoji,
// its label, its title and its state (done, or next for the first lesson not done).
// Nothing is locked.

import { lessonById, lessons } from "./data.js";
import { el } from "./dom.js";
import { currentLanguage, t } from "./i18n.js";
import { readProgress } from "./progress.js";

// The place of a lesson among the lessons only, reviews left out: 1 for the first.
function lessonNumber(lesson) {
  return lessons()
    .filter((entry) => entry.kind === "lesson")
    .indexOf(lesson) + 1;
}

// "Lesson 3" for a lesson, "Review" for a review.
export function lessonLabel(lesson) {
  return lesson.kind === "review" ? t("path.review") : t("path.lesson", { n: lessonNumber(lesson) });
}

// A lesson's own title; a review reads as the lessons it covers, since its title repeats its label.
export function lessonTitle(lesson) {
  if (lesson.kind === "review") {
    const numbers = lesson.covers.map((id) => lessonNumber(lessonById(id)));
    return t("path.reviewCovers", { first: Math.min(...numbers), last: Math.max(...numbers) });
  }
  return lesson.title[currentLanguage()] || lesson.title.en;
}

// The lesson after this one in the path, or null after the last.
export function nextLesson(lesson) {
  const all = lessons();
  return all[all.indexOf(lesson) + 1] ?? null;
}

function entryState(lesson, progress, nextId) {
  if (progress[lesson.id]?.done) {
    return el("span", { class: "path-state is-done" }, t("path.done"));
  }
  if (lesson.id === nextId) {
    return el("span", { class: "path-state is-next" }, t("path.next"));
  }
  return el("span", { class: "path-state" });
}

function entry(lesson, progress, nextId) {
  const link = el(
    "a",
    { class: "path-entry", href: `#/lesson/${lesson.id}`, "data-lesson": lesson.id, "data-kind": lesson.kind },
    el("span", { class: "path-emoji", "aria-hidden": "true" }, lesson.emoji),
    el(
      "span",
      { class: "path-text" },
      el("span", { class: "path-label" }, lessonLabel(lesson)),
      el("span", { class: "path-title" }, lessonTitle(lesson)),
    ),
    entryState(lesson, progress, nextId),
  );
  return el("li", {}, link);
}

export function renderPath(root) {
  const progress = readProgress();
  const all = lessons();
  const nextId = all.find((lesson) => !progress[lesson.id]?.done)?.id ?? null;
  root.replaceChildren(...all.map((lesson) => entry(lesson, progress, nextId)));
}
