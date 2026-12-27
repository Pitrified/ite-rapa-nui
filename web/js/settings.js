// The lesson page settings in localStorage, apart from the progress so a reset keeps them.
// The interface language is also the language of the meanings.

const SETTINGS_KEY = "ite-rapa-nui:lessons-settings:v1";

// The one list of interface languages: add one here and as i18n/<code>.json.
// `name` is the language's own name, so a reader finds it whatever the page language is.
export const LANGUAGES = [
  { code: "en", flag: "🇬🇧", name: "English" },
  { code: "es", flag: "🇪🇸", name: "Español" },
];
export const THEMES = ["system", "light", "dark"];

function isLanguage(code) {
  return LANGUAGES.some((language) => language.code === code);
}

function browserLanguage() {
  const preferred = (navigator.language ?? "").toLowerCase();
  const match = LANGUAGES.find((language) => preferred.startsWith(language.code));
  return match ? match.code : LANGUAGES[0].code;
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
    language: isLanguage(stored.language) ? stored.language : browserLanguage(),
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
