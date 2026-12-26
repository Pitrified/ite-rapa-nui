// The Settings view: language, theme, reset progress.
// The controls are native radio buttons in index.html; this module keeps them and the stored settings in step.

import { byId } from "./dom.js";
import { t } from "./i18n.js";
import { resetProgress } from "./progress.js";
import { applyTheme, saveSettings } from "./settings.js";

function radios(name) {
  return document.querySelectorAll(`input[name="${name}"]`);
}

export function renderSettingsView(settings) {
  for (const input of radios("language")) {
    input.checked = input.value === settings.language;
  }
  for (const input of radios("theme")) {
    input.checked = input.value === settings.theme;
  }
  byId("reset-status").textContent = "";
}

// `onLanguage` runs after the language setting changed and was saved.
export function wireSettingsView(settings, onLanguage) {
  for (const input of radios("language")) {
    input.addEventListener("change", () => {
      settings.language = input.value;
      saveSettings(settings);
      onLanguage();
    });
  }
  for (const input of radios("theme")) {
    input.addEventListener("change", () => {
      settings.theme = input.value;
      saveSettings(settings);
      applyTheme(settings.theme);
    });
  }
  byId("reset").addEventListener("click", () => {
    if (window.confirm(t("settings.resetConfirm"))) {
      resetProgress();
      byId("reset-status").textContent = t("settings.resetDone");
    }
  });
}
