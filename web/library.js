import { openInfo } from "./info.js";
import { assignCategoryBatch, categoryMenu, editCategory, editHiddenCategories, searchText as normalize } from "./categories.js";
import { baseModelName, baseModelSearch, baseModels } from "./civitai-models.js";
import { automaticCivitaiEnabled, button, cardSource, categoryName, copy, display, el, formatFileDate,
  formatFileSize, imageUrl, modal, origins, request, select, setAutomaticCivitai, url, watchCivitai } from "./ui.js";

const logo = new URL("./logo.png", import.meta.url).href;
const collator = new Intl.Collator("en", { sensitivity: "base", numeric: true });
const sorts = [
  ["name-asc", "Name · A–Z"], ["name-desc", "Name · Z–A"],
  ["size-desc", "File size · largest first"], ["size-asc", "File size · smallest first"],
  ["date-desc", "File date · newest first"], ["date-asc", "File date · oldest first"],
  ["card-desc", "Card updates · newest first"],
  ["model-asc", "Base model · A–Z"], ["model-desc", "Base model · Z–A"],
  ["category-asc", "Category · A–Z"], ["category-desc", "Category · Z–A"],
];
const groupings = [
  ["", "Group by…"], ["model", "Base model"], ["category", "Category"],
  ["model:category", "Base model → category"], ["category:model", "Category → base model"],
];
const sortKey = "sml.librarySort";
const familyKey = "sml.baseModels";
const layoutKey = "sml.libraryLayout";
const groupKey = "sml.libraryGrouped";
const hiddenKey = "sml.hiddenCategories";
const visibilityChanged = "sml-category-visibility-changed";
const catalogChanged = "sml-library-catalog-changed";
let preferredSort = sorts[0][0];
let preferredFamilies = [];
let preferredLayout = "list";
let preferredGrouping = "";
let hiddenCategories = new Set();
try {
  const storedSort = localStorage.getItem(sortKey);
  if (sorts.some(([key]) => key === storedSort)) preferredSort = storedSort;
  const storedFamilies = JSON.parse(localStorage.getItem(familyKey));
  if (Array.isArray(storedFamilies)) preferredFamilies = storedFamilies.filter((key) => typeof key === "string")
    .map((key) => key.startsWith("type:") ? familyValue(baseModelName(key.slice(5))) : key);
  if (localStorage.getItem(layoutKey) === "tiles") preferredLayout = "tiles";
  const storedGrouping = localStorage.getItem(groupKey);
  if (storedGrouping === "true") preferredGrouping = "category";
  else if (groupings.some(([key]) => key === storedGrouping)) preferredGrouping = storedGrouping;
} catch { /* This browser does not allow persistent preferences. */ }

function readHiddenCategories(value) {
  try {
    const saved = JSON.parse(value);
    if (Array.isArray(saved)) return new Set(saved.filter((name) => typeof name === "string" && name).map(categoryName));
  } catch { /* Ignore malformed preferences. */ }
  return new Set();
}

try { hiddenCategories = readHiddenCategories(localStorage.getItem(hiddenKey)); }
catch { /* The current session can still hide categories. */ }

function notifyLibraries(type, except, detail) {
  for (const panel of document.querySelectorAll(".sml-library")) {
    if (panel !== except) panel.dispatchEvent(new CustomEvent(type, { detail }));
  }
}

window.addEventListener("storage", (event) => {
  if (event.storageArea !== localStorage || (event.key !== hiddenKey && event.key !== null)) return;
  hiddenCategories = readHiddenCategories(event.newValue);
  notifyLibraries(visibilityChanged);
});

function familyValue(model) {
  return model ? `type:${model}` : "unknown";
}

function familyLabel(key) {
  return key === "unknown" ? "Unassigned" : key.slice(5);
}

function compareGroups(first, second, direction) {
  if (!first || !second) return Number(!first) - Number(!second);
  return direction * collator.compare(first, second);
}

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
  let familyOptions = [];
  let availableCategories = [];
  let existingCategories = [];
  const sidebar = !choose && !expanded;
  const canUseTiles = !sidebar;
  let layout = canUseTiles ? preferredLayout : "list";
  const selectedFamilies = new Set(preferredFamilies);
  const selectedCategories = new Set();
  const search = el("input", { type: "search", placeholder: "Search LoRAs…", "aria-label": "Search LoRAs" });
  const familySearch = el("input", { type: "search", placeholder: "Search base models…", "aria-label": "Search base models" });
  const origin = select([["", "Any source"], ["Local", "Local"], ...origins.map(([, label]) => label)], "", "Source");
  const order = select(sorts, preferredSort, "Sort LoRAs");
  order.className = "sml-library-sort";
  const favorites = el("input", { type: "checkbox" });
  const withPrompt = el("input", { type: "checkbox" });
  const showHidden = el("input", { type: "checkbox" });
  const showHiddenOption = el("label", { className: "sml-check", hidden: true }, showHidden, "Show hidden categories");
  const auto = el("input", { type: "checkbox", className: "sml-auto-lookup", checked: automaticCivitaiEnabled() });
  const list = el("div", { className: "sml-library-list", role: "region", "aria-label": "LoRA results" });
  const resultCount = el("span", { className: "sml-muted", role: "status", "aria-atomic": "true" });
  const state = el("output", { role: "status", className: "sml-status" });
  const progress = el("span", { className: "sml-muted" });
  const familyList = el("div", { className: "sml-family-list" });
  const noModels = el("span", { className: "sml-muted", hidden: true, textContent: "No matching base models." });
  const familyStatus = el("span", { className: "sml-muted", role: "status" });
  const grouping = select(groupings, preferredGrouping, "Group results");
  function saveGrouping() {
    preferredGrouping = grouping.value;
    try { localStorage.setItem(groupKey, preferredGrouping); }
    catch { /* The current session keeps the grouping. */ }
    render();
  }
  grouping.onchange = saveGrouping;
  const layoutButtons = canUseTiles ? ["list", "tiles"].map((value) =>
    button(value === "list" ? "List" : "Tiles", () => {
      preferredLayout = layout = value;
      try { localStorage.setItem(layoutKey, value); }
      catch { /* The current session keeps the layout. */ }
      render();
    }, { "aria-pressed": String(value === layout) })) : [];
  const clearFamilies = button("Clear", () => {
    selectedFamilies.clear();
    for (const input of familyList.querySelectorAll("input")) input.checked = false;
    saveFamilies();
    familySearch.focus();
  }, { className: "sml-text-button", "aria-label": "Clear base model selections" });
  const familyFilter = el("fieldset", { className: "sml-family-filter" }, el("legend", { textContent: "Base models" }),
    familySearch, familyList, noModels, el("div", { className: "sml-family-status" }, familyStatus, clearFamilies));
  const categoryFilter = button("Categories ▾", (event) => {
    filters.open = false;
    categoryMenu(event.currentTarget, [...existingCategories, ""], selectedCategories, {
      onChange: () => { updateFilterCount(); render(); },
      onCreate: async (name) => {
        await request("/categories", "POST", { category: name });
        await reloadAfterEdit();
        state.textContent = "Category created.";
      },
      onDelete: async (name) => {
        const result = await request("/categories", "DELETE", { category: name });
        selectedCategories.delete(name);
        await reloadAfterEdit();
        state.textContent = result.updated ? `${result.updated} moved to Unassigned.` : "Category deleted.";
      },
    });
  }, { "aria-label": "Categories", "aria-expanded": "false" });
  const filterSummary = el("summary", { textContent: "Filters" });
  const manageHidden = button("Hidden categories", () => {
    filters.open = false;
    filterSummary.focus();
    const previous = new Set(availableCategories.filter((name) => hiddenCategories.has(name)));
    editHiddenCategories(availableCategories, previous, (selected) => {
      const next = new Set(hiddenCategories);
      for (const name of previous) if (!selected.has(name)) next.delete(name);
      for (const name of selected) if (!previous.has(name)) next.add(name);
      hiddenCategories = next;
      try { localStorage.setItem(hiddenKey, JSON.stringify([...next])); }
      catch { /* The current session keeps the visibility choices. */ }
      notifyLibraries(visibilityChanged);
    });
  });
  const filters = el("details", { className: "sml-popover sml-library-filters" }, filterSummary,
    el("div", { className: "sml-filter-panel" }, familyFilter, origin,
      el("label", { className: "sml-check" }, favorites, "Favorites"),
      el("label", { className: "sml-check" }, withPrompt, "Has a prompt"), manageHidden, showHiddenOption));
  const tools = el("details", { className: "sml-popover" }, el("summary", { textContent: "Tools" }),
    el("div", { className: "sml-tool-panel" },
      el("label", { className: "sml-check", title: "Look up files by SHA-256. Cards explicitly set to Private are skipped." },
        auto, "Auto Civitai lookup"),
      button("Rescan files", async (event) => {
        const control = event.currentTarget;
        tools.open = false;
        control.disabled = true;
        try { await load(true); startLookup(); }
        finally { control.disabled = false; }
      }),
      !choose ? button("About", about) : null));
  const expand = sidebar ? button("Expand", () => {
    const { dialog } = modal("LoRA Library", "sml-inventory");
    const content = el("div", { className: "sml-library-slot" });
    dialog.append(content);
    library(content, { active, expanded: true }).search.focus();
  }) : null;
  const assignUnassigned = button("Assign LoRAs", () => openBatch("", true), { hidden: true, "aria-label": "Assign unassigned LoRAs" });
  const panel = el("div", { className: "sml sml-library", lang: "en" },
    el("div", { className: "sml-library-top" }, search, filters, categoryFilter, tools, button("Backups", openBackups), expand, grouping,
      layoutButtons.length ? el("div", { className: "sml-library-layout", role: "group", "aria-label": "Library view" }, layoutButtons) : null),
    el("div", { className: "sml-library-status" }, resultCount, progress, state, assignUnassigned, order),
    list);
  root.replaceChildren(panel);
  panel.addEventListener(catalogChanged, (event) => load(false, true, event.detail));
  panel.addEventListener(visibilityChanged, () => {
    showHidden.checked = false;
    state.textContent = "";
    refreshVisibility();
    render();
  });

  function saveFamilies() {
    preferredFamilies = [...selectedFamilies];
    try { localStorage.setItem(familyKey, JSON.stringify(preferredFamilies)); }
    catch { /* The current session keeps the selected base models. */ }
    updateFilterCount();
    render();
  }

  function updateFilterCount() {
    const count = selectedFamilies.size + Number(Boolean(origin.value)) +
      Number(favorites.checked) + Number(withPrompt.checked) + Number(showHidden.checked);
    filterSummary.textContent = count ? `Filters (${count})` : "Filters";
    familyStatus.textContent = selectedFamilies.size ? `${selectedFamilies.size} selected` : "All base models";
    clearFamilies.disabled = !selectedFamilies.size;
    categoryFilter.textContent = selectedCategories.size ? `Categories (${selectedCategories.size}) ▾` : "Categories ▾";
  }

  function refreshChoices(list, choices, previous, selected, label, changed) {
    if (choices.length === previous.length && choices.every((key, index) => key === previous[index])) return previous;
    const focused = list.contains(document.activeElement) ? document.activeElement.value : null;
    const inputs = choices.map((key) => {
      const input = el("input", { type: "checkbox", value: key, checked: selected.has(key) });
      input.onchange = () => {
        if (input.checked) selected.add(key);
        else selected.delete(key);
        changed();
      };
      return el("label", { className: "sml-check" }, input, label(key));
    });
    list.replaceChildren(...inputs);
    if (focused !== null) [...list.querySelectorAll("input")].find((input) => input.value === focused)?.focus();
    return choices;
  }

  function visibleCards() {
    return showHidden.checked || !hiddenCategories.size ? cards :
      cards.filter(({ categories }) => !categories.some((name) => hiddenCategories.has(name)));
  }

  function filterModelChoices() {
    const query = baseModelSearch(familySearch.value);
    const matches = familyOptions.filter((key) => baseModelSearch(familyLabel(key)).startsWith(query));
    noModels.hidden = matches.length > 0;
    familyChoices = refreshChoices(familyList, matches, familyChoices, selectedFamilies, familyLabel, saveFamilies);
  }

  function refreshVisibility() {
    showHiddenOption.hidden = !availableCategories.some((name) => hiddenCategories.has(name));
    if (showHiddenOption.hidden) showHidden.checked = false;
    const visible = visibleCards();
    const families = new Set([...baseModels.map(familyValue), ...selectedFamilies, ...visible.map(({ model }) => familyValue(model))]);
    const unassigned = families.delete("unknown");
    familyOptions = [...families].sort(collator.compare).concat(unassigned ? ["unknown"] : []);
    filterModelChoices();
    existingCategories = availableCategories.filter((name) => showHidden.checked || !hiddenCategories.has(name));
    for (const name of selectedCategories) if (name && !existingCategories.includes(name)) selectedCategories.delete(name);
    updateFilterCount();
  }

  function clearSearch() {
    search.value = familySearch.value = origin.value = "";
    favorites.checked = withPrompt.checked = showHidden.checked = false;
    selectedCategories.clear();
    selectedFamilies.clear();
    familyChoices = [];
    refreshVisibility();
    saveFamilies();
    list.scrollTop = 0;
    search.focus();
  }

  function fetchLibrary(rescan) {
    return Promise.all([
      request(rescan ? "/scan?view=library" : "/catalog?view=library", rescan ? "POST" : "GET"),
      request("/categories"),
    ]);
  }

  function reloadAfterEdit() {
    const data = fetchLibrary(false);
    notifyLibraries(catalogChanged, panel, data);
    return load(false, true, data);
  }

  async function load(rescan = false, quiet = false, data = fetchLibrary(rescan)) {
    const revision = ++loadRevision;
    if (!quiet) state.textContent = rescan ? "Scanning files…" : "Loading…";
    try {
      const [response, categories] = await data;
      if (revision !== loadRevision || !root.isConnected) return;
      availableCategories = categories;
      cards = response.filter((card) => !choose || card.present).map((card) => {
        const data = card.data;
        const name = display(card);
        return { card, name, model: baseModelName(data.type), categories: data.categories, category: data.category || "",
          searchText: normalize([name, data.name, card.file, data.type, data.author,
          ...data.categories, ...(data.tags ?? [])].join(" ")) };
      });
      if (!quiet) state.textContent = "";
      refreshVisibility();
      sortCards();
      render();
      if (rescan) notifyLibraries(catalogChanged, panel, data);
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
      } else if (mode === "category" || mode === "model") {
        const byGroup = compareGroups(a[mode], b[mode], sign);
        if (byGroup) return byGroup;
      } else if (mode !== "name") {
        const first = a.card[field], second = b.card[field];
        if (Number.isFinite(first) !== Number.isFinite(second)) return Number.isFinite(first) ? -1 : 1;
        if (Number.isFinite(first) && first !== second) return sign * (first - second);
      }
      const byName = collator.compare(a.name, b.name);
      return (mode === "name" ? sign * byName : byName) || collator.compare(a.card.file, b.card.file);
    });
  }

  function openBatch(name, unassignedOnly = false, model) {
    const candidates = visibleCards().filter((entry) => (model === undefined || entry.model === model) &&
      (!unassignedOnly || !entry.categories.length)).map(({ card }) => card);
    assignCategoryBatch(name, candidates, existingCategories, async (saved, updated) => {
      if (!grouping.value) {
        grouping.value = "category";
        saveGrouping();
      }
      await reloadAfterEdit();
      state.textContent = updated + " added to " + saved + ".";
    }, { unassignedOnly, onCreate: reloadAfterEdit });
  }

  function render() {
    const [mode, direction] = order.value.split("-");
    const onlyUnassigned = selectedCategories.size === 1 && selectedCategories.has("");
    const fields = grouping.value ? grouping.value.split(":") : onlyUnassigned ? ["category"] : [];
    if (fields.length) for (const entry of cards) entry.row = null;
    layoutButtons.forEach((control, index) => control.setAttribute("aria-pressed", String(layout === ["list", "tiles"][index])));
    const query = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
    const visible = visibleCards();
    const results = visible.filter(({ card, model, categories, searchText }) => {
      const data = card.data;
      return (!selectedFamilies.size || selectedFamilies.has(familyValue(model))) &&
        (!origin.value || cardSource(card) === origin.value) &&
        (!selectedCategories.size || (categories.length ? categories.some((name) => selectedCategories.has(name)) : selectedCategories.has(""))) &&
        (!favorites.checked || data.favorite) && (!withPrompt.checked || card.has_prompt) &&
        query.every((term) => searchText.includes(term));
    });
    assignUnassigned.hidden = !onlyUnassigned || grouping.value !== "model" || !results.length;
    resultCount.textContent = results.length === visible.length ? `${results.length} LoRAs` : `${results.length} of ${visible.length} LoRAs`;
    const focusKey = list.contains(document.activeElement) ? document.activeElement.dataset.focusKey : null;
    const renderCard = (entry) => {
      // Reuse controls while searching. Grouped cards may appear in several sections.
      if (!fields.length && entry.row && entry.layout === layout && entry.mode === mode) return entry.row;
      const { card, name } = entry;
      const inspect = () => openInfo({ key: card.id, onChange: reloadAfterEdit, categories: existingCategories });
      const title = button((card.data.favorite ? "★ " : "") + name, inspect,
        { className: "sml-library-name", title: card.file });
      title.dataset.focusKey = card.id + ":details";
      const add = card.present || sidebar ? button(sidebar ? "+" : "", async () => {
        if (choose) choose(card);
        else {
          const added = await active?.(card);
          if (added === true) state.textContent = "Added to the LoRA stack.";
          else if (added !== null) state.textContent = "Add an SML Power LoRA node to this graph first.";
        }
      }, { className: sidebar ? "sml-library-add-button" : "sml-library-add-target", disabled: !card.present,
        title: "Add to stack", "aria-label": "Add " + name + " to stack" }) : null;
      if (add) add.dataset.focusKey = card.id + ":add";
      const see = button("See", inspect, { title: "Open LoRA card", "aria-label": "See " + name });
      see.dataset.focusKey = card.id + ":see";
      const categorize = button("Category ▾", (event) => editCategory(event.currentTarget, card, existingCategories, reloadAfterEdit), {
        className: "sml-library-categorize", title: "Assign categories", "aria-label": "Categories for " + name, "aria-expanded": "false",
      });
      categorize.dataset.focusKey = card.id + ":category";
      const cover = card.tile ? el("img", { src: imageUrl({ id: card.tile }, "thumbnail"), alt: "", loading: "lazy",
        decoding: "async", width: 44, height: 44 }) : null;
      if (cover) cover.onerror = () => { cover.hidden = true; };
      const { type, categories } = card.data;
      const details = [type, ...categories.filter((name) => name !== type), cardSource(card),
        !card.present ? "File missing" : null].filter(Boolean).join(" · ");
      const fileMetric = mode === "size" ? formatFileSize(card.file_size_bytes) :
        mode === "date" ? formatFileDate(card.file_modified_ms) : "";
      const row = el("li", { className: sidebar ? "sml-library-row sml-library-row-sidebar" : "sml-library-row" }, sidebar ? null : add,
        el("span", { className: "sml-list-cover", "aria-hidden": "true" }, cover),
        el("div", { className: "sml-list-details" }, title, el("span", { className: "sml-muted", textContent: details }),
          fileMetric ? el("span", { className: "sml-file-metric", textContent: fileMetric }) : null),
        el("div", { className: "sml-library-card-actions" }, !choose && layout === "list" ? button("⧉", async () => {
          try { await copy(card.file); state.textContent = "Filename copied."; }
          catch (error) { state.textContent = error.message; }
        }, { className: "sml-text-button sml-copy-name", title: "Copy filename", "aria-label": "Copy filename for " + name }) : null,
        categorize, see),
        sidebar ? add : null);
      if (sidebar && card.present) row.onclick = (event) => {
        if (!event.target.closest("button")) add.click();
      };
      if (!fields.length) Object.assign(entry, { row, layout, mode });
      return row;
    };
    const grid = (cardsInGroup) => el("ul", { className: "sml-library-cards" + (layout === "tiles" ? " sml-library-tiles" : "") },
      cardsInGroup.map(renderCard));
    function renderGroups(entries, depth = 0, parentModel) {
      const field = fields[depth];
      if (!field) return grid(entries);
      const groups = new Map();
      for (const result of entries) {
        const names = field === "model" ? [result.model] : result.categories.length ? result.categories : [""];
        for (const name of names) {
          if (field === "category" && selectedCategories.size && !selectedCategories.has(name)) continue;
          if (!groups.has(name)) groups.set(name, []);
          groups.get(name).push(result);
        }
      }
      const sign = mode === field && direction === "desc" ? -1 : 1;
      const names = [...groups.keys()].sort((a, b) => compareGroups(a, b, sign));
      return names.map((name) => {
        const members = groups.get(name);
        const action = field === "category" ? button(name ? "Add LoRAs" : "Assign LoRAs",
          () => openBatch(name, !name, parentModel),
          { "aria-label": name ? "Add LoRAs to " + name : "Assign unassigned LoRAs" }) : null;
        const children = renderGroups(members, depth + 1, field === "model" ? name : parentModel);
        return el("section", { className: "sml-library-group" },
          el("div", { className: "sml-library-group-header" },
            el(depth ? "h4" : "h3", { textContent: name || (field === "model" ? "Unassigned base model" : "Unassigned") }),
            el("span", { className: "sml-muted", textContent: String(members.length) }), action), children);
      });
    }
    const filtered = query.length || selectedFamilies.size || selectedCategories.size ||
      origin.value || favorites.checked || withPrompt.checked;
    const resultsView = results.length ? renderGroups(results) :
      el("div", { className: "sml-list-empty" }, !cards.length
        ? "No LoRA files found. Check your ComfyUI loras folders, then choose Tools → Rescan files."
        : "No matching LoRAs.", filtered ? button("Clear search and filters", clearSearch) : null);
    list.replaceChildren(...[resultsView].flat());
    if (focusKey) [...list.querySelectorAll("[data-focus-key]")].find((item) => item.dataset.focusKey === focusKey)?.focus({ preventScroll: true });
  }

  search.oninput = () => { render(); list.scrollTop = 0; };
  familySearch.oninput = () => {
    filterModelChoices();
    familyList.scrollTop = 0;
  };
  showHidden.onchange = () => { refreshVisibility(); render(); };
  for (const field of [origin, favorites, withPrompt]) field.onchange = () => { updateFilterCount(); render(); };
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
  function openBackups() {
    const { dialog } = modal("LoRA Library Backups", "sml-small");
    const status = el("output", { role: "status", className: "sml-status" });
    const body = el("div", { className: "sml-backup-body" },
      el("p", { className: "sml-muted", textContent:
        "ZIP includes gallery media; JSON includes catalog information only. Neither contains LoRA weight files. Exports download to this browser." }),
      el("div", { className: "sml-actions" },
        el("a", { href: url("/backup/zip"), download: "", textContent: "Export ZIP" }),
        el("a", { href: url("/backup/json"), download: "", textContent: "Export JSON" })),
      status);
    if (!choose) {
      const fileInput = el("input", { type: "file", accept: ".json,.zip", hidden: true });
      const importButton = button("Import backup", () => fileInput.click());
      body.append(importButton, fileInput);
      fileInput.onchange = async () => {
        const file = fileInput.files[0];
        fileInput.value = "";
        if (!file || importButton.disabled) return;
        importButton.disabled = true;
        status.textContent = "Importing…";
        try {
          const result = await request("/backup/" + (file.name.toLowerCase().endsWith(".zip") ? "zip" : "json"), "POST", file);
          await reloadAfterEdit();
          const skipped = result.missing_local ? ` · ${result.missing_local} local examples skipped (original missing)` : "";
          const cardsRead = result.loras === 1 ? "1 card read" : `${result.loras} cards read`;
          const added = result.media === 1 ? "1 example added" : `${result.media} examples added`;
          status.textContent = `${cardsRead} · ${added}${skipped}`;
        } catch (error) {
          status.textContent = error.message;
        } finally {
          importButton.disabled = false;
        }
      };
    } else {
      body.append(el("p", { className: "sml-muted", textContent: "To import a backup, open SML LoRA Library from the sidebar." }));
    }
    dialog.append(body);
  }
  refreshVisibility();
  load().then(startLookup);
  return { search };
}

export function pickLoRA(choose) {
  const { dialog } = modal("Add LoRA", "sml-picker");
  const root = el("div", { className: "sml-library-slot" });
  dialog.append(root);
  library(root, { choose: (card) => { choose(card); dialog.close(); } }).search.focus();
}
