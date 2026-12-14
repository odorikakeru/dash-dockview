import React, { useLayoutEffect, useRef, useState } from "react";
import { createDockview } from "dockview-react";
import "dockview-react/dist/styles/dockview.css";
import "../themes.css";
import "../tabControls.css";
import {
  GroupAction,
  GroupActionResult,
  GroupState,
  HeaderPosition,
  PanelAction,
  PanelState,
  Workspace,
  WorkspaceContext,
  WorkspaceOptions,
} from "../_workspace";

interface Props {
  /** Dash component ID. */
  id?: string;
  /** DockviewPanel components. */
  children?: React.ReactNode;
  /** Workspace CSS styles. */
  style?: React.CSSProperties;
  /** Additional CSS class. */
  className?: string;
  /**
   * Serialized Dockview layout (Dockview's native `toJSON()` output). Updated
   * when the user changes the arrangement; setting it restores that
   * arrangement. `children` remain authoritative for which panels exist.
   */
  layout?: Record<string, unknown> | null;
  /** State for every declared panel, including runtime-closed panels. */
  panels?: PanelState[];
  /** Snapshot of all runtime groups and their current panel membership. */
  groups?: GroupState[];
  /** Programmatically open, close, move, float, dock, maximize, restore, or activate a panel. */
  panel_action?: PanelAction | null;
  /** Programmatically add, remove, move, or lock a group. */
  group_action?: GroupAction | null;
  /** Active runtime panel ID. */
  activePanel?: string | null;
  /** Active runtime group ID. */
  activeGroup?: string | null;
  /** Most recent runtime panel close. */
  panelClosed?: {
    panelId: string;
    sequence: number;
  } | null;
  /** Most recent semantic panel lifecycle or movement event. */
  panelEvent?: {
    kind:
      | "open"
      | "close"
      | "activate"
      | "move"
      | "maximize"
      | "restore"
      | "float"
      | "dock";
    panelId: string;
    origin: "user" | "api";
    sequence: number;
    requestId?: string | number;
  } | null;
  /** Result of the most recent programmatic panel action. */
  panelActionResult?: {
    action:
      | "open"
      | "close"
      | "activate"
      | "move"
      | "maximize"
      | "restore"
      | "float"
      | "dock";
    panelId: string;
    status: "success" | "ignored" | "error";
    sequence: number;
    requestId?: string | number;
    message?: string;
  } | null;
  /** Result of the most recent programmatic group action. */
  groupActionResult?: GroupActionResult | null;
  /** Most recent custom tab-control selection. */
  tabControlEvent?: {
    panelId: string;
    itemId: string;
    sequence: number;
  } | null;
  /** Lock panel and group movement. */
  locked?: boolean;
  /** Disable all drag-and-drop interactions. */
  disableDnd?: boolean;
  /** Prevent drag-and-drop operations that split a panel into a new group. */
  disableGroupCreation?: boolean;
  /** Default position of group tab headers. */
  defaultHeaderPosition?: HeaderPosition;
  /** Width behavior of the tab in single-tab groups. */
  singleTabMode?: "fullwidth" | "default";
  /** Disable floating groups. */
  disableFloatingGroups?: boolean;
  /** Bounds applied while moving or resizing floating groups. */
  floatingGroupBounds?:
    | "boundedWithinViewport"
    | {
        minimumHeightWithinViewport?: number;
        minimumWidthWithinViewport?: number;
      };
  /** Handle used to drag floating groups. */
  floatingGroupDragHandle?: "titlebar" | "tabbar";
  /** Remove groups after their last panel closes. */
  closeEmptyGroups?: boolean;
  /** Empty workspace treatment. */
  noPanelsOverlay?: "emptyGroup" | "watermark";
  /** CSS variables applied to the workspace. */
  theme?: Record<string, string | number>;
  /** Optional built-in theme adapter. */
  theme_preset?: "mantine";
  /** CSS variables that override the selected built-in or custom theme. */
  theme_overrides?: Record<string, string | number>;
  /** Visual treatment for panel tabs. */
  tab_variant?: "default" | "outline" | "pills";
  /** Initial tab menu configuration. */
  tabControls?:
    | boolean
    | {
        menuLabel?: string;
        items?: Array<
          | "maximize_restore"
          | "float_dock"
          | {
              action?: "maximize_restore" | "float_dock";
              id?: string;
              label?:
                | string
                | {
                    default: string;
                    alternate?: string;
                  };
              ariaLabel?:
                | string
                | {
                    default: string;
                    alternate?: string;
                  };
              disabled?: boolean;
              separator?: boolean;
            }
        >;
      };
  /** Dash callback used to publish prop updates. */
  setProps?: any;
  /** Enable Dash persistence of the layout. */
  persistence?: boolean | string | number;
  /** Props to persist. */
  persisted_props?: Array<"layout">;
  /** Where persisted props are stored. */
  persistence_type?: "local" | "session" | "memory";
}

/** A workspace containing DockviewPanel components. */
export default function Dockview({
  id,
  children,
  style,
  className,
  layout,
  panel_action,
  group_action,
  locked,
  disableDnd,
  disableGroupCreation,
  defaultHeaderPosition,
  singleTabMode,
  disableFloatingGroups,
  floatingGroupBounds,
  floatingGroupDragHandle,
  closeEmptyGroups,
  noPanelsOverlay,
  theme,
  theme_preset,
  theme_overrides,
  tab_variant,
  tabControls,
  setProps,
}: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [workspace] = useState(() => new Workspace());
  const setPropsRef = useRef(setProps);
  const themedVariables = useRef<string[]>([]);

  useLayoutEffect(() => {
    setPropsRef.current = setProps;
  }, [setProps]);

  useLayoutEffect(() => {
    if (!host.current) return;
    workspace.setTabControls(tabControls);
    const options: WorkspaceOptions = {
      locked,
      disableDnd,
      disableGroupCreation,
      defaultHeaderPosition,
      singleTabMode,
      disableFloatingGroups,
      floatingGroupBounds,
      floatingGroupDragHandle,
      closeEmptyGroups,
      noPanelsOverlay,
    };
    const {
      disableGroupCreation: groupCreationDndDisabled,
      ...dockviewOptions
    } = options;
    workspace.updateOptions({
      disableGroupCreation: groupCreationDndDisabled,
    });
    const api = createDockview(host.current, {
      ...dockviewOptions,
      createTabComponent: ({ id, name }) =>
        workspace.createTabComponent(id, name),
      createLeftHeaderActionComponent: (group) =>
        workspace.createHeaderActionsRenderer(group, "left"),
      createRightHeaderActionComponent: (group) =>
        workspace.createHeaderActionsRenderer(group, "right"),
      createPrefixHeaderActionComponent: (group) =>
        workspace.createHeaderActionsRenderer(group, "prefix"),
      createComponent: ({ id: panelId }) => ({
        element: workspace.element(panelId),
        init: () => {},
      }),
    });
    workspace.attach(api, host.current, (update) => {
      setPropsRef.current?.(update);
    });
    return () => {
      workspace.detach();
      api.dispose();
    };
  }, [workspace]);

  useLayoutEffect(() => {
    workspace.updateOptions({
      locked,
      disableDnd,
      disableGroupCreation,
      defaultHeaderPosition,
      singleTabMode,
      disableFloatingGroups,
      floatingGroupBounds,
      floatingGroupDragHandle,
      closeEmptyGroups,
      noPanelsOverlay,
    });
  }, [
    workspace,
    locked,
    disableDnd,
    disableGroupCreation,
    defaultHeaderPosition,
    singleTabMode,
    disableFloatingGroups,
    floatingGroupBounds,
    floatingGroupDragHandle,
    closeEmptyGroups,
    noPanelsOverlay,
  ]);

  useLayoutEffect(() => {
    workspace.setLayout(layout);
  }, [workspace, layout]);

  useLayoutEffect(() => {
    workspace.applyPanelAction(panel_action);
  }, [workspace, panel_action]);

  useLayoutEffect(() => {
    workspace.applyGroupAction(group_action);
  }, [workspace, group_action]);

  useLayoutEffect(() => {
    const root = host.current;
    const shell = root
      ? (Array.from(root.children).find((child) =>
          child.classList.contains("dv-shell"),
        ) as HTMLElement | undefined)
      : undefined;
    if (!shell) return;
    shell.classList.toggle(
      "dockview-theme-mantine",
      theme_preset === "mantine",
    );
    for (const variant of ["default", "outline", "pills"]) {
      shell.classList.toggle(
        `dockview-tabs-${variant}`,
        tab_variant === variant ||
          (theme_preset === "mantine" && !tab_variant && variant === "default"),
      );
    }
  }, [theme_preset, tab_variant]);

  useLayoutEffect(() => {
    const root = host.current;
    if (!root) return;
    const shell = Array.from(root.children).find((child) =>
      child.classList.contains("dv-shell"),
    );
    const targets = shell ? [root, shell as HTMLElement] : [root];
    for (const target of targets) {
      for (const name of themedVariables.current) {
        target.style.removeProperty(name);
      }
      const variables = { ...theme, ...theme_overrides };
      for (const [name, value] of Object.entries(variables)) {
        if (name.startsWith("--")) {
          target.style.setProperty(name, String(value));
        }
      }
    }
    const variables = { ...theme, ...theme_overrides };
    themedVariables.current = Object.keys(variables).filter((name) =>
      name.startsWith("--"),
    );
  }, [theme, theme_overrides]);

  const classes = [
    "dockview-theme-abyss",
    theme_preset === "mantine" ? "dockview-theme-mantine" : "",
    tab_variant ? `dockview-tabs-${tab_variant}` : "",
    theme_preset === "mantine" && !tab_variant ? "dockview-tabs-default" : "",
    className ?? "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <WorkspaceContext.Provider value={workspace}>
      <div
        id={id}
        ref={host}
        className={classes}
        style={{ width: "100%", height: 500, ...style }}
      />
      {children}
    </WorkspaceContext.Provider>
  );
}
