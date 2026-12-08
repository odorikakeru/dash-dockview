import {
  DefaultTab,
  ITabRenderer,
  TabPartInitParameters,
} from "dockview-react";

export type TabControlItem = "maximize_restore" | "float_dock";

export interface TabControlsOptions {
  items?: TabControlItem[];
}

export type TabControls = boolean | TabControlsOptions;

const DEFAULT_ITEMS: TabControlItem[] = ["maximize_restore", "float_dock"];

export interface TabControlState {
  maximized: boolean;
  location: "grid" | "floating" | "edge" | "popout" | "closed";
}

export interface TabControlController {
  state(): TabControlState;
  run(item: TabControlItem): void;
}

export function resolveTabControls(
  panel: TabControls | undefined,
  workspace: TabControls | undefined,
): TabControlItem[] | undefined {
  const selected = panel === undefined ? workspace : panel;
  if (selected === undefined || selected === false) return undefined;
  if (selected === true) return [...DEFAULT_ITEMS];
  const items = selected.items ?? DEFAULT_ITEMS;
  return items.length > 0 ? [...new Set(items)] : undefined;
}

function controlLabel(item: TabControlItem, state: TabControlState): string {
  if (item === "maximize_restore") {
    return state.maximized ? "Restore panel" : "Maximize panel";
  }
  return state.location === "floating" ? "Dock panel" : "Float panel";
}

function controlDisabled(
  item: TabControlItem,
  state: TabControlState,
): boolean {
  if (item === "maximize_restore") {
    return state.location !== "grid";
  }
  return state.location === "popout" || state.location === "closed";
}

class PanelTabRenderer implements ITabRenderer {
  private readonly tab = new DefaultTab();
  private readonly controls = document.createElement("button");
  private menu: HTMLDivElement | undefined;
  private cleanup: Array<() => void> = [];
  private menuCleanup: Array<() => void> = [];

  constructor(
    private readonly title: string,
    private readonly items: TabControlItem[],
    private readonly controller: TabControlController,
  ) {
    this.controls.type = "button";
    this.controls.className = "dv-tab-controls-button";
    this.controls.setAttribute("aria-label", `Actions for ${title}`);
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
    this.tab.element.appendChild(this.controls);

    const titleChange = parameters.api.onDidTitleChange(({ title }) => {
      this.controls.setAttribute("aria-label", `Actions for ${title}`);
    });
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
    const locationChange = parameters.api.onDidLocationChange(() =>
      this.closeMenu(),
    );
    this.cleanup.push(
      () => titleChange.dispose(),
      () => this.controls.removeEventListener("pointerdown", onPointerDown),
      () => this.controls.removeEventListener("click", onClick),
      () => locationChange.dispose(),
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

    for (const item of this.items) {
      const action = ownerDocument.createElement("button");
      action.type = "button";
      action.className = "dv-tab-controls-menu-item";
      action.setAttribute("role", "menuitem");
      action.tabIndex = -1;
      action.textContent = controlLabel(item, state);
      action.disabled = controlDisabled(item, state);
      action.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();
        if (!action.disabled) this.controller.run(item);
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
  items: TabControlItem[],
  controller: TabControlController,
): ITabRenderer {
  return new PanelTabRenderer(title, items, controller);
}
