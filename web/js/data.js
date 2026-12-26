// The built lexicon: loaded once, indexed by id.
// Lesson items are cards (a sense) or sentences; meaning() gives either in the page language.

const index = {
  data: null,
  cards: new Map(),
  sentences: new Map(),
  conversations: new Map(),
  lessons: new Map(),
  replies: new Map(), // sentence id -> the ids of the lines that follow it in any conversation
};

function byId(rows) {
  return new Map(rows.map((row) => [row.id, row]));
}

export async function loadData() {
  const response = await fetch("data/lexicon.json");
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  const data = await response.json();
  index.data = data;
  index.cards = byId(data.cards);
  index.sentences = byId(data.sentences);
  index.conversations = byId(data.conversations);
  index.lessons = byId(data.lessons);
  for (const conversation of data.conversations) {
    conversation.turns.slice(1).forEach((turn, i) => {
      const before = conversation.turns[i].sentence_id;
      const replies = index.replies.get(before) ?? new Set();
      replies.add(turn.sentence_id);
      index.replies.set(before, replies);
    });
  }
}

export function lexicon() {
  return index.data;
}

// The lessons and reviews, in path order.
export function lessons() {
  return [...index.data.lessons].sort((a, b) => a.number - b.number);
}

export function lessonById(id) {
  return index.lessons.get(id);
}

export function conversationById(id) {
  return index.conversations.get(id);
}

export function sentenceById(id) {
  return index.sentences.get(id);
}

// A card or a sentence.
export function itemById(id) {
  return index.cards.get(id) ?? index.sentences.get(id);
}

export function isSentence(item) {
  return index.sentences.has(item.id);
}

// The ids of the lines that may follow a sentence in some conversation.
export function repliesTo(sentenceId) {
  return index.replies.get(sentenceId) ?? new Set();
}

// A card's lead gloss or a sentence's translation, in `lang`, else in English.
export function meaning(item, lang) {
  if (isSentence(item)) {
    return item.translations[lang] || item.translations.en;
  }
  return item.glosses[lang]?.lead || item.glosses.en.lead;
}
