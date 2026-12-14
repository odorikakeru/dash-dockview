import React, { useContext, useSyncExternalStore } from "react";
import { createPortal } from "react-dom";
import { HeaderActionRegion, WorkspaceContext } from "../_workspace";

interface Props {
  /** Dash component ID used for React reconciliation. */
  id?: string | Record<string, unknown>;
  /** Dockview runtime group ID. */
  groupId: string;
  /** Dash content rendered before the group tabs. */
  prefix?: React.ReactNode;
  /** Dash content rendered on the left side of the group header. */
  left?: React.ReactNode;
  /** Dash content rendered on the right side of the group header. */
  right?: React.ReactNode;
}

/** Dash content rendered in one Dockview group header. */
export default function DockviewGroupHeader({
  groupId,
  prefix,
  left,
  right,
}: Props) {
  const workspace = useContext(WorkspaceContext);
  if (!workspace) {
    throw new Error("DockviewGroupHeader requires a Dockview parent");
  }

  useSyncExternalStore(
    workspace.subscribeHeaderTargets,
    workspace.getHeaderTargetVersion,
    workspace.getHeaderTargetVersion,
  );

  const regions: Array<[HeaderActionRegion, React.ReactNode]> = [
    ["prefix", prefix],
    ["left", left],
    ["right", right],
  ];

  return (
    <>
      {regions.map(([region, content]) => {
        if (content === undefined || content === null || content === false) {
          return null;
        }
        const target = workspace.headerTarget(groupId, region);
        return target
          ? React.createElement(
              React.Fragment,
              { key: region },
              createPortal(content, target),
            )
          : null;
      })}
    </>
  );
}
