// The About view's sources and licenses, from the data, and the footer version line.
// The static paragraphs of About are data-i18n elements in index.html.

import { lexicon } from "./data.js";
import { byId, el } from "./dom.js";
import { t } from "./i18n.js";

let build = null; // the deploy stamp from build.json; null on a local copy

function sourceItem(source) {
  const title = source.url ? el("a", { href: source.url, rel: "noopener" }, source.title) : el("span", {}, source.title);
  return el("li", {}, title, el("span", { class: "license" }, t("about.sourceLicense", { license: source.license })));
}

export function renderAbout() {
  const data = lexicon();
  byId("about-sources").replaceChildren(...data.sources.map(sourceItem));
  byId("about-data-license").textContent = t("about.dataLicense", { license: data.data_license });
}

// The version comes from the built data, the deployed commit from build.json,
// which only the Pages deploy writes, fetched past the cache.
export async function loadBuild() {
  try {
    const response = await fetch("build.json", { cache: "no-store" });
    build = response.ok ? await response.json() : null;
  } catch {
    build = null; // no build.json: a local copy
  }
}

export function renderVersion() {
  const line = byId("version");
  const commit = String(build?.commit ?? "").slice(0, 7) || t("footer.local");
  line.textContent = t("footer.version", { version: lexicon().app_version ?? "?", commit });
  if (build) {
    line.title = t("footer.deployed", { when: build.deployed ?? "?" });
  } else {
    line.removeAttribute("title");
  }
}
