// The language picker in the header: a native <select> in index.html, shown on every view.
// Its options come from LANGUAGES in settings.js, so a language is declared in one place.

import { byId, el } from "./dom.js";
import { LANGUAGES, saveSettings } from "./settings.js";

// Fill the options once and select the stored language.
// `onLanguage` runs after the language setting changed and was saved.
export function wireLanguagePicker(settings, onLanguage) {
  const picker = byId("language-picker");
  picker.replaceChildren(
    ...LANGUAGES.map(({ code, flag, name }) => el("option", { value: code, lang: code }, `${flag} ${name}`)),
  );
  picker.value = settings.language;
  picker.addEventListener("change", () => {
    settings.language = picker.value;
    saveSettings(settings);
    onLanguage();
  });
}
