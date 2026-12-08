import { createContext } from "react";
import type {
  DockviewApi,
  IDockviewPanel,
  SerializedDockview,
} from "dockview-react";
import {
  createTabControlsRenderer,
  resolveTabControls,
  TabControlAction,
  TabControlState,
  TabControls,
} from "./_tabControls";

export type PanelDirection = "within" | "left" | "right" | "above" | "below";
export type HeaderPosition = "top" | "bottom" | "left" | "right";

export type PanelPosition =
  | {
      referencePanel: string;
      direction?: PanelDirection;
      index?: number;
    }
  | {
      referencePanel?: never;
      direction: Exclude<PanelDirection, "within">;
      index?: never;
    };

export interface FloatingPanelOptions {
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  position?:
    | { top: number; left: number }
    | { top: number; right: number }
    | { bottom: number; left: number }
    | { bottom: number; right: number };
  dragHandle?: "titlebar" | "tabbar";
}

export interface PanelEntryOptions {
  initialPosition?: PanelPosition;
  floating?: boolean | FloatingPanelOptions;
  inactive?: boolean;
  initialWidth?: number;
  initialHeight?: number;
  minimumWidth?: number;
  minimumHeight?: number;
  maximumWidth?: number;
  maximumHeight?: number;
}

export interface PanelEntry extends PanelEntryOptions {
  id: string;
  title: string;
  element: HTMLElement;
  publishState?: (state: PanelState) => void;
  tabControls?: TabControls;
}

export type PanelEventKind =
  | "open"
  | "close"
  | "activate"
  | "move"
  | "maximize"
  | "restore"
  | "float"
  | "dock";

export interface PanelEvent {
  kind: PanelEventKind;
  panelId: string;
  origin: "user" | "api";
  sequence: number;
  requestId?: string | number;
}

export interface PanelActionResult {
  action: PanelAction["action"];
  panelId: string;
  status: "success" | "ignored" | "error";
  sequence: number;
  requestId?: string | number;
  message?: string;
}

export interface TabControlEvent {
  panelId: string;
  itemId: string;
  sequence: number;
}

export interface PanelState {
  panelId: string;
  title: string;
  declared: true;
  mounted: true;
  open: boolean;
  active: boolean;
  location: "grid" | "floating" | "edge" | "popout" | "closed";
  groupId: string | null;
  maximized: boolean;
  edge: "left" | "right" | "top" | "bottom" | null;
}

export interface WorkspaceUpdate {
  layout?: Record<string, unknown>;
  panels?: PanelState[];
  activePanel?: string | null;
  panelClosed?: {
    panelId: string;
    sequence: number;
  };
  panelEvent?: PanelEvent;
  panelActionResult?: PanelActionResult;
  tabControlEvent?: TabControlEvent;
}

interface PanelActionBase {
  panelId: string;
  requestId?: string | number;
}

export type PanelAction =
  | (PanelActionBase & {
      action: "open";
      position?: PanelPosition;
      floating?: boolean | FloatingPanelOptions;
      inactive?: boolean;
    })
  | (PanelActionBase & {
      action: "move" | "dock";
      position?: PanelPosition;
    })
  | (PanelActionBase & {
      action: "float";
      floating?: FloatingPanelOptions;
    })
  | (PanelActionBase & {
      action: "close" | "activate" | "maximize" | "restore";
    });

export interface WorkspaceOptions {
  locked?: boolean;
  disableDnd?: boolean;
  defaultHeaderPosition?: HeaderPosition;
  singleTabMode?: "fullwidth" | "default";
  disableFloatingGroups?: boolean;
  floatingGroupBounds?:
    | "boundedWithinViewport"
    | {
        minimumHeightWithinViewport?: number;
        minimumWidthWithinViewport?: number;
      };
  floatingGroupDragHandle?: "titlebar" | "tabbar";
  closeEmptyGroups?: boolean;
  noPanelsOverlay?: "emptyGroup" | "watermark";
}

export type PublishUpdate = (update: WorkspaceUpdate) => void;

type MovePosition = "left" | "right" | "top" | "bottom" | "center";
type PanelEventOrigin = PanelEvent["origin"];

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

function movePosition(direction?: PanelDirection): MovePosition {
  if (direction === "above") return "top";
  if (direction === "below") return "bottom";
  if (direction === "left" || direction === "right") return direction;
  return "center";
}

function absoluteDirection(
  direction?: PanelDirection,
): "left" | "right" | "above" | "below" {
  if (direction === "left" || direction === "above" || direction === "below") {
    return direction;
  }
  return "right";
}

function isFloating(panel: IDockviewPanel): boolean {
  return panel.api.location.type === "floating";
}

export class Workspace {
  private panels = new Map<string, PanelEntry>();
  private api: DockviewApi | undefined;
  private publish: PublishUpdate | undefined;
  private cleanup: Array<() => void> = [];
  /** JSON of the last layout known to both Dockview and Dash. */
  private synced: string | undefined;
  private dirty = false;
  private pointerDown = false;
  private closedSequence = 0;
  private eventSequence = 0;
  private actionSequence = 0;
  private mutationOrigin: PanelEventOrigin | undefined;
  private commandRequestByPanel = new Map<string, string | number>();
  private commandActionByPanel = new Map<string, PanelAction["action"]>();
  private panelLocations = new Map<
    string,
    "grid" | "floating" | "edge" | "popout"
  >();
  private statesSerialized: string | undefined;
  private panelStatesSerialized = new Map<string, string>();
  private tabControls: TabControls | undefined;
  private userActionDepth = 0;
  private tabControlSequence = 0;

  setTabControls(tabControls: TabControls | undefined): void {
    this.tabControls = tabControls;
  }

  createTabComponent(
    id: string,
    name: string,
  ): ReturnType<typeof createTabControlsRenderer> | undefined {
    if (name !== "dash-tab-controls") return undefined;
    const entry = this.panels.get(id);
    const configuration = entry
      ? resolveTabControls(entry.tabControls, this.tabControls)
      : undefined;
    if (!configuration) return undefined;
    return createTabControlsRenderer(entry?.title ?? id, configuration, {
      state: () => this.tabControlState(id),
      run: (item) => this.runTabControl(id, item),
      custom: (itemId) => this.publishTabControlEvent(id, itemId),
    });
  }

  attach(api: DockviewApi, host: HTMLElement, publish: PublishUpdate): void {
    this.api = api;
    this.publish = publish;
    this.synced = undefined;
    this.dirty = false;
    this.pointerDown = false;
    this.statesSerialized = undefined;
    this.panelStatesSerialized.clear();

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
    const activePanelChange = api.onDidActivePanelChange(
      ({ panel, origin }) => {
        this.publish?.({ activePanel: panel?.id ?? null });
        if (panel) {
          this.publishPanelEvent(
            "activate",
            panel.id,
            this.eventOrigin(panel.id, origin),
            this.commandRequestByPanel.get(panel.id),
          );
        }
        this.publishStates();
      },
    );
    const panelAdd = api.onDidAddPanel(() => {
      queueMicrotask(() => this.publishStates());
    });
    const panelRemove = api.onDidRemovePanel((panel) => {
      const origin = this.eventOrigin(panel.id);
      const requestId = this.commandRequestByPanel.get(panel.id);
      queueMicrotask(() => {
        const stillOpen = Boolean(api.getPanel(panel.id));
        if (this.api === api && this.panels.has(panel.id) && !stillOpen) {
          this.publish?.({
            panelClosed: {
              panelId: panel.id,
              sequence: ++this.closedSequence,
            },
          });
          this.publishPanelEvent("close", panel.id, origin, requestId);
        }
        if (requestId !== undefined) {
          this.commandRequestByPanel.delete(panel.id);
        }
        if (!stillOpen) this.panelLocations.delete(panel.id);
        this.commandActionByPanel.delete(panel.id);
        this.publishStates();
      });
    });
    const panelMove = api.onDidMovePanel((event) => {
      const from =
        this.panelLocations.get(event.panel.id) ?? event.from.api.location.type;
      const to = event.to.api.location.type;
      this.panelLocations.set(event.panel.id, to);
      const command = this.commandActionByPanel.get(event.panel.id);
      const kind: PanelEventKind =
        command === "dock"
          ? "dock"
          : command === "float" || to === "floating"
            ? "float"
            : from === "floating"
              ? "dock"
              : "move";
      this.publishPanelEvent(
        kind,
        event.panel.id,
        this.eventOrigin(event.panel.id),
        this.commandRequestByPanel.get(event.panel.id),
      );
      this.publishStates();
    });
    const mutationStart = api.onWillMutateLayout(({ origin }) => {
      this.mutationOrigin = origin;
    });
    const mutationEnd = api.onDidMutateLayout(() => {
      this.mutationOrigin = undefined;
    });
    const maximizedChange = api.onDidMaximizedGroupChange(
      ({ group, isMaximized }) => {
        this.publishPanelEvent(
          isMaximized ? "maximize" : "restore",
          group.activePanel?.id ?? "",
          this.eventOrigin(group.activePanel?.id ?? ""),
          group.activePanel
            ? this.commandRequestByPanel.get(group.activePanel.id)
            : undefined,
        );
        this.publishStates();
      },
    );

    this.cleanup = [
      () => host.removeEventListener("pointerdown", press, true),
      () => win.removeEventListener("pointerup", release, true),
      () => win.removeEventListener("pointercancel", release, true),
      () => layoutChange.dispose(),
      () => activePanelChange.dispose(),
      () => panelAdd.dispose(),
      () => panelRemove.dispose(),
      () => panelMove.dispose(),
      () => mutationStart.dispose(),
      () => mutationEnd.dispose(),
      () => maximizedChange.dispose(),
    ];

    for (const panel of this.panels.values()) this.add(panel);
    for (const panel of api.panels) {
      this.panelLocations.set(panel.id, panel.api.location.type);
    }
    this.publishStates();
  }

  detach(): void {
    for (const dispose of this.cleanup) dispose();
    this.cleanup = [];
    this.api = undefined;
    this.publish = undefined;
    this.mutationOrigin = undefined;
    this.commandRequestByPanel.clear();
    this.commandActionByPanel.clear();
    this.panelLocations.clear();
    this.panelStatesSerialized.clear();
  }

  updateOptions(options: WorkspaceOptions): void {
    this.api?.updateOptions(options);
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
    for (const panel of api.panels) {
      this.panelLocations.set(panel.id, panel.api.location.type);
    }
    this.publishStates();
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
    this.publish?.({
      layout: layout as unknown as Record<string, unknown>,
    });
  }

  applyPanelAction(action: PanelAction | null | undefined): void {
    if (!action || !this.api) return;
    const panel = this.panels.get(action.panelId);
    if (!panel) {
      const message = `panel "${action.panelId}" is not declared`;
      console.warn(`dash-dockview: ${message}`, action);
      this.publishActionResult(action, "error", message);
      return;
    }

    const requestId = action.requestId;
    if (requestId !== undefined) {
      this.commandRequestByPanel.set(action.panelId, requestId);
    }
    this.commandActionByPanel.set(action.panelId, action.action);
    try {
      switch (action.action) {
        case "open": {
          if (this.api.getPanel(action.panelId)) {
            this.publishActionResult(
              action,
              "ignored",
              "panel is already open",
            );
            break;
          }
          const opened = this.add(
            panel,
            {
              initialPosition: action.position,
              floating: action.floating,
              inactive: action.inactive,
            },
            false,
          );
          if (!opened) {
            throw new Error("panel could not be opened");
          }
          this.publishActionResult(action, "success");
          this.publishPanelEvent(
            "open",
            opened?.id ?? panel.id,
            "api",
            requestId,
          );
          break;
        }
        case "close": {
          const existing = this.api.getPanel(action.panelId);
          if (!existing) {
            this.publishActionResult(
              action,
              "ignored",
              "panel is already closed",
            );
            break;
          }
          existing.api.close();
          this.publishActionResult(action, "success");
          break;
        }
        case "activate": {
          const existing = this.api.getPanel(action.panelId);
          if (!existing) {
            this.publishActionResult(action, "error", "panel is not open");
            break;
          }
          if (this.api.activePanel?.id === action.panelId) {
            this.publishActionResult(
              action,
              "ignored",
              "panel is already active",
            );
            break;
          }
          existing.api.setActive();
          this.publishActionResult(action, "success");
          break;
        }
        case "move":
        case "dock": {
          const existing = this.api.getPanel(action.panelId);
          if (!existing) {
            this.publishActionResult(action, "error", "panel is not open");
            break;
          }
          if (
            action.action === "dock" &&
            existing.api.location.type !== "floating"
          ) {
            this.publishActionResult(
              action,
              "ignored",
              "panel is not floating",
            );
            break;
          }
          this.movePanel(
            existing,
            action.position ??
              (action.action === "dock" ? { direction: "right" } : undefined),
          );
          this.publishActionResult(action, "success");
          break;
        }
        case "float": {
          const existing = this.api.getPanel(action.panelId);
          if (!existing) {
            this.publishActionResult(action, "error", "panel is not open");
            break;
          }
          if (isFloating(existing)) {
            this.publishActionResult(
              action,
              "ignored",
              "panel is already floating",
            );
            break;
          }
          this.api.addFloatingGroup(existing, action.floating ?? {});
          if (!isFloating(existing)) {
            this.publishActionResult(
              action,
              "ignored",
              "floating groups are disabled or unavailable",
            );
            break;
          }
          this.publishActionResult(action, "success");
          break;
        }
        case "maximize": {
          const existing = this.api.getPanel(action.panelId);
          if (!existing) {
            this.publishActionResult(action, "error", "panel is not open");
            break;
          }
          if (existing.api.location.type !== "grid") {
            this.publishActionResult(
              action,
              "ignored",
              "only grid panels can be maximized",
            );
            break;
          }
          if (existing.api.isMaximized()) {
            this.publishActionResult(
              action,
              "ignored",
              "panel group is already maximized",
            );
            break;
          }
          existing.api.maximize();
          this.publishActionResult(action, "success");
          break;
        }
        case "restore": {
          const existing = this.api.getPanel(action.panelId);
          if (!existing) {
            this.publishActionResult(action, "error", "panel is not open");
            break;
          }
          if (!existing.api.isMaximized()) {
            this.publishActionResult(
              action,
              "ignored",
              "panel group is not maximized",
            );
            break;
          }
          existing.api.exitMaximized();
          this.publishActionResult(action, "success");
          break;
        }
        default: {
          this.publishActionResult(action, "error", "unsupported action");
        }
      }
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "unknown Dockview error";
      console.warn(
        `dash-dockview: failed to ${action.action} panel "${action.panelId}"`,
        error,
      );
      this.publishActionResult(action, "error", message);
    } finally {
      this.commandRequestByPanel.delete(action.panelId);
      this.commandActionByPanel.delete(action.panelId);
    }
  }

  register(panel: PanelEntry): () => void {
    if (this.panels.has(panel.id)) {
      throw new Error(`Duplicate Dockview panel id: ${panel.id}`);
    }
    this.panels.set(panel.id, panel);
    this.add(panel);
    this.publishStates();
    return () => {
      this.panels.delete(panel.id);
      this.panelLocations.delete(panel.id);
      this.panelStatesSerialized.delete(panel.id);
      const existing = this.api?.getPanel(panel.id);
      if (existing) this.api?.removePanel(existing);
      this.publishStates();
    };
  }

  updatePanel(id: string, options: PanelEntryOptions): void {
    const panel = this.panels.get(id);
    if (!panel) return;
    Object.assign(panel, options);
    const existing = this.api?.getPanel(id);
    if (existing) {
      existing.api.setConstraints({
        minimumWidth: options.minimumWidth,
        minimumHeight: options.minimumHeight,
        maximumWidth: options.maximumWidth,
        maximumHeight: options.maximumHeight,
      });
    }
    this.publishStates();
  }

  setTitle(id: string, title: string): void {
    const panel = this.panels.get(id);
    if (!panel) return;
    panel.title = title;
    this.api?.getPanel(id)?.api.setTitle(title);
    this.publishStates();
  }

  element(id: string): HTMLElement {
    const panel = this.panels.get(id);
    if (!panel) throw new Error(`Unknown Dockview panel id: ${id}`);
    return panel.element;
  }

  private add(
    panel: PanelEntry,
    overrides: Partial<PanelEntryOptions> = {},
    deferMissingReference = true,
  ): IDockviewPanel | undefined {
    if (!this.api || this.api.getPanel(panel.id)) return undefined;
    const position = overrides.initialPosition ?? panel.initialPosition;
    const floating = overrides.floating ?? (position ? false : panel.floating);
    const inactive = overrides.inactive ?? panel.inactive;
    const tabControls = resolveTabControls(panel.tabControls, this.tabControls);
    const base = {
      id: panel.id,
      title: panel.title,
      component: "dash",
      tabComponent: tabControls ? "dash-tab-controls" : undefined,
      renderer: "always" as const,
      inactive,
      initialWidth: panel.initialWidth,
      initialHeight: panel.initialHeight,
      minimumWidth: panel.minimumWidth,
      minimumHeight: panel.minimumHeight,
      maximumWidth: panel.maximumWidth,
      maximumHeight: panel.maximumHeight,
    };

    if (floating) {
      return this.rememberPanel(
        this.api.addPanel({
          ...base,
          floating,
        }),
      );
    }
    if (position) {
      if (
        position.referencePanel &&
        !this.api.getPanel(position.referencePanel)
      ) {
        if (deferMissingReference) {
          queueMicrotask(() => this.addDeferred(panel));
          return undefined;
        }
        throw new Error(
          `reference panel "${position.referencePanel}" is not open`,
        );
      }
      return this.rememberPanel(
        this.api.addPanel({
          ...base,
          position,
        }),
      );
    }
    return this.rememberPanel(this.api.addPanel(base));
  }

  private rememberPanel(panel: IDockviewPanel): IDockviewPanel {
    this.panelLocations.set(panel.id, panel.api.location.type);
    return panel;
  }

  private stateFor(entry: PanelEntry): PanelState {
    const panel = this.api?.getPanel(entry.id);
    const panelLocation = panel?.api.location;
    const location = panel ? (panelLocation?.type ?? "grid") : "closed";
    return {
      panelId: entry.id,
      title: entry.title,
      declared: true,
      mounted: true,
      open: panel !== undefined,
      active: this.api?.activePanel?.id === entry.id,
      location,
      groupId: panel?.group.id ?? null,
      maximized: panel?.api.isMaximized() ?? false,
      edge: panelLocation?.type === "edge" ? panelLocation.position : null,
    };
  }

  private publishStates(): void {
    const states = Array.from(this.panels.values(), (entry) =>
      this.stateFor(entry),
    );
    for (const state of states) {
      const serialized = JSON.stringify(state);
      if (serialized === this.panelStatesSerialized.get(state.panelId))
        continue;
      this.panelStatesSerialized.set(state.panelId, serialized);
      this.panels.get(state.panelId)?.publishState?.(state);
    }
    const serialized = JSON.stringify(states);
    if (serialized === this.statesSerialized) return;
    this.statesSerialized = serialized;
    this.publish?.({ panels: states });
  }

  private eventOrigin(
    panelId: string,
    fallback?: PanelEventOrigin,
  ): PanelEventOrigin {
    if (this.userActionDepth > 0) return "user";
    return this.commandActionByPanel.has(panelId)
      ? "api"
      : (fallback ?? this.mutationOrigin ?? "api");
  }

  private tabControlState(panelId: string): TabControlState {
    const panel = this.api?.getPanel(panelId);
    return {
      maximized: panel?.api.isMaximized() ?? false,
      location: panel?.api.location.type ?? "closed",
    };
  }

  private runTabControl(panelId: string, item: TabControlAction): void {
    const state = this.tabControlState(panelId);
    const action =
      item === "maximize_restore"
        ? state.maximized
          ? "restore"
          : "maximize"
        : state.location === "floating"
          ? "dock"
          : "float";
    this.userActionDepth += 1;
    try {
      this.applyPanelAction({ action, panelId });
    } finally {
      this.userActionDepth -= 1;
    }
  }

  private publishTabControlEvent(panelId: string, itemId: string): void {
    this.publish?.({
      tabControlEvent: {
        panelId,
        itemId,
        sequence: ++this.tabControlSequence,
      },
    });
  }

  private addDeferred(panel: PanelEntry): void {
    if (!this.panels.has(panel.id) || this.api?.getPanel(panel.id)) return;
    if (
      panel.initialPosition?.referencePanel &&
      !this.api?.getPanel(panel.initialPosition.referencePanel)
    ) {
      console.warn(
        `dash-dockview: panel "${panel.id}" references unopened panel ` +
          `"${panel.initialPosition.referencePanel}"; using the default position`,
      );
      const { initialPosition: _position, ...fallback } = panel;
      this.add(fallback);
      return;
    }
    this.add(panel);
  }

  private movePanel(
    panel: IDockviewPanel,
    position: PanelPosition | undefined,
  ): void {
    if (!this.api) return;
    const target = position?.referencePanel
      ? this.api.getPanel(position.referencePanel)
      : undefined;
    if (position?.referencePanel && !target) {
      throw new Error(
        `reference panel "${position.referencePanel}" is not open`,
      );
    }
    if (target) {
      panel.api.moveTo({
        group: target.group,
        position: movePosition(position?.direction),
        index: position?.index,
      });
      return;
    }
    if (
      !position ||
      position.direction === "within" ||
      position.index !== undefined
    ) {
      throw new Error(
        "moving without a reference panel requires an edge direction",
      );
    }
    const group = this.api.addGroup({
      direction: absoluteDirection(position.direction),
    });
    try {
      panel.api.moveTo({ group, position: "center" });
    } catch (error) {
      this.api.removeGroup(group);
      throw error;
    }
  }

  private publishPanelEvent(
    kind: PanelEventKind,
    panelId: string,
    origin: PanelEventOrigin,
    requestId?: string | number,
  ): void {
    this.publish?.({
      panelEvent: {
        kind,
        panelId,
        origin,
        sequence: ++this.eventSequence,
        requestId,
      },
    });
  }

  private publishActionResult(
    action: PanelAction,
    status: PanelActionResult["status"],
    message?: string,
  ): void {
    this.publish?.({
      panelActionResult: {
        action: action.action,
        panelId: action.panelId,
        status,
        sequence: ++this.actionSequence,
        requestId: action.requestId,
        message,
      },
    });
  }
}

export const WorkspaceContext = createContext<Workspace | null>(null);
