import { createContext } from "react";
import type { DockviewApi, SerializedDockview } from "dockview-react";

export interface PanelEntry {
  id: string;
  title: string;
  element: HTMLElement;
}

export type PublishLayout = (layout: SerializedDockview) => void;

function isSerializedDockview(value: unknown): value is SerializedDockview {
  const candidate = value as {
    grid?: { root?: { type?: unknown } };
    panels?: unknown;
  } | null;
  return (
    typeof candidate === "object" &&
    candidate !== null &&
    candidate.grid?.root?.type === "branch" &&
    typeof candidate.panels === "object" &&
    candidate.panels !== null
  );
}

export class Workspace {
  private panels = new Map<string, PanelEntry>();
  private api: DockviewApi | undefined;
  private publish: PublishLayout | undefined;
  private cleanup: Array<() => void> = [];
  /** JSON of the last layout known to both Dockview and Dash. */
  private synced: string | undefined;
  private dirty = false;
  private pointerDown = false;

  attach(api: DockviewApi, host: HTMLElement, publish: PublishLayout): void {
    this.api = api;
    this.publish = publish;
    this.synced = undefined;
    this.dirty = false;
    this.pointerDown = false;

    const win = host.ownerDocument.defaultView ?? window;
    const press = () => {
      this.pointerDown = true;
    };
    const release = () => {
      this.pointerDown = false;
      this.flush();
    };
    host.addEventListener("pointerdown", press, true);
    win.addEventListener("pointerup", release, true);
    win.addEventListener("pointercancel", release, true);
    const layoutChange = api.onDidLayoutChange(() => {
      this.dirty = true;
      this.flush();
    });
    this.cleanup = [
      () => host.removeEventListener("pointerdown", press, true),
      () => win.removeEventListener("pointerup", release, true),
      () => win.removeEventListener("pointercancel", release, true),
      () => layoutChange.dispose(),
    ];

    for (const panel of this.panels.values()) this.add(panel);
  }

  detach(): void {
    for (const dispose of this.cleanup) dispose();
    this.cleanup = [];
    this.api = undefined;
    this.publish = undefined;
  }

  /**
   * Apply a layout supplied by Dash. Declared children stay authoritative:
   * layout entries for undeclared panels are dropped, and declared panels
   * missing from the layout are added back afterwards.
   */
  setLayout(value: unknown): void {
    const api = this.api;
    if (!api || value === null || value === undefined) return;
    if (!isSerializedDockview(value)) {
      console.warn("dash-dockview: ignoring invalid layout", value);
      return;
    }
    const incoming = JSON.stringify(value);
    if (incoming === this.synced) return;
    this.synced = incoming;

    const panels: SerializedDockview["panels"] = {};
    for (const [id, state] of Object.entries(value.panels)) {
      const declared = this.panels.get(id);
      if (declared) panels[id] = { ...state, title: declared.title };
    }
    try {
      api.fromJSON({ ...value, panels }, { reuseExistingPanels: true });
    } catch (error) {
      console.error("dash-dockview: failed to restore layout", error);
    }
    for (const panel of this.panels.values()) this.add(panel);
    for (const group of api.groups.slice()) {
      if (group.panels.length === 0) api.removeGroup(group);
    }
  }

  // Publishing waits for the pointer to be released so a sash drag produces
  // one Dash update with the final geometry rather than one per pointer move.
  private flush(): void {
    if (this.pointerDown || !this.dirty || !this.api) return;
    this.dirty = false;
    const layout = this.api.toJSON();
    const serialized = JSON.stringify(layout);
    if (serialized === this.synced) return;
    this.synced = serialized;
    this.publish?.(layout);
  }

  register(panel: PanelEntry): () => void {
    if (this.panels.has(panel.id)) {
      throw new Error(`Duplicate Dockview panel id: ${panel.id}`);
    }
    this.panels.set(panel.id, panel);
    this.add(panel);
    return () => {
      this.panels.delete(panel.id);
      const existing = this.api?.getPanel(panel.id);
      if (existing) this.api?.removePanel(existing);
    };
  }

  setTitle(id: string, title: string): void {
    const panel = this.panels.get(id);
    if (panel) panel.title = title;
    this.api?.getPanel(id)?.api.setTitle(title);
  }

  element(id: string): HTMLElement {
    const panel = this.panels.get(id);
    if (!panel) throw new Error(`Unknown Dockview panel id: ${id}`);
    return panel.element;
  }

  private add(panel: PanelEntry): void {
    if (!this.api || this.api.getPanel(panel.id)) return;
    this.api.addPanel({
      id: panel.id,
      title: panel.title,
      component: "dash",
      renderer: "always",
    });
  }
}

export const WorkspaceContext = createContext<Workspace | null>(null);
