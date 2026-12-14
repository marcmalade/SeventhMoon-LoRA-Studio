import { button, categoryField, categoryName, display, el, modal, request } from "./ui.js";

export const searchText = (value) => value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();

export function categoryNames(cards) {
  return [...new Set(cards.map(({ data }) => data.category).filter(Boolean))]
    .sort((a, b) => a.localeCompare(b, undefined, { numeric: true, sensitivity: "base" }));
}

export function editHiddenCategories(existing, hidden, onSave) {
  const { dialog } = modal("Hidden categories", "sml-small");
  const names = [...new Set([...existing, ...hidden])].sort((a, b) => a.localeCompare(b));
  const choices = names.map((name) => el("label", { className: "sml-category-option" },
    el("input", { type: "checkbox", name: "category", value: name, checked: hidden.has(name) }),
    el("span", { textContent: name })));
  const form = el("form", { className: "sml-form", onsubmit: (event) => {
    event.preventDefault();
    onSave(new Set(new FormData(form).getAll("category")));
    dialog.close();
  } }, el("p", { textContent: "Checked categories are hidden by default in the library and picker in this browser." }),
    el("div", { className: "sml-category-items", role: "group", "aria-label": "Categories to hide" }, choices),
    el("div", { className: "sml-actions" }, button("Cancel", () => dialog.close()),
      el("button", { type: "submit", className: "sml-primary", textContent: "Save visibility" })));
  dialog.append(form);
}

export function editCategory(card, existing, onSave) {
  const { dialog } = modal("Add to category", "sml-small");
  const { input, list } = categoryField(card.data.category ?? "", "Category", existing);
  const status = el("output", { role: "status" });
  const form = el("form", { className: "sml-form" });
  const save = el("button", { type: "submit", className: "sml-primary", textContent: "Save category" });
  form.onsubmit = async (event) => {
    event.preventDefault();
    save.disabled = true;
    try {
      const updated = await request("/cards/" + card.id, "PATCH", { category: categoryName(input.value.trim()) || null });
      dialog.close();
      onSave(updated);
    } catch (error) {
      status.textContent = error.message;
      save.disabled = false;
    }
  };
  form.append(el("label", {}, "Category", input, list), status,
    el("div", { className: "sml-actions" }, button("Cancel", () => dialog.close()), save));
  dialog.append(form);
  input.focus();
  input.select();
}

export function assignCategoryBatch(name, cards, existing, onSave, unassignedOnly = false) {
  const title = unassignedOnly ? "Assign unassigned LoRAs" : name ? "Add LoRAs to " + name : "New category";
  const { dialog } = modal(title, "sml-category-dialog");
  const { input, list } = categoryField(name, "Category", existing);
  const search = el("input", { type: "search", placeholder: "Search by name or filename…", "aria-label": "Search LoRAs to categorize" });
  const startsWith = el("input", { type: "checkbox" });
  const items = el("div", { className: "sml-category-items", role: "group", "aria-label": "LoRAs to categorize" });
  const info = el("span", { className: "sml-muted", role: "status" });
  const errorLine = el("output", { role: "status" });
  const form = el("form", { className: "sml-form" });
  const save = el("button", { type: "submit", className: "sml-primary",
    textContent: unassignedOnly ? "Assign selected LoRAs" : "Add selected LoRAs" });
  const selected = new Set();
  const searchable = cards.map((card) => ({
    card, name: searchText(display(card)), filename: searchText(card.file.split("/").pop()),
    text: searchText([display(card), card.file, card.data.category].join(" ")),
  }));
  let matches = [];
  let saving = false;
  const selectVisible = button("Select visible", () => {
    for (const card of matches) selected.add(card.id);
    render();
  });
  const clear = button("Clear selection", () => { selected.clear(); render(); });

  function updateSelection() {
    const category = categoryName(input.value.trim());
    const count = searchable.filter(({ card }) => selected.has(card.id) && card.data.category !== category).length;
    info.textContent = matches.length + " shown · " + count + " selected";
    selectVisible.disabled = saving || matches.every((card) => selected.has(card.id));
    clear.disabled = saving || !selected.size;
    save.disabled = saving || !category || !count;
  }

  function render() {
    const category = categoryName(input.value.trim());
    const query = searchText(search.value.trim());
    const terms = query.split(/\s+/).filter(Boolean);
    matches = searchable.filter(({ card, name, filename, text }) =>
      (!category || card.data.category !== category) && (startsWith.checked
        ? name.startsWith(query) || filename.startsWith(query)
        : terms.every((term) => text.includes(term))))
      .map(({ card }) => card);
    const rows = matches.map((card) => {
      const check = el("input", { type: "checkbox", checked: selected.has(card.id), disabled: saving });
      check.onchange = () => {
        if (check.checked) selected.add(card.id);
        else selected.delete(card.id);
        updateSelection();
      };
      return el("label", { className: "sml-category-option" }, check, el("span", {},
        el("strong", { textContent: display(card) }),
        el("span", { className: "sml-muted", textContent: card.file + (card.data.category ? " · " + card.data.category : "") })));
    });
    items.replaceChildren(...(rows.length ? rows : [el("span", { textContent: "No matching LoRAs." })]));
    updateSelection();
  }

  search.oninput = input.oninput = render;
  startsWith.onchange = render;
  form.onsubmit = async (event) => {
    event.preventDefault();
    if (save.disabled) return;
    saving = true;
    render();
    try {
      const category = categoryName(input.value.trim());
      const ids = searchable.filter(({ card }) => selected.has(card.id) && card.data.category !== category)
        .map(({ card }) => card.id);
      const result = await request("/categories/assign", "POST", { ids, category });
      dialog.close();
      onSave(category, result.updated);
    } catch (error) {
      errorLine.textContent = error.message;
      saving = false;
      render();
    }
  };
  dialog.append(form);
  if (!name) form.append(el("label", {}, "Category name", input, list));
  form.append(search,
    el("div", { className: "sml-actions" }, el("label", { className: "sml-check" }, startsWith, "Starts with"),
      selectVisible, clear, info), items, errorLine,
    el("div", { className: "sml-actions" }, button("Cancel", () => dialog.close()), save));
  render();
  (name ? search : input).focus();
}
