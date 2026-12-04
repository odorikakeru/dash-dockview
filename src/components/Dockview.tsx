import React, { useLayoutEffect, useRef, useState } from "react";
import { createDockview } from "dockview-react";
import "dockview-react/dist/styles/dockview.css";
import { Workspace, WorkspaceContext } from "../_workspace";

interface Props {
  /** Dash component ID. */
  id?: string;
  /** DockviewPanel components. */
  children?: React.ReactNode;
  /** Workspace CSS styles. */
  style?: React.CSSProperties;
  /** Additional CSS class. */
  className?: string;
}

/** A workspace containing DockviewPanel components. */
export default function Dockview({ id, children, style, className }: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [workspace] = useState(() => new Workspace());

  useLayoutEffect(() => {
    if (!host.current) return;
    const api = createDockview(host.current, {
      createComponent: ({ id: panelId }) => ({
        element: workspace.element(panelId),
        init: () => {},
      }),
    });
    workspace.attach(api);
    return () => {
      workspace.detach();
      api.dispose();
    };
  }, [workspace]);

  return (
    <WorkspaceContext.Provider value={workspace}>
      <div
        id={id}
        ref={host}
        className={`dockview-theme-abyss ${className ?? ""}`}
        style={{ width: "100%", height: 500, ...style }}
      />
      {children}
    </WorkspaceContext.Provider>
  );
}
