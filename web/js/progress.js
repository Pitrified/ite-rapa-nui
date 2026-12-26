// Lesson progress in localStorage: {lessonId: {done: true, best: <right answers>, total: <questions>}}.
// It lives in the browser only and may be lost; a broken stored value is dropped.

const PROGRESS_KEY = "ite-rapa-nui:lessons:v1";

function isEntry(entry) {
  return (
    entry !== null &&
    typeof entry === "object" &&
    entry.done === true &&
    Number.isInteger(entry.best) &&
    Number.isInteger(entry.total)
  );
}

export function readProgress() {
  let stored = null;
  try {
    stored = JSON.parse(localStorage.getItem(PROGRESS_KEY));
  } catch {
    // unreadable or blocked: no progress
  }
  if (stored === null || typeof stored !== "object" || Array.isArray(stored)) {
    return {};
  }
  return Object.fromEntries(Object.entries(stored).filter(([, entry]) => isEntry(entry)));
}

function writeProgress(progress) {
  try {
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(progress));
  } catch {
    // storage may be full or blocked; progress is not important
  }
}

// Mark a lesson done and keep its best score.
export function recordRun(lessonId, right, total) {
  const progress = readProgress();
  const before = progress[lessonId];
  const keepBefore = before !== undefined && before.best > right;
  progress[lessonId] = keepBefore ? before : { done: true, best: right, total };
  writeProgress(progress);
}

export function resetProgress() {
  writeProgress({});
}
