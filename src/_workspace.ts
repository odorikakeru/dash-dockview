import { createContext } from "react";
import type { DockviewApi } from "dockview-react";

export interface PanelEntry {
  id: string;
  title: string;
  element: HTMLElement;
}

export class Workspace {
  private panels = new Map<string, PanelEntry>();
  private api: DockviewApi | undefined;

  attach(api: DockviewApi): void {
    this.api = api;
    for (const panel of this.panels.values()) this.add(panel);
  }

  detach(): void {
    this.api = undefined;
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
    this.api?.addPanel({
      id: panel.id,
      title: panel.title,
      component: "dash",
      renderer: "always",
    });
  }
}

export const WorkspaceContext = createContext<Workspace | null>(null);
