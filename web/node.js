import { openInfo } from "./info.js";
import { pickLoRA } from "./library.js";
import { button, categoryField, categoryName, display, el, modal, promptField, request } from "./ui.js";

const nodeControls = new WeakMap();
const nodeMenus = new WeakMap();
const lastNodes = new WeakMap();
let catalogueRequest;
const defaultLayout = () => ({ grouped: false, collapsed: [] });
const emptyStack = () => ({ version: 1, enabled: true, rows: [], layout: defaultLayout() });

function stackLabels() {
  catalogueRequest ??= request("/catalog?view=stack").then((list) => {
    const index = new Map();
    for (const card of list) {
      index.set(card.id, card);
      index.set(card.file, card);
    }
    return index;
  }).finally(() => { catalogueRequest = undefined; });
  return catalogueRequest;
}

function nodeMenu(anchor, label, content) {
  const alreadyOpen = nodeMenus.get(anchor);
  if (alreadyOpen?.matches(":popover-open")) {
    alreadyOpen.hidePopover();
    return;
  }
  const panel = el("div", { className: "sml sml-node-menu-actions sml-node-popover", lang: "en",
    role: "group", "aria-label": label });
  if (typeof panel.showPopover !== "function") {
    const { dialog } = modal(label, "sml-node-menu");
    panel.classList.remove("sml-node-popover");
    panel.append(...content(() => dialog.close()).filter(Boolean));
    dialog.append(panel);
    return;
  }
  panel.popover = "auto";
  const close = () => panel.hidePopover();
  panel.append(...content(close).filter(Boolean));
  panel.addEventListener("pointerdown", (event) => event.stopPropagation());
  panel.addEventListener("keydown", (event) => event.stopPropagation());
  const listeners = new AbortController();
  panel.addEventListener("toggle", (event) => {
    if (event.newState === "closed") {
      if (nodeMenus.get(anchor) === panel) {
        anchor.setAttribute("aria-expanded", "false");
        nodeMenus.delete(anchor);
      }
      listeners.abort();
      panel.remove();
    }
  });
  document.body.append(panel);
  nodeMenus.set(anchor, panel);
  panel.showPopover({ source: anchor });
  anchor.setAttribute("aria-expanded", "true");
  const box = anchor.getBoundingClientRect();
  const hostBox = anchor.closest(".sml-node").getBoundingClientRect();
  const right = hostBox.right + 8, left = hostBox.left - panel.offsetWidth - 8;
  const side = right + panel.offsetWidth <= innerWidth - 8 ? right : left >= 8 ? left : null;
  const below = hostBox.bottom + 6, above = hostBox.top - panel.offsetHeight - 6;
  const x = side ?? Math.min(box.right - panel.offsetWidth, innerWidth - panel.offsetWidth - 8);
  const y = side !== null ? box.top : below + panel.offsetHeight > innerHeight - 8 && above >= 8 ? above : below;
  panel.style.left = `${Math.max(8, x)}px`;
  panel.style.top = `${Math.max(8, Math.min(y, innerHeight - panel.offsetHeight - 8))}px`;
  document.addEventListener("wheel", (event) => { if (!panel.contains(event.target)) close(); },
    { capture: true, passive: true, signal: listeners.signal });
  window.addEventListener("resize", close, { signal: listeners.signal });
  panel.querySelector("button:not(:disabled)")?.focus({ preventScroll: true });
}

export async function addToActiveNode(app, card) {
  const graph = app.canvas?.graph ?? app.graph;
  const loaders = (graph?.nodes ?? graph?._nodes ?? []).filter((node) => nodeControls.has(node));
  if (!card.present || !loaders.length) return false;
  const selected = new Set([...Object.values(app.canvas?.selected_nodes ?? {}), ...(app.canvas?.selectedItems ?? [])]);
  const selectedLoaders = loaders.filter((node) => selected.has(node));
  const targets = selectedLoaders.length ? selectedLoaders : loaders;
  const last = lastNodes.get(graph);

  function add(node) {
    if (node.graph !== graph) return false;
    if (nodeControls.get(node).add(card) === false) return null;
    lastNodes.set(graph, node);
    return true;
  }

  if (targets.length === 1) return add(targets[0]);
  if (targets.includes(last)) return add(last);

  const { dialog } = modal("Choose a LoRA loader", "sml-small");
  return new Promise((resolve) => {
    dialog.addEventListener("close", () => resolve(null), { once: true });
    dialog.append(el("div", { className: "sml-form" }, targets.map((node) =>
      button(`${node.title || "SML Power LoRA"} · #${node.id}`, () => {
        resolve(add(node));
        dialog.close();
      }))));
  });
}

export function installWidget(node) {
  const type = node.comfyClass || node.type;
  const originalIndex = node.widgets?.findIndex((widget) => widget.name === "sml_stack");
  if (!type?.startsWith("SMLPowerLoRA") || originalIndex === undefined || originalIndex < 0 || typeof node.addDOMWidget !== "function") return;
  const withClip = type === "SMLPowerLoRAWithCLIP";
  const rowHeight = withClip ? 42 : 30;
  const original = node.widgets[originalIndex];
  let state = emptyStack();
  let invalid;
  let baseHeight = 0;
  let resizeFrame = 0;
  let rowsHeight = 0;
  const cards = new Map();
  const rows = el("div", { className: "sml-node-rows" });
  const host = el("div", { className: "sml sml-node", lang: "en" });
  const toggle = el("input", { className: "sml-node-toggle", type: "checkbox", checked: true, "aria-label": "Enable stack" });
  const stackStatus = el("span", { textContent: "Enabled" });
  const heading = el("label", { className: "sml-check", title: "Enable this stack" }, toggle, stackStatus);
  const info = el("span", { className: "sml-node-status", role: "status" });
  const options = button("…", openStackOptions, { className: "sml-node-icon", title: "Stack options",
    "aria-label": "Stack options", "aria-expanded": "false" });
  const add = button("+ Add LoRA", () => pickLoRA(addCard), { className: "sml-node-add" });
  host.append(el("div", { className: "sml-node-header" }, heading,
    el("div", { className: "sml-actions" }, add, options)), rows, info);
  host.addEventListener("pointerdown", (event) => {
    if (node.graph) lastNodes.set(node.graph, node);
    event.stopPropagation();
  });
  host.addEventListener("keydown", (event) => event.stopPropagation());
  host.addEventListener("wheel", (event) => {
    if (rows.scrollHeight > rows.clientHeight && rows.contains(event.target)) event.stopPropagation();
  });

  function getValue() { return invalid ?? JSON.stringify(state); }

  function setValue(raw) {
    cards.clear();
    try {
      const data = typeof raw === "string" ? JSON.parse(raw) : raw;
      if (!data || (data.version !== undefined && data.version !== 1) || !Array.isArray(data.rows) ||
          (data.enabled !== undefined && typeof data.enabled !== "boolean")) throw new Error();
      const layout = { grouped: data.layout?.grouped === true,
        collapsed: Array.isArray(data.layout?.collapsed) ? [...new Set(data.layout.collapsed.map(categoryName))] : [] };
      state = { version: data.version ?? 1, enabled: data.enabled !== false, layout,
        rows: data.rows.map((row) => {
          if (typeof row?.file !== "string" || !row.file ||
              (row.enabled !== undefined && typeof row.enabled !== "boolean") ||
              (row.triggers != null && (!Array.isArray(row.triggers) ||
                row.triggers.some((word) => typeof word !== "string")))) throw new Error();
          const strength = row.strength === undefined ? 1 : row.strength;
          const clip = row.strength_clip === undefined ? strength : row.strength_clip;
          if (![strength, clip].every((value) => Number.isFinite(value) && Math.abs(value) <= 100)) throw new Error();
          return { ...row, strength, category: categoryName(row.category), triggers: row.triggers || [],
            ...(withClip ? { strength_clip: clip } : {}) };
        }) };
      invalid = undefined;
      render();
      hydrate();
    } catch {
      state = emptyStack();
      invalid = typeof raw === "string" ? raw : JSON.stringify(raw) ?? "";
      render();
    }
  }

  function minHeight() {
    // The canvas DOM-widget wrapper reserves 16 px around the widget content.
    return 50 + (rowsHeight ? Math.min(rowsHeight, 252) + 4 : 0) + (invalid !== undefined ? 24 : 0);
  }

  node.widgets.splice(originalIndex, 1);
  original.onRemove?.();
  const widget = node.addDOMWidget("sml_stack", "sml_stack", host, {
    getValue, setValue, getMinHeight: minHeight, getMaxHeight: minHeight, hideOnZoom: false, serialize: true,
  });
  widget.options ??= {};
  widget.options.serialize = true;
  widget.computeSize = (width) => [width, minHeight()];
  widget.serializeValue = () => invalid ?? JSON.stringify({ version: state.version, enabled: state.enabled,
    rows: state.rows.map(({ id, file, enabled, strength, strength_clip, triggers }) => ({ id, file, enabled, strength, triggers,
      ...(withClip ? { strength_clip } : {}) })) });

  function createRow(card) {
    const strength = card.data.strength ?? 1;
    return { id: card.id, file: card.file, enabled: true, strength,
      ...(withClip ? { strength_clip: strength } : {}),
      category: card.data.category?.trim().slice(0, 120) || undefined, triggers: [] };
  }

  function groupFor(row) {
    return row.category ?? (cards.get(row.id) || cards.get(row.file))?.data.category?.trim().slice(0, 120) ?? "";
  }

  function groupedRows() {
    const groups = new Map();
    for (const row of state.rows) {
      const group = groupFor(row);
      if (!groups.has(group)) groups.set(group, []);
      groups.get(group).push(row);
    }
    return groups;
  }

  function renderRow(row) {
    const card = cards.get(row.id) || cards.get(row.file);
    const label = card ? display(card) : row.file.split("/").pop();
    const active = el("input", { type: "checkbox", checked: row.enabled !== false, "aria-label": `Enable ${label}` });
    active.onchange = () => { row.enabled = active.checked; commit(false); };
    const strength = strengthControl(row, "strength", label, withClip ? "MODEL" : null);
    const clipStrength = withClip ? strengthControl(row, "strength_clip", label, "CLIP") : null;
    const changeFile = button(label, () => pickLoRA((selected) => {
      const rowIndex = state.rows.indexOf(row);
      if (rowIndex < 0 || selected.file === row.file) return;
      remember(selected);
      state.rows[rowIndex] = { ...createRow(selected), enabled: row.enabled };
      reveal(state.rows[rowIndex]);
      commit();
    }), { className: "sml-node-name", title: card?.present === false ? `File missing · ${row.file}` : row.file });
    const open = button("ⓘ", () => openRow(row), { className: "sml-node-icon sml-node-info", title: "LoRA details", "aria-label": `Inspect ${label}` });
    const classes = ["sml-node-row", withClip && "sml-row-clip", card?.present === false && "sml-missing"];
    return el("div", { className: classes.filter(Boolean).join(" ") },
      active, changeFile, strength, clipStrength, open,
      button("…", (event) => openRowOptions(event.currentTarget, row, label), { className: "sml-node-icon", title: "LoRA options",
        "aria-label": `Options for ${label}`, "aria-expanded": "false" }),
      button("🗑︎", () => removeRow(row), { className: "sml-node-icon sml-node-trash", title: "Remove from stack",
        "aria-label": `Remove ${label} from stack` }));
  }

  function strengthControl(row, field, label, branch) {
    const controlLabel = branch ? branch + " strength" : "Strength";
    const input = el("input", { type: "number", value: row[field], min: -100, max: 100, step: "any",
      "aria-label": `${controlLabel} for ${label}` });
    const increase = button("▴", () => adjust(1), {
      title: "Increase by 0.05", "aria-label": `Increase ${controlLabel.toLowerCase()} for ${label}`,
    });
    const decrease = button("▾", () => adjust(-1), {
      title: "Decrease by 0.05", "aria-label": `Decrease ${controlLabel.toLowerCase()} for ${label}`,
    });
    function syncButtons() {
      increase.disabled = row[field] >= 100;
      decrease.disabled = row[field] <= -100;
    }
    function adjust(direction) {
      const current = row[field] ?? row.strength ?? 1;
      const next = Number((current + direction * 0.05).toFixed(12));
      row[field] = Math.max(-100, Math.min(100, next));
      input.value = row[field];
      syncButtons();
      commit(false);
    }
    input.oninput = () => {
      if (input.value !== "" && input.validity.valid) {
        row[field] = input.valueAsNumber;
        syncButtons();
        commit(false);
      }
    };
    input.onblur = () => { input.value = row[field]; };
    input.onkeydown = (event) => {
      if (event.key === "ArrowUp" || event.key === "ArrowDown") {
        event.preventDefault();
        adjust(event.key === "ArrowUp" ? 1 : -1);
      }
    };
    syncButtons();
    return el("div", { className: "sml-branch-strength" },
      branch ? el("span", { textContent: branch }) : null,
      el("div", { className: "sml-strength-box" }, input,
        el("span", { className: "sml-strength-buttons" }, increase, decrease)));
  }

  function render() {
    toggle.disabled = invalid !== undefined;
    toggle.checked = state.enabled;
    stackStatus.textContent = state.enabled ? "Enabled" : "Bypassed";
    const scrollTop = rows.scrollTop;
    rows.replaceChildren();
    if (!state.layout.grouped) {
      rowsHeight = state.rows.length * rowHeight;
      for (const row of state.rows) rows.append(renderRow(row));
    } else {
      rowsHeight = 0;
      for (const [group, entries] of groupedRows()) {
        const closed = state.layout.collapsed.includes(group);
        const title = group || "Uncategorized";
        const toggleGroup = button("", () => {
          state.layout.collapsed = closed ? state.layout.collapsed.filter((key) => key !== group) : [...state.layout.collapsed, group];
          commit();
          [...rows.querySelectorAll(".sml-node-group")].find((control) => control.dataset.group === group)?.focus();
        }, { className: "sml-node-group", "aria-expanded": String(!closed), "aria-label": `${title}, ${entries.length} LoRA` });
        toggleGroup.dataset.group = group;
        toggleGroup.append(el("span", { "aria-hidden": "true", textContent: closed ? "▸" : "▾" }),
          el("span", { textContent: title }), el("span", { className: "sml-count", textContent: String(entries.length) }));
        rows.append(toggleGroup);
        rowsHeight += 26;
        if (!closed) {
          for (const row of entries) rows.append(renderRow(row));
          rowsHeight += entries.length * rowHeight;
        }
      }
    }
    rowsHeight += 3 * Math.max(0, rows.childElementCount - 1);
    rows.hidden = !rows.childElementCount;
    rows.scrollTop = scrollTop;
    info.textContent = invalid !== undefined ? "Unreadable stack. Add a LoRA to rebuild it." : "";
    if (resizeFrame) return;
    resizeFrame = requestAnimationFrame(() => {
      resizeFrame = 0;
      if (node.flags?.collapsed) return;
      const width = Math.max(withClip ? 360 : 320, node.size[0]);
      const height = Math.max(node.computeSize()[1], minHeight() + 60);
      if (height === baseHeight && width === node.size[0]) return;
      const extra = baseHeight ? Math.max(0, node.size[1] - baseHeight) : 0;
      baseHeight = height;
      node.setSize([width, height + extra]);
      node.setDirtyCanvas(true, true);
    });
  }

  function remember(card) {
    const { name, display_name, category } = card.data;
    const label = { id: card.id, file: card.file, present: card.present, data: { name, display_name, category } };
    cards.set(card.id, label);
    cards.set(card.file, label);
  }

  async function hydrate() {
    const current = state;
    if (!current.rows.length) return;
    try {
      const index = await stackLabels();
      if (current !== state) return;
      for (const row of current.rows) {
        const card = index.get(row.id) || index.get(row.file);
        if (card && !cards.has(card.id)) remember(card);
      }
      render();
    } catch { /* la configuration du workflow reste utilisable hors ligne */ }
  }

  function addCard(card) {
    if (invalid !== undefined && !window.confirm("Replace the unreadable stack with a new one?")) return false;
    remember(card);
    const row = createRow(card);
    state.rows.push(row);
    reveal(row);
    commit();
    if (!state.layout.grouped) rows.scrollTop = rows.scrollHeight;
  }

  function reveal(row) {
    state.layout.collapsed = state.layout.collapsed.filter((group) => group !== groupFor(row));
  }

  function openStackOptions() {
    const groups = [...groupedRows().keys()];
    const allCollapsed = groups.every((group) => state.layout.collapsed.includes(group));
    nodeMenu(options, "Stack options", (close) => [
      invalid === undefined ? button(state.layout.grouped ? "Show application order" : "Group by category", () => {
        state.layout.grouped = !state.layout.grouped;
        commit();
        close();
      }) : null,
      state.layout.grouped && groups.length > 1 ? button(allCollapsed ? "Expand all groups" : "Collapse all groups", () => {
        state.layout.collapsed = allCollapsed ? [] : groups;
        commit();
        close();
      }) : null,
      button("Presets", () => { close(); openPresets(); })]);
  }

  function openRowOptions(anchor, row, label) {
    const index = state.rows.indexOf(row);
    const position = el("span", { className: "sml-muted", textContent: `Stack position ${index + 1} of ${state.rows.length}` });
    nodeMenu(anchor, `Options for ${label}`, (close) => [position,
      button("Move up", () => { close(); move(index, -1); }, { disabled: index <= 0 }),
      button("Move down", () => { close(); move(index, 1); }, { disabled: index >= state.rows.length - 1 }),
      button("Set category", () => { close(); editRowCategory(row, label); }),
      button("Remove from stack", () => { close(); removeRow(row); }, { className: "sml-node-remove" })]);
  }

  function editRowCategory(row, label) {
    const { dialog } = modal(`Category · ${label}`, "sml-small");
    const { input, list } = categoryField(groupFor(row), "Category in this stack");
    const save = () => {
      row.category = categoryName(input.value.trim());
      state.layout.grouped = true;
      reveal(row);
      commit();
    };
    input.oninput = save;
    const form = el("form", { className: "sml-form", onsubmit: (event) => {
      event.preventDefault();
      dialog.close();
    } }, el("label", {}, "Category in this stack", input), list,
    el("div", { className: "sml-actions" }, button("Use library category", () => {
      delete row.category;
      state.layout.grouped = true;
      reveal(row);
      commit();
      dialog.close();
    }), el("button", { type: "submit", className: "sml-primary", textContent: "Done" })));
    dialog.append(form);
    input.focus();
  }

  function move(index, delta) {
    const destination = index + delta;
    [state.rows[index], state.rows[destination]] = [state.rows[destination], state.rows[index]];
    commit();
  }

  function removeRow(row) {
    const index = state.rows.indexOf(row);
    if (index < 0) return;
    const focused = document.activeElement?.closest(".sml-node-row");
    const position = [...rows.querySelectorAll(".sml-node-row")].indexOf(focused);
    state.rows.splice(index, 1);
    commit();
    if (position >= 0) {
      const buttons = rows.querySelectorAll(".sml-node-trash");
      (buttons[Math.min(position, buttons.length - 1)] ?? add).focus({ preventScroll: true });
    }
  }

  function commit(redraw = true) {
    invalid = undefined;
    widget.callback?.(getValue());
    node.graph?.change();
    node.setDirtyCanvas(true, true);
    if (redraw) render();
  }

  function openRow(row) {
    const card = cards.get(row.id) || cards.get(row.file);
    openInfo({ key: card?.id ?? row.id, file: row.file,
      stack: { get: () => row.triggers, set: (words) => { row.triggers = words; commit(false); },
        useStrength: (strength) => { row.strength = strength; commit(); } },
      onChange: (changed) => {
        remember(changed);
        if (row.id === changed.id && row.file === changed.file) { render(); return; }
        row.id = changed.id;
        row.file = changed.file;
        commit();
      } });
  }

  async function openPresets() {
    const { dialog } = modal("Stack presets", "sml-small");
    const list = el("div", { className: "sml-form" });
    const status = el("output", { role: "status" });
    dialog.append(list);
    async function renderPresets() {
      try {
        const entries = await request("/presets");
        list.replaceChildren(button("Save current stack", async () => {
          const name = (await promptField("Save preset", "Preset name"))?.trim();
          if (!name) return;
          try {
            const current = await request("/presets");
            if (current.some((entry) => entry.name === name) && !window.confirm(`Replace preset "${name}"?`)) return;
            await request("/presets", "POST", { name, stack: state });
            await renderPresets();
          }
          catch (error) { status.textContent = error.message; }
        }, { className: "sml-primary", disabled: invalid !== undefined }), status,
        ...entries.map(({ name, stack }) => el("div", { className: "sml-actions" },
          button(name, () => {
            if (invalid !== undefined && !window.confirm("Replace the unreadable stack with this preset?")) return;
            setValue(stack);
            if (invalid === undefined) commit(false);
            dialog.close();
          }), button("×", async () => {
            if (!window.confirm(`Delete preset “${name}”?`)) return;
            try { await request(`/presets?name=${encodeURIComponent(name)}`, "DELETE"); await renderPresets(); }
            catch (error) { status.textContent = error.message; }
          }, { "aria-label": `Delete ${name}` }))));
      } catch (error) { list.replaceChildren(status); status.textContent = error.message; }
    }
    renderPresets();
  }

  toggle.onchange = () => {
    state.enabled = toggle.checked;
    stackStatus.textContent = state.enabled ? "Enabled" : "Bypassed";
    commit(false);
  };
  nodeControls.set(node, { add: addCard });
  setValue(original.value);
}
