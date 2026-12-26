// The interface strings: one flat {key: string} file per language in i18n/.
// Every visible string of the page goes through t() or plural(), or a data-i18n key.

const FALLBACK = "en";

let language = FALLBACK;
let strings = {};
let fallback = {};

async function fetchStrings(lang) {
  const response = await fetch(`i18n/${lang}.json`);
  if (!response.ok) {
    throw new Error(`i18n/${lang}.json: HTTP ${response.status}`);
  }
  return response.json();
}

// Load the strings of a language, and the English ones once as the fallback.
export async function loadLanguage(lang) {
  if (Object.keys(fallback).length === 0) {
    fallback = await fetchStrings(FALLBACK);
  }
  strings = lang === FALLBACK ? fallback : await fetchStrings(lang);
  language = lang;
}

export function currentLanguage() {
  return language;
}

function fill(template, values) {
  return template.replace(/\{(\w+)\}/g, (whole, name) => (name in values ? String(values[name]) : whole));
}

// One string with its {name} placeholders filled: the page language, then English, then the key.
export function t(key, values = {}) {
  const template = strings[key] ?? fallback[key];
  if (template === undefined) {
    console.warn(`i18n: no string for "${key}"`);
    return key;
  }
  return fill(template, values);
}

// The plural form of a key for the count n (key.one, key.other, ...); n is also a placeholder.
export function plural(key, n, values = {}) {
  const form = new Intl.PluralRules(language).select(n);
  const formKey = `${key}.${form}`;
  const known = formKey in strings || formKey in fallback;
  return t(known ? formKey : `${key}.other`, { n, ...values });
}

// Fill the text of every [data-i18n] element and the aria-label of every [data-i18n-aria] one.
export function applyStrings(root = document) {
  for (const node of root.querySelectorAll("[data-i18n]")) {
    node.textContent = t(node.dataset.i18n);
  }
  for (const node of root.querySelectorAll("[data-i18n-aria]")) {
    node.setAttribute("aria-label", t(node.dataset.i18nAria));
  }
  document.documentElement.lang = language;
}
