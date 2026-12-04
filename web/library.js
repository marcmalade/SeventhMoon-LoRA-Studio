import { openInfo } from "./info.js";
import { automaticCivitaiEnabled, button, cardSource, copy, display, el, formatFileDate, formatFileSize, imageUrl, modal,
  origins, request, select, setAutomaticCivitai, url, watchCivitai } from "./ui.js";

const logo = new URL("./logo.png", import.meta.url).href;
const normalize = (text) => text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
const collator = new Intl.Collator("en", { sensitivity: "base", numeric: true });
const sorts = [
  ["name-asc", "Name · A–Z"], ["name-desc", "Name · Z–A"],
  ["size-desc", "File size · largest first"], ["size-asc", "File size · smallest first"],
  ["date-desc", "File date · newest first"], ["date-asc", "File date · oldest first"],
  ["card-desc", "Card updates · newest first"],
];
const sortKey = "sml.librarySort";
const familyKey = "sml.baseModels";
let preferredSort = sorts[0][0];
let preferredFamilies = [];
try {
  const storedSort = localStorage.getItem(sortKey);
  if (sorts.some(([key]) => key === storedSort)) preferredSort = storedSort;
  const storedFamilies = JSON.parse(localStorage.getItem(familyKey));
  if (Array.isArray(storedFamilies)) preferredFamilies = storedFamilies.filter((key) => typeof key === "string");
} catch { /* This browser does not allow persistent preferences. */ }

const familyValue = (type) => type ? `type:${type}` : "unknown";

function about() {
  const { dialog } = modal("Seventh Moon LoRA Studio", "sml-small");
  dialog.append(el("div", { className: "sml-form" }, el("img", {
    src: logo, alt: "Seventh Moon Labs", className: "sml-logo",
  }), el("p", { textContent: "Local LoRA library and stack loaders for ComfyUI." })));
}

export function library(root, { choose, active, expanded = false } = {}) {
  let cards = [];
  let loadRevision = 0;
  let lookup;
  let familyChoices = [];
  const selectedFamilies = new Set(preferredFamilies);
  const search = el("input", { type: "search", placeholder: "Search LoRAs…", "aria-label": "Search LoRAs" });
  const origin = select([["", "Any source"], ["Local", "Local"], ...origins.map(([, label]) => label)], "", "Source");
  const category = select([["", "Any category"]], "", "Category");
  const order = select(sorts, preferredSort, "Sort LoRAs");
  order.className = "sml-library-sort";
  const favorites = el("input", { type: "checkbox" });
  const withPrompt = el("input", { type: "checkbox" });
  const auto = el("input", { type: "checkbox", checked: automaticCivitaiEnabled() });
  const list = el("ul", { className: "sml-library-list", "aria-label": "LoRA results" });
  const resultCount = el("span", { className: "sml-muted" });
  const state = el("output", { role: "status", className: "sml-status" });
  const progress = el("span", { className: "sml-muted" });
  const backupFile = el("input", { type: "file", accept: ".json,.zip", hidden: true });
  const familyList = el("div", { className: "sml-family-list" });
  const familyStatus = el("span", { className: "sml-muted", role: "status" });
  const clearFamilies = button("Clear", () => {
    selectedFamilies.clear();
    for (const input of familyList.querySelectorAll("input")) input.checked = false;
    saveFamilies();
    familyList.querySelector("input")?.focus();
  }, { className: "sml-text-button", "aria-label": "Clear base model selections" });
  const familyFilter = el("fieldset", { className: "sml-family-filter" }, el("legend", { textContent: "Base models" }),
    familyList, el("div", { className: "sml-family-status" }, familyStatus, clearFamilies));
  const filterSummary = el("summary", { textContent: "Filters" });
  const filters = el("details", { className: "sml-popover sml-library-filters" }, filterSummary,
    el("div", { className: "sml-filter-panel" }, familyFilter, category, origin,
      el("label", { className: "sml-check" }, favorites, "Favorites"),
      el("label", { className: "sml-check" }, withPrompt, "Has a prompt")));
  const tools = el("details", { className: "sml-popover" }, el("summary", { textContent: "Tools" }),
    el("div", { className: "sml-tool-panel" },
      el("label", { className: "sml-check", title: "Look up files by SHA-256. Cards explicitly set to Private are skipped." },
        auto, "Auto Civitai lookup"),
      button("Rescan files", async () => { await load(true); startLookup(); }),
      !choose ? el("a", { href: url("/backup/zip"), download: "", textContent: "Export ZIP" }) : null,
      !choose ? el("a", { href: url("/backup/json"), download: "", textContent: "Export JSON" }) : null,
      !choose ? button("Import backup", () => backupFile.click()) : null,
      !choose ? button("About", about) : null));
  const expand = !choose && !expanded ? button("Expand", () => {
    const { dialog } = modal("LoRA Library", "sml-inventory");
    const content = el("div", { className: "sml-library-slot" });
    dialog.append(content);
    library(content, { active, expanded: true }).search.focus();
  }) : null;
  root.replaceChildren(el("div", { className: "sml sml-library", lang: "en" },
    el("div", { className: "sml-library-top" }, search, filters, tools, expand),
    el("div", { className: "sml-library-status" }, resultCount, progress, state, order),
    list, backupFile));

  function options(control, label, values) {
    const selected = control.value;
    control.replaceChildren(new Option(label, ""), ...values);
    if ([...control.options].some((option) => option.value === selected)) control.value = selected;
  }

  function saveFamilies() {
    preferredFamilies = [...selectedFamilies];
    try { localStorage.setItem(familyKey, JSON.stringify(preferredFamilies)); }
    catch { /* The current session keeps the selected base models. */ }
    updateFilterCount();
    render();
  }

  function updateFilterCount() {
    const count = selectedFamilies.size + Number(Boolean(category.value)) + Number(Boolean(origin.value)) +
      Number(favorites.checked) + Number(withPrompt.checked);
    filterSummary.textContent = count ? `Filters (${count})` : "Filters";
    familyStatus.textContent = selectedFamilies.size ? `${selectedFamilies.size} selected` : "All base models";
    clearFamilies.disabled = !selectedFamilies.size;
  }

  function refreshFamilyChoices(choices) {
    if (choices.length === familyChoices.length && choices.every((key, index) => key === familyChoices[index])) return;
    const focused = familyList.contains(document.activeElement) ? document.activeElement.value : null;
    familyChoices = choices;
    const inputs = choices.map((key) => {
      const input = el("input", { type: "checkbox", value: key, checked: selectedFamilies.has(key) });
      input.onchange = () => {
        if (input.checked) selectedFamilies.add(key);
        else selectedFamilies.delete(key);
        saveFamilies();
      };
      return el("label", { className: "sml-check" }, input, key === "unknown" ? "Unassigned" : key.slice(5));
    });
    familyList.replaceChildren(...inputs);
    if (focused) [...familyList.querySelectorAll("input")].find((input) => input.value === focused)?.focus();
  }

  async function load(rescan = false, quiet = false) {
    const revision = ++loadRevision;
    if (!quiet) state.textContent = rescan ? "Scanning files…" : "Loading…";
    try {
      const response = await request(rescan ? "/scan" : "/catalog", rescan ? "POST" : "GET");
      if (revision !== loadRevision || !root.isConnected) return;
      cards = response.filter((card) => !choose || card.present).map((card) => {
        const data = card.data;
        const name = display(card);
        return { card, name, searchText: normalize([name, data.name, card.file, data.type, data.author,
          data.category, ...(data.tags ?? [])].join(" ")) };
      });
      const families = new Set([...selectedFamilies, ...cards.map(({ card }) => familyValue(card.data.type))]);
      const unassigned = families.delete("unknown");
      refreshFamilyChoices([...families].sort(collator.compare).concat(unassigned ? ["unknown"] : []));
      const categories = [...new Set(cards.map(({ card }) => card.data.category).filter(Boolean))].sort(collator.compare);
      options(category, "Any category", categories.map((name) => new Option(name, name)));
      if (!quiet) state.textContent = "";
      updateFilterCount();
      sortCards();
      render();
    } catch (error) { if (revision === loadRevision) state.textContent = error.message; }
  }

  function startLookup() {
    if (lookup || !auto.checked || !root.isConnected) return;
    lookup = watchCivitai(root, () => load(false, true), (job) => {
      progress.textContent = job.running && job.total ? `Civitai ${job.checked}/${job.total}` : "";
    }).finally(() => { lookup = null; progress.textContent = ""; });
  }

  function sortCards() {
    const [mode, direction] = order.value.split("-");
    const sign = direction === "desc" ? -1 : 1;
    const field = mode === "size" ? "file_size_bytes" : "file_modified_ms";
    cards.sort((a, b) => {
      if (mode === "card") {
        const byUpdate = b.card.updated.localeCompare(a.card.updated);
        if (byUpdate) return byUpdate;
      } else if (mode !== "name") {
        const first = a.card[field], second = b.card[field];
        if (Number.isFinite(first) !== Number.isFinite(second)) return Number.isFinite(first) ? -1 : 1;
        if (Number.isFinite(first) && first !== second) return sign * (first - second);
      }
      const byName = collator.compare(a.name, b.name);
      return (mode === "name" ? sign * byName : byName) || collator.compare(a.card.file, b.card.file);
    });
  }

  function render() {
    const [mode] = order.value.split("-");
    const query = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
    const results = cards.filter(({ card, searchText }) => {
      const data = card.data;
      return (!selectedFamilies.size || selectedFamilies.has(familyValue(data.type))) &&
        (!origin.value || cardSource(card) === origin.value) && (!category.value || data.category === category.value) &&
        (!favorites.checked || data.favorite) && (!withPrompt.checked || card.has_prompt) &&
        query.every((term) => searchText.includes(term));
    });
    resultCount.textContent = results.length === cards.length ? `${results.length} LoRAs` : `${results.length} of ${cards.length} LoRAs`;
    const focusKey = list.contains(document.activeElement) ? document.activeElement.dataset.focusKey : null;
    const nodes = results.map(({ card, name }) => {
      const inspect = () => openInfo({ key: card.id, onChange: () => load(false, true) });
      const title = button((card.data.favorite ? "★ " : "") + name, inspect,
        { className: "sml-library-name", title: card.file });
      title.dataset.focusKey = card.id + ":details";
      const share = button(choose ? "Add" : "+", () => {
        if (choose) choose(card);
        else state.textContent = active?.(card) ? "Added to the active stack." : "Select an SML Power LoRA node first.";
      }, { disabled: !card.present, title: "Add to stack", "aria-label": "Add " + name + " to stack" });
      share.dataset.focusKey = card.id + ":add";
      const cover = card.tile ? el("img", { src: imageUrl({ id: card.tile }, "thumbnail"), alt: "", loading: "lazy",
        decoding: "async", width: 44, height: 44 }) : null;
      if (cover) cover.onerror = () => { cover.hidden = true; };
      const details = [card.data.type, card.data.category, cardSource(card),
        !card.present ? "File missing" : null].filter(Boolean).join(" · ");
      const fileMetric = mode === "size" ? formatFileSize(card.file_size_bytes) :
        mode === "date" ? formatFileDate(card.file_modified_ms) : "";
      return el("li", { className: "sml-library-row" }, el("span", { className: "sml-list-cover", "aria-hidden": "true" }, cover),
        el("div", { className: "sml-list-details" }, title, el("span", { className: "sml-muted", textContent: details }),
          fileMetric ? el("span", { className: "sml-file-metric", textContent: fileMetric }) : null),
        !choose ? button("⧉", async () => {
          try { await copy(card.file); state.textContent = "Filename copied."; }
          catch (error) { state.textContent = error.message; }
        }, { className: "sml-text-button sml-copy-name", title: "Copy filename", "aria-label": "Copy filename for " + name }) : null, share);
    });
    list.replaceChildren(...(nodes.length ? nodes : [el("li", { className: "sml-list-empty", textContent: "No matching LoRAs." })]));
    if (focusKey) [...list.querySelectorAll("[data-focus-key]")].find((item) => item.dataset.focusKey === focusKey)?.focus({ preventScroll: true });
  }

  search.oninput = render;
  for (const field of [origin, category, favorites, withPrompt]) field.onchange = () => { updateFilterCount(); render(); };
  order.onchange = () => {
    preferredSort = order.value;
    try { localStorage.setItem(sortKey, preferredSort); }
    catch { /* The current session still uses this sort. */ }
    sortCards();
    render();
    list.scrollTop = 0;
  };
  auto.onchange = () => {
    setAutomaticCivitai(auto.checked);
    if (auto.checked) startLookup();
    else {
      progress.textContent = "";
      request("/civitai/auto", "DELETE").catch((error) => { state.textContent = error.message; });
    }
  };
  backupFile.onchange = async () => {
    const file = backupFile.files[0];
    backupFile.value = "";
    if (!file) return;
    state.textContent = "Importing…";
    try {
      const result = await request("/backup/" + (file.name.toLowerCase().endsWith(".zip") ? "zip" : "json"), "POST", file);
      await load();
      state.textContent = `${result.loras} cards read · ${result.media} examples added`;
    } catch (error) { state.textContent = error.message; }
  };
  updateFilterCount();
  load().then(startLookup);
  return { search };
}

export function pickLoRA(choose) {
  const { dialog } = modal("Add LoRA", "sml-picker");
  const root = el("div", { className: "sml-library-slot" });
  dialog.append(root);
  library(root, { choose: (card) => { choose(card); dialog.close(); } }).search.focus();
}
