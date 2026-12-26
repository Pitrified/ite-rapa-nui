// The practice queue of a lesson or a review, as plain question objects for exercises.js.
//
// Question shapes, by type:
//   meaning, rapanui: {type, item, distractors}           the item is the right answer
//   reply:            {type, prompt, item, distractors}   the item is the line after the prompt
//   order:            {type, item, words}                 the words in the right order
//   match:            {type, cards}
//
// Wrong choices (distractors) are of the same kind as the answer (card or sentence)
// and come from the same lesson first, then earlier lessons, then later ones.
// None shares its Rapa Nui text or its meaning with the answer or with another choice.

import { conversationById, isSentence, itemById, lessonById, lessons, meaning, repliesTo, sentenceById } from "./data.js";
import { shuffled } from "./dom.js";
import { currentLanguage } from "./i18n.js";

const PICK_CHOICES = 4;
const REPLY_CHOICES = 3;
const MATCH_PAIRS = 4;
const REVIEW_QUESTIONS = 16;

function unique(items) {
  return [...new Map(items.map((item) => [item.id, item])).values()];
}

function same(a, b) {
  return a.trim().toLowerCase() === b.trim().toLowerCase();
}

// Two items clash as choices of one question when either could pass for the other.
function clash(a, b) {
  const lang = currentLanguage();
  return a.id === b.id || same(a.text, b.text) || same(meaning(a, lang), meaning(b, lang));
}

function lessonItems(lesson) {
  return lesson.items.map(itemById);
}

function exchangeLines(lesson) {
  const conversation = lesson.exchange ? conversationById(lesson.exchange) : null;
  return conversation ? conversation.turns.map((turn) => sentenceById(turn.sentence_id)) : [];
}

// What a set of lessons teaches: their items and the lines of their exchanges.
function taught(lessonList) {
  return unique(lessonList.flatMap((lesson) => [...lessonItems(lesson), ...exchangeLines(lesson)]));
}

// The distractor pools of a scope: its own lessons, the earlier lessons, the later ones.
function distractorTiers(scope) {
  const others = lessons().filter((lesson) => lesson.kind === "lesson" && !scope.own.includes(lesson));
  return [
    taught(scope.own),
    taught(others.filter((lesson) => lesson.number < scope.number)),
    taught(others.filter((lesson) => lesson.number > scope.number)),
  ];
}

function pickDistractors(right, count, tiers, allowed = () => true) {
  const chosen = [];
  for (const tier of tiers) {
    for (const candidate of shuffled(tier)) {
      if (chosen.length === count) {
        return chosen;
      }
      const fits =
        isSentence(candidate) === isSentence(right) &&
        allowed(candidate) &&
        !clash(candidate, right) &&
        !chosen.some((other) => clash(other, candidate));
      if (fits) {
        chosen.push(candidate);
      }
    }
  }
  return chosen;
}

// Up to MATCH_PAIRS cards, no two of which clash.
function matchCards(cards) {
  const chosen = [];
  for (const card of shuffled(cards)) {
    if (chosen.length < MATCH_PAIRS && !chosen.some((other) => clash(other, card))) {
      chosen.push(card);
    }
  }
  return chosen;
}

function wordsOf(sentence) {
  return sentence.text.split(/\s+/).filter(Boolean);
}

function pickQuestions(item, tiers) {
  const distractors = () => pickDistractors(item, PICK_CHOICES - 1, tiers);
  const questions = [{ type: "meaning", item, distractors: distractors() }];
  if (!isSentence(item)) {
    questions.push({ type: "rapanui", item, distractors: distractors() });
  }
  return questions;
}

// One pick-the-reply per line after the first; a line pair two exchanges share is asked once.
function replyQuestions(scope, tiers) {
  const questions = new Map();
  for (const lesson of scope.own) {
    const lines = exchangeLines(lesson);
    lines.slice(1).forEach((item, i) => {
      const prompt = lines[i];
      const valid = repliesTo(prompt.id);
      const allowed = (candidate) => candidate.id !== prompt.id && !valid.has(candidate.id);
      const distractors = pickDistractors(item, REPLY_CHOICES - 1, [lines, ...tiers], allowed);
      questions.set(`${prompt.id}>${item.id}`, { type: "reply", prompt, item, distractors });
    });
  }
  return [...questions.values()];
}

// Every question a scope can ask, in no order:
// per card a pick-the-meaning and a pick-the-Rapa-Nui, per sentence a pick-the-meaning
// and, with two words or more, a put-in-order, one match-pairs with four cards or more,
// and a pick-the-reply per exchange line after the first.
function allQuestions(scope) {
  const tiers = distractorTiers(scope);
  const items = unique(scope.own.flatMap(lessonItems));
  const cards = items.filter((item) => !isSentence(item));
  const questions = items.flatMap((item) => pickQuestions(item, tiers));
  for (const item of items.filter(isSentence)) {
    const words = wordsOf(item);
    if (words.length >= 2) {
      questions.push({ type: "order", item, words });
    }
  }
  if (cards.length >= MATCH_PAIRS) {
    questions.push({ type: "match", cards: matchCards(cards) });
  }
  return [...questions, ...replyQuestions(scope, tiers)];
}

// A lesson asks every question it has, shuffled.
export function lessonQueue(lesson) {
  return shuffled(allQuestions({ own: [lesson], number: lesson.number }));
}

// A review asks REVIEW_QUESTIONS drawn from the lessons it covers.
export function reviewQueue(review) {
  const own = review.covers.map(lessonById);
  return shuffled(allQuestions({ own, number: review.number })).slice(0, REVIEW_QUESTIONS);
}
