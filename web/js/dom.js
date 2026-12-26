// Small DOM helpers shared by the views: building elements, marking Rapa Nui text.

// An element with attributes and children; a null, undefined or false attribute is left off.
export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === null || value === undefined || value === false) {
      continue;
    }
    node.setAttribute(key, value === true ? "" : value);
  }
  node.append(...children);
  return node;
}

// Rapa Nui text is marked lang="rap" so screen readers and fonts treat it right.
export function rap(text, tag = "span", attrs = {}) {
  return el(tag, { lang: "rap", ...attrs }, text);
}

export function byId(id) {
  return document.getElementById(id);
}

// A new array with the items in random order (Fisher-Yates).
export function shuffled(items) {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}
