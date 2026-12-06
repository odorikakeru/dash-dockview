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
  /**
   * Serialized Dockview layout (Dockview's native `toJSON()` output). Updated
   * when the user changes the arrangement; setting it restores that
   * arrangement. `children` remain authoritative for which panels exist.
   */
  layout?: Record<string, unknown> | null;
  /** Dash callback used to publish prop updates. */
  setProps?: (props: { layout: Record<string, unknown> }) => void;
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
  setProps,
}: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [workspace] = useState(() => new Workspace());
  const setPropsRef = useRef(setProps);

  useLayoutEffect(() => {
    setPropsRef.current = setProps;
  }, [setProps]);

  useLayoutEffect(() => {
    if (!host.current) return;
    const api = createDockview(host.current, {
      createComponent: ({ id: panelId }) => ({
        element: workspace.element(panelId),
        init: () => {},
      }),
    });
    workspace.attach(api, host.current, (serialized) =>
      setPropsRef.current?.({
        layout: serialized as unknown as Record<string, unknown>,
      }),
    );
    return () => {
      workspace.detach();
      api.dispose();
    };
  }, [workspace]);

  useLayoutEffect(() => {
    workspace.setLayout(layout);
  }, [workspace, layout]);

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
