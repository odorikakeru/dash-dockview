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
}

/** A logical panel in a Dockview workspace. */
export default function DockviewPanel({ id, title, children }: Props) {
  const workspace = useContext(WorkspaceContext);
  const [element] = useState(() => {
    const host = document.createElement("div");
    host.style.width = "100%";
    host.style.height = "100%";
    host.style.overflow = "auto";
    return host;
  });

  useLayoutEffect(() => {
    if (!workspace) throw new Error("DockviewPanel requires a Dockview parent");
    return workspace.register({ id, title, element });
  }, [workspace, id, element]);

  useLayoutEffect(() => {
    workspace?.setTitle(id, title);
  }, [workspace, id, title]);

  return createPortal(children, element);
}
