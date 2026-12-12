"use strict";

const DATA_FILE = "__DATA__";
const MAX_RESULTS = 200;
const $ = (id) => document.getElementById(id);

let titles, senses, related;
let titleKeys; // search key of each title
let meaningKeys, meaningEntries; // search key of each Persian meaning, and the entry it belongs to

/** Search key: ignores case, accents, punctuation and Arabic/Persian letter variants. Keeps tabs and newlines. */
function fold(text) {
  return text.normalize("NFKD").replace(/\p{Mn}+/gu, "").toLowerCase()
    .replace(/[يى]/g, "ی").replace(/ك/g, "ک")
    .replace(/[^\p{L}\p{N}\n\t]+/gu, " ").replace(/^ | $/gm, "");
}

async function loadData() {
  const cacheName = `data-${DATA_FILE}`;
  const cache = await caches.open(cacheName);
  let response = await cache.match(DATA_FILE);
  if (!response) {
    response = await fetch(DATA_FILE);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    await cache.put(DATA_FILE, response.clone());
  }
  for (const name of await caches.keys()) {
    if (name.startsWith("data-") && name !== cacheName) await caches.delete(name);
  }
  return response.json();
}

function buildIndex(data) {
  ({ titles, senses, related } = data);
  titleKeys = fold(titles.join("\n")).split("\n");
  const parts = [];
  meaningEntries = [];
  senses.forEach((lines, entry) => {
    if (!lines) return;
    for (const line of lines.split("\n")) {
      for (const part of line.slice(line.indexOf("\t") + 1).split(/[،,؛;:()]/)) {
        parts.push(part);
        meaningEntries.push(entry);
      }
    }
  });
  meaningKeys = fold(parts.join("\n")).split("\n");
}

/** 0: same text, 1: contains the whole query, 2: starts with it, 3: a later word starts with it. */
function matchRank(text, key) {
  if (!text.includes(key)) return Infinity;
  if (text === key) return 0;
  if (` ${text} `.includes(` ${key} `)) return 1;
  if (text.startsWith(key)) return 2;
  return text.includes(` ${key}`) ? 3 : Infinity;
}

/** Entries whose title or one of whose meanings matches; best matches first, then shorter titles. */
function search(query) {
  const key = fold(query.replace(/\s+/g, " "));
  if (!key) return [];
  const ranks = new Map();
  const scan = (keys, entryOf) => {
    for (let i = 0; i < keys.length; i++) {
      const rank = matchRank(keys[i], key);
      if (rank < (ranks.get(entryOf(i)) ?? Infinity)) ranks.set(entryOf(i), rank);
    }
  };
  scan(titleKeys, (i) => i);
  scan(meaningKeys, (i) => meaningEntries[i]);
  return [...ranks]
    .sort(([a, x], [b, y]) => x - y || titles[a].length - titles[b].length || a - b)
    .slice(0, MAX_RESULTS).map(([entry]) => entry);
}

/** The title for a word as it appears in running text ("Life", "books,", "walked"), if there is one. */
function findTitle(text) {
  if (titles.includes(text)) return text;
  const key = fold(text.replace(/\s+/g, " "));
  const stems = [key];
  if (/^\p{L}+$/u.test(key)) {
    const add = (suffix, ...endings) => {
      const stem = key.slice(0, -suffix.length);
      if (key.endsWith(suffix) && stem.length > 2) stems.push(...endings.map((ending) => stem + ending));
    };
    add("ies", "y");
    add("ied", "y");
    add("s", "");
    add("es", "");
    for (const suffix of ["ed", "ing"]) {
      add(suffix, "", "e");
      const stem = key.slice(0, -suffix.length);
      if (key.endsWith(suffix) && stem.at(-1) === stem.at(-2)) stems.push(stem.slice(0, -1));
    }
  }
  for (const stem of stems) {
    const entry = stem ? titleKeys.indexOf(stem) : -1;
    if (entry >= 0) return titles[entry];
  }
  return undefined;
}

/** Links from outside (the Share shortcut) carry selected text, which may not be an exact title. */
function resolveWord() {
  const text = currentWord().trim();
  if (!text || titles.includes(currentWord())) return;
  const title = findTitle(text);
  if (!title) $("query").value = text.slice(0, 100);
  history.replaceState(null, "", title ? `#${encodeURIComponent(title)}` : location.pathname);
}

function element(tag, properties, ...children) {
  const node = Object.assign(document.createElement(tag), properties);
  node.append(...children);
  return node;
}

const wordLink = (entry) =>
  element("a", { href: `#${encodeURIComponent(titles[entry])}`, textContent: titles[entry], dir: "auto" });

function currentWord() {
  try { return decodeURIComponent(location.hash.slice(1)); } catch { return ""; }
}

function showResults() {
  const found = search($("query").value);
  const word = currentWord();
  const links = [...new Map(found.map((entry) => [titles[entry], entry])).values()].map((entry) => {
    const link = wordLink(entry);
    if (titles[entry] === word) link.setAttribute("aria-current", "true");
    return link;
  });
  $("results").replaceChildren(...(links.length ? links : [element("p", { textContent: "No results · نتیجه‌ای نیست" })]));
  $("results").scrollTop = 0;
}

function showEntry(word) {
  const entries = [];
  for (let i = titles.indexOf(word); i >= 0 && titles[i] === word; i++) entries.push(i);
  const nodes = [
    element("button", { id: "back", type: "button", textContent: "‹ Back", onclick: () => history.back() }),
    element("h1", { textContent: word, dir: "auto" }),
  ];
  const lines = entries.flatMap((entry) => (senses[entry] ? senses[entry].split("\n") : []));
  for (const line of lines) {
    const [text, field] = line.split("\t").reverse();
    const sense = element("p", { className: "sense", dir: "rtl", lang: "fa" });
    if (field) sense.append(element("small", { textContent: field }));
    sense.append(text);
    nodes.push(sense);
  }
  if (!lines.length) nodes.push(element("p", { textContent: "No meaning found · معنی پیدا نشد" }));
  const links = [...new Set(entries.flatMap((entry) => related[entry]))].map(wordLink);
  if (links.length) {
    nodes.push(element("h2", { textContent: "Related words · کلمات مرتبط" }),
      element("div", { className: "related" }, ...links));
  }
  $("entry").replaceChildren(...nodes);
  $("detail").scrollTop = 0;
}

function render() {
  const word = currentWord();
  const query = $("query").value.trim();
  document.body.dataset.view = word ? "entry" : query ? "results" : "home";
  $("entry").hidden = !word;
  $("welcome").hidden = Boolean(word);
  if (!titles) return;
  if (query) showResults(); else $("results").replaceChildren();
  if (word) showEntry(word);
}

$("query").addEventListener("input", () => {
  // Typing leaves the open word, so that Back does not walk through every keystroke.
  if (location.hash) history.replaceState(null, "", location.pathname);
  render();
});
$("query").addEventListener("keydown", (event) => { if (event.key === "Enter") event.target.blur(); });
window.addEventListener("hashchange", () => {
  if (titles) resolveWord();
  render();
});

const installed = navigator.standalone || matchMedia("(display-mode: standalone)").matches;
$("install").hidden = Boolean(installed);
render();

(async () => {
  try {
    const worker = navigator.serviceWorker?.register("sw.js").then(() => navigator.serviceWorker.ready);
    buildIndex(await loadData());
    resolveWord();
    render();
    $("status").textContent = `${titles.length.toLocaleString("en")} words ready.`;
    await worker;
    if (worker) $("status").textContent += " Works offline.";
    navigator.storage?.persist?.();
  } catch (error) {
    console.error(error);
    $("status").textContent = titles
      ? `${titles.length.toLocaleString("en")} words ready.`
      : "Could not load the dictionary. Check your connection and reopen the app.";
  }
})();
