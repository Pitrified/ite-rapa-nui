// The exercise types. Each is one function of the same shape, (question, ui) -> void:
// it renders the question (built by questions.js) into ui.root and calls ui.answer(isRight) once.
// The right choice carries data-right, a match pair a shared data-pair and an order tile
// its place in the sentence as data-order, so the page tests can answer.
// On a wrong answer the exercise itself shows the right one.

import { meaning } from "./data.js";
import { el, rap, shuffled } from "./dom.js";
import { currentLanguage, t } from "./i18n.js";

const WRONG_FLASH_MS = 700;

function instruction(key) {
  return el("p", { class: "instruction" }, t(key));
}

function meaningOf(item, tag = "span", attrs = {}) {
  const lang = currentLanguage();
  return el(tag, { lang, ...attrs }, meaning(item, lang));
}

function emojiOf(item) {
  return item.emoji ? [el("span", { class: "emoji", "aria-hidden": "true" }, item.emoji)] : [];
}

// The choices of a pick exercise, one button each, in random order.
// The first tap answers: every button locks, the right one is marked, and the tapped one if wrong.
function choices(right, distractors, content, ui) {
  const list = el("div", { class: "choices" });
  const buttons = shuffled([right, ...distractors]).map((item) =>
    el("button", { type: "button", class: "choice", "data-right": item === right ? "true" : null }, content(item)),
  );
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const isRight = button.dataset.right === "true";
      for (const other of buttons) {
        other.disabled = true;
        other.classList.toggle("is-right", other.dataset.right === "true");
      }
      button.classList.toggle("is-wrong", !isRight);
      ui.answer(isRight);
    });
  }
  list.append(...buttons);
  return list;
}

// A Rapa Nui card or sentence; four meanings to choose from.
function pickMeaning(question, ui) {
  const { item, distractors } = question;
  ui.root.append(
    instruction("exercise.meaning"),
    rap(item.text, "p", { class: "prompt" }),
    choices(item, distractors, (choice) => meaningOf(choice), ui),
  );
}

// A meaning; four Rapa Nui choices.
function pickRapaNui(question, ui) {
  const { item, distractors } = question;
  ui.root.append(
    instruction("exercise.rapanui"),
    el("p", { class: "prompt prompt-meaning" }, ...emojiOf(item), meaningOf(item)),
    choices(item, distractors, (choice) => rap(choice.text), ui),
  );
}

// A line of an exchange; the next line among three.
function pickReply(question, ui) {
  const { prompt, item, distractors } = question;
  ui.root.append(
    instruction("exercise.reply"),
    rap(prompt.text, "p", { class: "prompt" }),
    meaningOf(prompt, "p", { class: "translation" }),
    choices(item, distractors, (choice) => rap(choice.text), ui),
  );
}

// A shuffle that differs from the given order whenever the items allow it.
function shuffledOutOfOrder(tiles, label) {
  const inOrder = tiles.map(label).join(" ");
  let out = shuffled(tiles);
  for (let tries = 0; tries < 10 && out.map(label).join(" ") === inOrder; tries += 1) {
    out = shuffled(tiles);
  }
  return out;
}

// The right answer, shown under an exercise answered wrong.
function correction(content) {
  return el("div", { class: "correction" }, el("p", { class: "correction-label" }, t("exercise.rightAnswer")), content);
}

// A sentence's words as shuffled tiles, tapped into a line; punctuation stays on its word.
// A tile in the line goes back to the bank when tapped; Check answers once every tile is placed.
function putInOrder(question, ui) {
  const { item, words } = question;
  const line = el("div", { class: "tiles order-line", "aria-label": t("exercise.orderLine") });
  const bank = el("div", { class: "tiles order-bank" });
  const check = el("button", { type: "button", class: "primary check", disabled: true }, t("exercise.check"));
  const tiles = words.map((word, i) => el("button", { type: "button", class: "tile", "data-order": i }, rap(word)));
  for (const tile of tiles) {
    tile.addEventListener("click", () => {
      (tile.parentElement === bank ? line : bank).append(tile);
      check.disabled = bank.children.length > 0;
    });
  }
  bank.append(...shuffledOutOfOrder(tiles, (tile) => tile.textContent));
  check.addEventListener("click", () => {
    const placed = [...line.children].map((tile) => words[Number(tile.dataset.order)]);
    const isRight = placed.join(" ") === words.join(" ");
    for (const tile of tiles) {
      tile.disabled = true;
    }
    check.hidden = true;
    line.classList.add(isRight ? "is-right" : "is-wrong");
    if (!isRight) {
      ui.root.append(correction(rap(item.text, "p", { class: "prompt" })));
    }
    ui.answer(isRight);
  });
  ui.root.append(instruction("exercise.order"), meaningOf(item, "p", { class: "translation" }), line, bank, check);
}

// Up to four cards and their meanings in two shuffled columns: tap one, then its pair.
// A wrong pair flashes and counts as a mistake; the answer is right with no mistake.
function matchPairs(question, ui) {
  const { cards } = question;
  let selected = null;
  let matched = 0;
  let mistakes = 0;

  const select = (tile) => {
    selected?.setAttribute("aria-pressed", "false");
    selected = tile;
    selected?.setAttribute("aria-pressed", "true");
  };
  const flashWrong = (tiles) => {
    for (const tile of tiles) {
      tile.classList.add("is-wrong");
      setTimeout(() => tile.classList.remove("is-wrong"), WRONG_FLASH_MS);
    }
  };
  const onTap = (tile) => {
    if (selected === null || selected.dataset.side === tile.dataset.side) {
      select(tile);
      return;
    }
    const pair = [selected, tile];
    select(null);
    if (pair[0].dataset.pair !== pair[1].dataset.pair) {
      mistakes += 1;
      flashWrong(pair);
      return;
    }
    for (const done of pair) {
      done.disabled = true;
      done.classList.add("is-right");
    }
    matched += 1;
    if (matched === cards.length) {
      ui.answer(mistakes === 0);
    }
  };
  const column = (side, content) => {
    const tiles = shuffled(cards.map((card, i) => [card, i])).map(([card, i]) =>
      el("button", { type: "button", class: "tile", "data-pair": i, "data-side": side, "aria-pressed": "false" }, content(card)),
    );
    for (const tile of tiles) {
      tile.addEventListener("click", () => onTap(tile));
    }
    return el("div", { class: "match-column" }, ...tiles);
  };
  ui.root.append(
    instruction("exercise.match"),
    el(
      "div",
      { class: "match" },
      column("rap", (card) => rap(card.text)),
      column("meaning", (card) => meaningOf(card)),
    ),
  );
}

export const EXERCISES = {
  meaning: pickMeaning,
  rapanui: pickRapaNui,
  reply: pickReply,
  order: putInOrder,
  match: matchPairs,
};
