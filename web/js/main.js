// The lesson page: loads the settings, the strings and the data, then routes by the URL hash
// (#/, #/lesson/<id>, #/settings, #/about), so the browser back button moves between views.

import { loadBuild, renderAbout, renderVersion } from "./about.js";
import { lessonById, loadData } from "./data.js";
import { byId } from "./dom.js";
import { applyStrings, loadLanguage, t } from "./i18n.js";
import { wireLanguagePicker } from "./language-picker.js";
import { renderPath } from "./path.js";
import { redrawRun, startRun, wirePlayer } from "./player.js";
import { renderSettingsView, wireSettingsView } from "./settings-view.js";
import { applyTheme, readSettings } from "./settings.js";

const VIEWS = ["path", "lesson", "settings", "about"];
// Shown only when the strings themselves cannot be loaded, so it cannot come from them.
const NO_STRINGS = "Could not load the page text (i18n/). Serve web/ with make web and open http://localhost:8000.";

const settings = readSettings();

function showView(name) {
  document.body.dataset.view = name;
  for (const view of VIEWS) {
    byId(`view-${view}`).hidden = view !== name;
  }
  for (const link of document.querySelectorAll(".nav a")) {
    if (link.dataset.view === name || (name === "lesson" && link.dataset.view === "path")) {
      link.setAttribute("aria-current", "page");
    } else {
      link.removeAttribute("aria-current");
    }
  }
  window.scrollTo(0, 0);
}

function route() {
  const hash = location.hash;
  const lessonId = hash.startsWith("#/lesson/") ? decodeURIComponent(hash.slice("#/lesson/".length)) : null;
  const lesson = lessonId ? lessonById(lessonId) : undefined;
  if (lesson) {
    showView("lesson");
    startRun(lesson);
  } else if (hash === "#/settings") {
    renderSettingsView(settings);
    showView("settings");
  } else if (hash === "#/about") {
    showView("about");
  } else {
    renderPath(byId("path"));
    showView("path");
  }
}

// The language changed in the header picker: swap every string and redraw what was drawn with the old ones.
// A lesson in progress is redrawn at the same step, not restarted.
async function onLanguage() {
  await loadLanguage(settings.language);
  applyStrings();
  renderAbout();
  renderVersion();
  renderPath(byId("path"));
  renderSettingsView(settings);
  if (document.body.dataset.view === "lesson") {
    redrawRun();
  }
}

async function start() {
  applyTheme(settings.theme);
  const status = byId("status");
  try {
    await loadLanguage(settings.language);
  } catch {
    status.textContent = NO_STRINGS;
    return;
  }
  applyStrings();
  try {
    await loadData();
  } catch (error) {
    status.textContent = t("status.loadError", { error: error.message });
    return;
  }
  status.hidden = true;
  wirePlayer();
  wireLanguagePicker(settings, onLanguage);
  wireSettingsView(settings);
  renderAbout();
  window.addEventListener("hashchange", route);
  route();
  await loadBuild();
  renderVersion();
}

start();
