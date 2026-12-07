import React, { useContext, useLayoutEffect, useState } from "react";
import { createPortal } from "react-dom";
import { WorkspaceContext } from "../_workspace";

interface Props {
  /** Unique Dockview panel ID, independent of IDs inside the panel. */
  id: string;
  /** Text displayed on the panel tab. */
  title: string;
  /** Arbitrary Dash children. */
  children?: React.ReactNode;
  /** Optional DOM ID for the stable panel content host. */
  contentId?: string;
  /** Optional CSS class for the stable panel content host. */
  contentClassName?: string;
  /** Optional CSS styles for the stable panel content host. */
  contentStyle?: React.CSSProperties;
}

/** A logical panel in a Dockview workspace. */
export default function DockviewPanel({
  id,
  title,
  children,
  contentId,
  contentClassName,
  contentStyle,
}: Props) {
  const workspace = useContext(WorkspaceContext);
  const [element] = useState(() => {
    const host = document.createElement("div");
    host.style.width = "100%";
    host.style.height = "100%";
    host.style.overflow = "auto";
    host.dataset.dashDockviewPanel = "";
    host.dataset.dashDockviewPanelId = id;
    return host;
  });

  useLayoutEffect(() => {
    element.dataset.dashDockviewPanelId = id;
    if (contentId) element.id = contentId;
    else element.removeAttribute("id");
    element.className = contentClassName ?? "";
    element.style.cssText = "";
    element.style.width = "100%";
    element.style.height = "100%";
    element.style.overflow = "auto";
    Object.assign(element.style, contentStyle);
  }, [element, id, contentId, contentClassName, contentStyle]);

  useLayoutEffect(() => {
    if (!workspace) throw new Error("DockviewPanel requires a Dockview parent");
    return workspace.register({ id, title, element });
  }, [workspace, id, element]);

  useLayoutEffect(() => {
    workspace?.setTitle(id, title);
  }, [workspace, id, title]);

  return createPortal(children, element);
}
