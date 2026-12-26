// The lesson page settings in localStorage, apart from the progress so a reset keeps them.
// The interface language is also the language of the meanings.

const SETTINGS_KEY = "ite-rapa-nui:lessons-settings:v1";

export const LANGUAGES = ["en", "es"];
export const THEMES = ["system", "light", "dark"];

function browserLanguage() {
  return (navigator.language ?? "").toLowerCase().startsWith("es") ? "es" : "en";
}

// Each field falls back to its default when missing or unknown.
export function readSettings() {
  let stored = null;
  try {
    stored = JSON.parse(localStorage.getItem(SETTINGS_KEY));
  } catch {
    // unreadable or blocked: use the defaults
  }
  if (stored === null || typeof stored !== "object") {
    stored = {};
  }
  return {
    language: LANGUAGES.includes(stored.language) ? stored.language : browserLanguage(),
    theme: THEMES.includes(stored.theme) ? stored.theme : "system",
  };
}

export function saveSettings(settings) {
  try {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
  } catch {
    // storage may be full or blocked; the settings last until the page closes
  }
}

// No data-theme means follow the system: the CSS media query decides.
export function applyTheme(theme) {
  if (theme === "system") {
    delete document.documentElement.dataset.theme;
  } else {
    document.documentElement.dataset.theme = theme;
  }
}
