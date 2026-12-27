// One lesson run, in parts: meet each item, practice, read the closing exchange, the end.
// A review has no meet and no exchange.
// The view's elements are in index.html; one "next" button moves the run on.

import { conversationById, itemById, meaning, sentenceById } from "./data.js";
import { byId, el, rap } from "./dom.js";
import { EXERCISES } from "./exercises.js";
import { currentLanguage, plural, t } from "./i18n.js";
import { lessonLabel, lessonTitle, nextLesson } from "./path.js";
import { originBadge, respelling, soundNotes } from "./present.js";
import { recordRun } from "./progress.js";
import { lessonQueue, reviewQueue } from "./questions.js";

const END_EMOJI = "🎉";

let run = null;

function meaningOf(item, tag, attrs = {}) {
  const lang = currentLanguage();
  return el(tag, { lang, ...attrs }, meaning(item, lang));
}

// The stage, the step line, the feedback and the next button, set for one screen.
function screen(phase, { step = "", next = null } = {}) {
  const stage = byId("lesson-stage");
  stage.dataset.phase = phase;
  delete stage.dataset.exercise;
  stage.replaceChildren();
  byId("lesson-step").textContent = step;
  byId("lesson-progress").hidden = true;
  byId("lesson-feedback").textContent = "";
  byId("lesson-feedback").className = "feedback";
  const button = byId("lesson-next");
  button.hidden = next === null;
  button.textContent = next ?? "";
  return stage;
}

// ---------- meet ----------

function renderMeet() {
  const item = run.meet[run.position];
  const stage = screen("meet", {
    step: t("lesson.meetStep", { n: run.position + 1, total: run.meet.length }),
    next: t("lesson.next"),
  });
  const emoji = item.emoji ? [el("p", { class: "emoji big", "aria-hidden": "true" }, item.emoji)] : [];
  stage.append(
    el(
      "article",
      { class: "meet-card" },
      ...emoji,
      rap(item.text, "p", { class: "prompt" }),
      ...respelling(item),
      meaningOf(item, "p", { class: "meaning" }),
      ...soundNotes(item),
      ...originBadge(item),
    ),
  );
}

// ---------- practice ----------

// "Question n of N"; N grows when a wrong answer queues a question again.
function questionStep() {
  return t("lesson.questionStep", { n: run.position + 1, total: run.queue.length });
}

// The thin bar under the title; its text is the step line.
function showProgress() {
  const bar = byId("lesson-progress");
  bar.max = run.queue.length;
  bar.value = run.position + 1;
  bar.hidden = false;
}

function renderQuestion() {
  const question = run.queue[run.position];
  const stage = screen("practice", { step: questionStep() });
  showProgress();
  stage.dataset.exercise = question.type;
  EXERCISES[question.type](question, { root: stage, answer: (isRight) => onAnswer(question, isRight) });
}

function feedbackKey(isRight, retry) {
  if (isRight) {
    return "feedback.right";
  }
  return retry ? "feedback.wrongLast" : "feedback.wrong";
}

// The feedback line and the Continue button of an answered screen.
function showFeedback({ isRight, retry }) {
  const feedback = byId("lesson-feedback");
  feedback.textContent = t(feedbackKey(isRight, retry));
  feedback.className = `feedback ${isRight ? "is-right" : "is-wrong"}`;
  const button = byId("lesson-next");
  button.textContent = t("lesson.continue");
  button.hidden = false;
  return button;
}

// A redrawn answered question is a fresh exercise: lock it and mark the right choice, as the answer did.
function lockStage() {
  const stage = byId("lesson-stage");
  for (const button of stage.querySelectorAll("button")) {
    button.disabled = true;
  }
  for (const right of stage.querySelectorAll("[data-right='true']")) {
    right.classList.add("is-right");
  }
}

// A wrong answer brings the question back once, at the end; only first tries count in the score.
// The first answer of a screen is the only one: a later call, as from a redrawn exercise, is ignored.
function onAnswer(question, isRight) {
  if (run.answered) {
    return;
  }
  const retry = run.retried.has(question);
  run.answered = { isRight, retry };
  if (isRight && !retry) {
    run.right += 1;
  }
  if (!isRight && !retry) {
    run.retried.add(question);
    run.queue.push(question);
    byId("lesson-step").textContent = questionStep();
    showProgress();
  }
  showFeedback(run.answered).focus();
}

// ---------- exchange ----------

// A chat bubble: the first speaker's on the left, the other's on the right.
// One AI mark covers the line and its respelling; a sourced line keeps the respelling's mark.
function exchangeLine(turn) {
  const sentence = sentenceById(turn.sentence_id);
  const side = turn.speaker === run.exchange.turns[0].speaker ? "start" : "end";
  return el(
    "li",
    { class: "turn", "data-side": side },
    el("p", { class: "speaker" }, t("exchange.speaker", { name: turn.speaker }), ...originBadge(sentence)),
    rap(sentence.text, "p", { class: "line" }),
    ...respelling(sentence, { badge: sentence.origin !== "ai_generated" }),
    meaningOf(sentence, "p", { class: "translation" }),
  );
}

function renderExchange() {
  const turns = run.exchange.turns;
  const last = run.position >= turns.length;
  const stage = screen("exchange", {
    next: last ? t("lesson.finish") : t("lesson.nextLine"),
  });
  stage.append(
    el("p", { class: "instruction" }, t("exchange.instruction")),
    el("ol", { class: "turns" }, ...turns.slice(0, run.position).map(exchangeLine)),
  );
  stage.querySelector(".turn:last-child").scrollIntoView({ block: "nearest" });
}

// ---------- end ----------

function renderEnd() {
  const total = run.total;
  const stage = screen("end");
  const next = nextLesson(run.lesson);
  const links = [el("a", { class: "button", href: "#/" }, t("end.backToPath"))];
  if (next) {
    links.push(el("a", { class: "button primary", href: `#/lesson/${next.id}`, id: "end-next" }, t("end.nextLesson")));
  }
  stage.append(
    el("p", { class: "emoji big", "aria-hidden": "true" }, END_EMOJI),
    el("h3", {}, t("end.title")),
    el("p", { class: "score", id: "end-score" }, plural("end.score", total, { right: run.right, total })),
    el("div", { class: "actions" }, ...links),
  );
}

// ---------- flow ----------

const PARTS = {
  meet: { render: renderMeet, length: () => run.meet.length },
  practice: { render: renderQuestion, length: () => run.queue.length },
  exchange: { render: renderExchange, length: () => run.exchange.turns.length + 1 },
  end: { render: renderEnd, length: () => 1 },
};

// The parts of a run, in order, leaving out the empty ones.
function partsOf(lesson, exchange) {
  if (lesson.kind === "review") {
    return ["practice", "end"];
  }
  return ["meet", "practice", ...(exchange ? ["exchange"] : []), "end"];
}

function enterPart(index) {
  run.part = index;
  run.position = run.parts[index] === "exchange" ? 1 : 0;
  const name = run.parts[index];
  if (name !== "end" && PARTS[name].length() === 0) {
    enterPart(index + 1);
    return;
  }
  if (name === "end") {
    // here and not in renderEnd, which a redraw runs again
    recordRun(run.lesson.id, run.right, run.total);
  }
  PARTS[name].render();
}

function onNext() {
  const name = run.parts[run.part];
  run.answered = null;
  run.position += 1;
  if (run.position < PARTS[name].length()) {
    PARTS[name].render();
  } else {
    enterPart(run.part + 1);
  }
}

export function startRun(lesson) {
  const exchange = lesson.exchange ? conversationById(lesson.exchange) : null;
  const queue = lesson.kind === "review" ? reviewQueue(lesson) : lessonQueue(lesson);
  run = {
    lesson,
    meet: lesson.items.map(itemById),
    queue,
    total: queue.length,
    exchange,
    parts: partsOf(lesson, exchange),
    part: 0,
    position: 0,
    right: 0,
    retried: new Set(),
    answered: null, // {isRight, retry} once the question on screen is answered
  };
  setTitle();
  enterPart(0);
}

function setTitle() {
  byId("lesson-label").textContent = lessonLabel(run.lesson);
  byId("lesson-title").textContent = lessonTitle(run.lesson);
}

// Draw the screen on show again, after a language change: the same step, with no new record or score.
// An answered question comes back locked, with its feedback and the Continue button.
export function redrawRun() {
  if (run === null) {
    return;
  }
  setTitle();
  PARTS[run.parts[run.part]].render();
  if (run.answered) {
    lockStage();
    showFeedback(run.answered);
  }
}

export function wirePlayer() {
  byId("lesson-next").addEventListener("click", onNext);
}
