import { app } from "../../scripts/app.js";
import { library } from "./library.js";
import { addToActiveNode, installWidget } from "./node.js";
import { button, el, modal } from "./ui.js";

function migrateModelOnlyNodes(graph) {
  const modelOnly = "SMLPowerLoRA";
  for (const node of graph?.nodes ?? []) {
    const type = node.type;
    if (typeof type !== "string" || !type.startsWith(modelOnly) || type === modelOnly ||
        type === "SMLPowerLoRAWithCLIP" || node.inputs?.[0]?.type !== "MODEL" ||
        node.outputs?.length !== 2 || node.outputs[0].type !== "MODEL" || node.outputs[1].type !== "STRING") continue;
    node.type = modelOnly;
    if (node.properties?.["Node name for S&R"] === type) node.properties["Node name for S&R"] = modelOnly;
  }
  for (const subgraph of graph?.definitions?.subgraphs ?? []) migrateModelOnlyNodes(subgraph);
}

app.registerExtension({
  name: "SeventhMoon.LoRAStudio",
  beforeConfigureGraph(graph) { migrateModelOnlyNodes(graph); },
  setup() {
    document.head.append(el("link", { rel: "stylesheet", href: new URL("./studio.css", import.meta.url).href }));
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape") return;
      const menu = event.target.closest?.(".sml details.sml-popover[open]");
      if (!menu) return;
      event.preventDefault();
      event.stopPropagation();
      menu.open = false;
      menu.querySelector("summary").focus({ preventScroll: true });
    }, { capture: true });
    document.addEventListener("pointerdown", (event) => {
      for (const menu of document.querySelectorAll(".sml details.sml-popover[open]")) {
        if (!menu.contains(event.target)) menu.open = false;
      }
    }, { capture: true });
    const active = (card) => addToActiveNode(app, card);
    if (app.extensionManager?.registerSidebarTab) {
      app.extensionManager.registerSidebarTab({
        id: "seventh-moon-lora-library", title: "SML LoRA Library", tooltip: "LoRA Library",
        icon: "icon-[lucide--library-big]", type: "custom",
        render: (root) => {
          root.classList.add("sml-sidebar-slot");
          return library(root, { active });
        },
      });
    } else {
      document.body.append(button("SML LoRA Library", () => {
        const { dialog } = modal("SML LoRA Library", "sml-picker");
        const root = el("div");
        dialog.append(root);
        library(root, { active });
      }, { className: "sml sml-library-fallback" }));
    }
  },
  nodeCreated(node) { installWidget(node); },
});
