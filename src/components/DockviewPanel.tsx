import React, { useContext, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { PanelPosition, PanelState, WorkspaceContext } from "../_workspace";

interface Props {
  /** Unique Dockview panel ID, independent of IDs inside the panel. */
  id: string | Record<string, unknown>;
  /** Dockview runtime panel ID. Required when `id` is a pattern-matching object. */
  panelId?: string;
  /** Text displayed on the panel tab. */
  title: string;
  /** Arbitrary Dash children. */
  children?: React.ReactNode;
  /** Initial placement, relative to another panel. */
  initialPosition?: PanelPosition;
  /** Open this panel in a floating group, optionally at a specific position and size. */
  floating?:
    | boolean
    | {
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
      };
  /** Add the panel without making it active. */
  inactive?: boolean;
  /** Preferred initial panel width. */
  initialWidth?: number;
  /** Preferred initial panel height. */
  initialHeight?: number;
  /** Minimum allowed panel width. */
  minimumWidth?: number;
  /** Minimum allowed panel height. */
  minimumHeight?: number;
  /** Maximum allowed panel width. */
  maximumWidth?: number;
  /** Maximum allowed panel height. */
  maximumHeight?: number;
  /** Optional DOM ID for the stable panel content host. */
  contentId?: string;
  /** Optional CSS class for the stable panel content host. */
  contentClassName?: string;
  /** Optional CSS styles for the stable panel content host. */
  contentStyle?: React.CSSProperties;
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
  /** Current state of this declared panel. */
  panelState?: PanelState;
  /** Dash callback used to publish panel state. */
  setProps?: (props: { panelState: PanelState }) => void;
}

/** A logical panel in a Dockview workspace. */
export default function DockviewPanel({
  id,
  panelId,
  title,
  children,
  initialPosition,
  floating,
  inactive,
  initialWidth,
  initialHeight,
  minimumWidth,
  minimumHeight,
  maximumWidth,
  maximumHeight,
  contentId,
  contentClassName,
  contentStyle,
  tabControls,
  setProps,
}: Props) {
  const runtimeId = panelId ?? (typeof id === "string" ? id : undefined);
  if (!runtimeId) {
    throw new Error(
      "DockviewPanel requires panelId when id is a pattern-matching object",
    );
  }
  const workspace = useContext(WorkspaceContext);
  const setPropsRef = useRef(setProps);
  const [element] = useState(() => {
    const host = document.createElement("div");
    host.style.width = "100%";
    host.style.height = "100%";
    host.style.overflow = "auto";
    host.dataset.dashDockviewPanel = "";
    host.dataset.dashDockviewPanelId = runtimeId;
    return host;
  });
  const publishStateRef = useRef((state: PanelState) =>
    setPropsRef.current?.({ panelState: state }),
  );

  useLayoutEffect(() => {
    setPropsRef.current = setProps;
  }, [setProps]);

  useLayoutEffect(() => {
    element.dataset.dashDockviewPanelId = runtimeId;
    if (contentId) element.id = contentId;
    else element.removeAttribute("id");
    element.className = contentClassName ?? "";
    element.style.cssText = "";
    element.style.width = "100%";
    element.style.height = "100%";
    element.style.overflow = "auto";
    Object.assign(element.style, contentStyle);
  }, [element, runtimeId, contentId, contentClassName, contentStyle]);

  useLayoutEffect(() => {
    if (!workspace) throw new Error("DockviewPanel requires a Dockview parent");
    return workspace.register({
      id: runtimeId,
      title,
      element,
      publishState: publishStateRef.current,
      initialPosition,
      floating,
      inactive,
      initialWidth,
      initialHeight,
      minimumWidth,
      minimumHeight,
      maximumWidth,
      maximumHeight,
      tabControls,
    });
  }, [workspace, runtimeId, element]);

  useLayoutEffect(() => {
    workspace?.updatePanel(runtimeId, {
      initialPosition,
      floating,
      inactive,
      initialWidth,
      initialHeight,
      minimumWidth,
      minimumHeight,
      maximumWidth,
      maximumHeight,
    });
  }, [
    workspace,
    runtimeId,
    initialPosition,
    floating,
    inactive,
    initialWidth,
    initialHeight,
    minimumWidth,
    minimumHeight,
    maximumWidth,
    maximumHeight,
  ]);

  useLayoutEffect(() => {
    workspace?.setTitle(runtimeId, title);
  }, [workspace, runtimeId, title]);

  return createPortal(children, element);
}
