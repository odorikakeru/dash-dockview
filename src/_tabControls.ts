import {
  DefaultTab,
  ITabRenderer,
  TabPartInitParameters,
} from "dockview-react";

export type TabControlAction = "maximize_restore" | "float_dock";

export interface TabControlLabel {
  default: string;
  alternate?: string;
}

export interface TabControlItem {
  action?: TabControlAction;
  id?: string;
  label?: string | TabControlLabel;
  ariaLabel?: string | TabControlLabel;
  disabled?: boolean;
  separator?: boolean;
}

export interface TabControlsOptions {
  items?: Array<TabControlAction | TabControlItem>;
  menuLabel?: string;
}

export type TabControls = boolean | TabControlsOptions;

export interface ResolvedTabControlItem {
  action?: TabControlAction;
  id: string;
  label?: string | TabControlLabel;
  ariaLabel?: string | TabControlLabel;
  disabled: boolean;
  separator: boolean;
}

export interface ResolvedTabControls {
  items: ResolvedTabControlItem[];
  menuLabel: string;
}

export interface TabControlState {
  maximized: boolean;
  location: "grid" | "floating" | "edge" | "popout" | "closed";
}

export interface TabControlController {
  state(): TabControlState;
  run(action: TabControlAction): void;
  custom(itemId: string): void;
}

const DEFAULT_ITEMS: TabControlAction[] = ["maximize_restore", "float_dock"];

const DEFAULT_MENU_LABEL = "Actions for {title}";

function normalizeItem(
  item: TabControlAction | TabControlItem,
): ResolvedTabControlItem {
  if (typeof item === "string") {
    return {
      action: item,
      id: item,
      disabled: false,
      separator: false,
    };
  }
  if (item.separator) {
    return {
      id: "separator",
      disabled: true,
      separator: true,
    };
  }
  if (item.action) {
    return {
      action: item.action,
      id: item.id ?? item.action,
      label: item.label,
      ariaLabel: item.ariaLabel,
      disabled: item.disabled ?? false,
      separator: false,
    };
  }
  if (!item.id || item.label === undefined) {
    throw new Error('A custom tab control requires both "id" and "label"');
  }
  return {
    id: item.id,
    label: item.label,
    ariaLabel: item.ariaLabel,
    disabled: item.disabled ?? false,
    separator: false,
  };
}

function normalizeConfig(
  value: Exclude<TabControls, false>,
  fallback?: ResolvedTabControls,
): ResolvedTabControls {
  const configured =
    value === true
      ? { items: DEFAULT_ITEMS }
      : {
          items: value.items ?? fallback?.items ?? DEFAULT_ITEMS,
          menuLabel: value.menuLabel ?? fallback?.menuLabel,
        };
  const items = configured.items.map(normalizeItem);
  const ids = new Set<string>();
  for (const item of items) {
    if (item.separator) continue;
    if (ids.has(item.id)) {
      throw new Error(`Duplicate tab control id: ${item.id}`);
    }
    ids.add(item.id);
  }
  return {
    items,
    menuLabel:
      "menuLabel" in configured
        ? (configured.menuLabel ?? DEFAULT_MENU_LABEL)
        : DEFAULT_MENU_LABEL,
  };
}

export function resolveTabControls(
  panel: TabControls | undefined,
  workspace: TabControls | undefined,
): ResolvedTabControls | undefined {
  const workspaceConfig =
    workspace === undefined || workspace === false
      ? undefined
      : normalizeConfig(workspace);
  if (panel === undefined) return workspaceConfig;
  if (panel === false) return undefined;
  if (panel === true) {
    return normalizeConfig(
      workspaceConfig ? { menuLabel: workspaceConfig.menuLabel } : true,
    );
  }
  return normalizeConfig(panel, workspaceConfig);
}

function alternate(item: TabControlAction, state: TabControlState): boolean {
  if (item === "maximize_restore") return state.maximized;
  return state.location === "floating";
}

function resolveLabel(
  label: string | TabControlLabel | undefined,
  useAlternate: boolean,
  fallback: string,
): string {
  if (typeof label === "string") return label;
  if (!label) return fallback;
  return (useAlternate ? label.alternate : label.default) ?? label.default;
}

function controlLabel(
  item: ResolvedTabControlItem,
  state: TabControlState,
): string {
  if (!item.action) {
    return resolveLabel(item.label, false, item.id);
  }
  const isAlternate = alternate(item.action, state);
  const fallback =
    item.action === "maximize_restore"
      ? isAlternate
        ? "Restore panel"
        : "Maximize panel"
      : isAlternate
        ? "Dock panel"
        : "Float panel";
  return resolveLabel(item.label, isAlternate, fallback);
}

function controlDisabled(
  item: ResolvedTabControlItem,
  state: TabControlState,
): boolean {
  if (item.disabled) return true;
  if (item.action === "maximize_restore") {
    return state.location !== "grid";
  }
  if (item.action === "float_dock") {
    return state.location === "popout" || state.location === "closed";
  }
  return false;
}

function menuLabel(template: string, title: string): string {
  return template.split("{title}").join(title);
}

class PanelTabRenderer implements ITabRenderer {
  private readonly tab = new DefaultTab();
  private readonly controls = document.createElement("button");
  private menu: HTMLDivElement | undefined;
  private cleanup: Array<() => void> = [];
  private menuCleanup: Array<() => void> = [];
  private title: string;

  constructor(
    title: string,
    private readonly configuration: ResolvedTabControls,
    private readonly controller: TabControlController,
  ) {
    this.title = title;
    this.controls.type = "button";
    this.controls.className = "dv-tab-controls-button";
    this.controls.setAttribute(
      "aria-label",
      menuLabel(configuration.menuLabel, title),
    );
    this.controls.setAttribute("aria-haspopup", "menu");
    this.controls.setAttribute("aria-expanded", "false");
    this.controls.textContent = "\u22ee";
  }

  get element(): HTMLElement {
    return this.tab.element;
  }

  init(parameters: TabPartInitParameters): void {
    this.tab.init(parameters);
    if (parameters.tabLocation !== "header") return;
    const closeAction = this.tab.element.querySelector(
      ".dv-default-tab-action",
    );
    this.tab.element.insertBefore(this.controls, closeAction);

    const titleChange = parameters.api.onDidTitleChange(({ title }) => {
      this.title = title;
      this.controls.setAttribute(
        "aria-label",
        menuLabel(this.configuration.menuLabel, title),
      );
    });
    const locationChange = parameters.api.onDidLocationChange(() =>
      this.closeMenu(),
    );
    const onPointerDown = (event: Event) => {
      event.preventDefault();
      event.stopPropagation();
    };
    const onClick = (event: Event) => {
      event.preventDefault();
      event.stopPropagation();
      this.toggleMenu();
    };
    this.controls.addEventListener("pointerdown", onPointerDown);
    this.controls.addEventListener("click", onClick);
    this.cleanup.push(
      () => titleChange.dispose(),
      () => locationChange.dispose(),
      () => this.controls.removeEventListener("pointerdown", onPointerDown),
      () => this.controls.removeEventListener("click", onClick),
    );
  }

  dispose(): void {
    this.closeMenu();
    for (const dispose of this.cleanup) dispose();
    this.cleanup = [];
    this.tab.dispose();
  }

  private toggleMenu(): void {
    if (this.menu) this.closeMenu();
    else this.openMenu();
  }

  private openMenu(): void {
    const ownerDocument = this.controls.ownerDocument;
    const ownerWindow = ownerDocument.defaultView ?? window;
    const state = this.controller.state();
    const menu = ownerDocument.createElement("div");
    menu.className = "dv-tab-controls-menu";
    menu.setAttribute("role", "menu");
    const computed = ownerWindow.getComputedStyle(this.controls);
    for (const variable of [
      "--dv-tab-divider-color",
      "--dv-dropdown-border-radius",
      "--dv-group-view-background-color",
      "--dv-activegroup-visiblepanel-tab-color",
      "--dv-floating-box-shadow",
      "--dv-icon-hover-background-color",
    ]) {
      menu.style.setProperty(variable, computed.getPropertyValue(variable));
    }

    for (const item of this.configuration.items) {
      if (item.separator) {
        const separator = ownerDocument.createElement("div");
        separator.className = "dv-tab-controls-menu-separator";
        separator.setAttribute("role", "separator");
        menu.appendChild(separator);
        continue;
      }
      const action = ownerDocument.createElement("button");
      action.type = "button";
      action.tabIndex = -1;
      action.className = "dv-tab-controls-menu-item";
      action.setAttribute("role", "menuitem");
      const label = controlLabel(item, state);
      action.textContent = label;
      action.setAttribute(
        "aria-label",
        item.ariaLabel
          ? resolveLabel(
              item.ariaLabel,
              Boolean(item.action && alternate(item.action, state)),
              label,
            )
          : label,
      );
      action.disabled = controlDisabled(item, state);
      action.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();
        if (!action.disabled) {
          if (item.action) this.controller.run(item.action);
          else this.controller.custom(item.id);
        }
        this.closeMenu(true);
      });
      menu.appendChild(action);
    }

    ownerDocument.body.appendChild(menu);
    this.menu = menu;
    this.controls.setAttribute("aria-expanded", "true");
    this.positionMenu();

    const outside = (event: PointerEvent) => {
      const target = event.target as Node | null;
      if (target && (menu.contains(target) || this.controls.contains(target))) {
        return;
      }
      this.closeMenu();
    };
    const keydown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        this.closeMenu(true);
      } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        const buttons = Array.from(
          menu.querySelectorAll<HTMLButtonElement>("button:not(:disabled)"),
        );
        if (buttons.length === 0) return;
        event.preventDefault();
        const current = buttons.indexOf(
          ownerDocument.activeElement as HTMLButtonElement,
        );
        const delta = event.key === "ArrowDown" ? 1 : -1;
        buttons[(current + delta + buttons.length) % buttons.length].focus();
      } else if (event.key === "Tab") {
        queueMicrotask(() => this.closeMenu());
      }
    };
    const close = () => this.closeMenu();
    ownerDocument.addEventListener("pointerdown", outside);
    ownerDocument.addEventListener("keydown", keydown);
    ownerWindow.addEventListener("resize", close);
    ownerDocument.addEventListener("scroll", close, true);
    this.menuCleanup.push(
      () => ownerDocument.removeEventListener("pointerdown", outside),
      () => ownerDocument.removeEventListener("keydown", keydown),
      () => ownerWindow.removeEventListener("resize", close),
      () => ownerDocument.removeEventListener("scroll", close, true),
    );

    menu.querySelector<HTMLButtonElement>("button:not(:disabled)")?.focus();
  }

  private closeMenu(restoreFocus = false): void {
    if (this.menu) {
      this.menu.remove();
      this.menu = undefined;
    }
    this.controls.setAttribute("aria-expanded", "false");
    for (const dispose of this.menuCleanup) dispose();
    this.menuCleanup = [];
    if (restoreFocus) this.controls.focus();
  }

  private positionMenu(): void {
    if (!this.menu) return;
    const ownerWindow = this.controls.ownerDocument.defaultView ?? window;
    const button = this.controls.getBoundingClientRect();
    const width = this.menu.offsetWidth;
    const height = this.menu.offsetHeight;
    const margin = 6;
    const left = Math.max(
      margin,
      Math.min(button.right - width, ownerWindow.innerWidth - width - margin),
    );
    const top =
      button.bottom + height + margin <= ownerWindow.innerHeight
        ? button.bottom + margin
        : Math.max(margin, button.top - height - margin);
    this.menu.style.left = `${left}px`;
    this.menu.style.top = `${top}px`;
  }
}

export function createTabControlsRenderer(
  title: string,
  configuration: ResolvedTabControls,
  controller: TabControlController,
): ITabRenderer {
  return new PanelTabRenderer(title, configuration, controller);
}
