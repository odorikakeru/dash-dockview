"""Exercise callback-driven panel placement, floating, maximize, and events.

The lock test is interactive: click "Toggle layout lock", then try dragging
tab B onto tab A. A locked layout rejects the drag; programmatic actions still
run. The invalid-move test deliberately references a nonexistent panel to
exercise Dockview's action error result.
"""

import json
import os
from typing import Any

from dash import Dash, Input, Output, _dash_renderer, callback, ctx, dash, html

import dash_dockview as ddv

_dash_renderer._set_react_version("19.2.4")
app = Dash(__name__)

app.layout = html.Div(
    [
        html.H2("Callback panel controls"),
        html.P(
            "Move B and the other actions use Dash callbacks. Lock layout only "
            "blocks user drag-and-drop; it does not disable programmatic actions."
        ),
        html.Button("Move B into A", id="move-b"),
        html.Button("Float B", id="float-b"),
        html.Button("Dock B", id="dock-b"),
        html.Button("Maximize B", id="maximize-b"),
        html.Button("Restore B", id="restore-b"),
        html.Button("Lock layout (click again to unlock)", id="lock-layout"),
        html.Div("Layout lock: off", id="lock-state"),
        html.Button(
            "Test invalid move (expect error)",
            id="move-b-missing",
            title="Moves B relative to a panel that does not exist.",
        ),
        html.P("The invalid move should be rejected and reported below."),
        html.Strong("Most recent action result"),
        html.Pre(id="action-result"),
        html.Strong("Most recent panel event"),
        html.Pre(id="panel-event"),
        html.Strong("Most recent custom tab-control event"),
        html.Pre(id="tab-control-event"),
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    html.Div("Panel B"),
                    id="b",
                    title="B",
                    initialPosition={"referencePanel": "a", "direction": "right"},
                    initialWidth=320,
                    minimumWidth=160,
                ),
                ddv.DockviewPanel(
                    html.Div("Panel A"),
                    id="a",
                    title="A",
                    initialWidth=240,
                    maximumWidth=500,
                    tabControls=False,
                ),
                ddv.DockviewPanel(
                    html.Div("Panel C"),
                    id="c",
                    title="C",
                    initialPosition={"referencePanel": "a", "direction": "within"},
                    inactive=True,
                    tabControls={
                        "menuLabel": "Panel actions for {title}",
                        "items": [
                            {
                                "action": "float_dock",
                                "label": {
                                    "default": "Detach panel",
                                    "alternate": "Re-dock panel",
                                },
                            },
                            {"separator": True},
                            {
                                "id": "settings",
                                "label": "Panel settings",
                            },
                        ],
                    },
                ),
            ],
            id="workspace",
            tabControls=True,
            defaultHeaderPosition="top",
            closeEmptyGroups=True,
            style={"height": "400px"},
        ),
    ]
)


@callback(
    Output("workspace", "panel_action"),
    Input("move-b", "n_clicks"),
    Input("float-b", "n_clicks"),
    Input("dock-b", "n_clicks"),
    Input("maximize-b", "n_clicks"),
    Input("restore-b", "n_clicks"),
    Input("move-b-missing", "n_clicks"),
    prevent_initial_call=True,
)
def control_panel(*clicks):
    if not ctx.triggered_id:
        return dash.no_update

    action = {
        "move-b": "move",
        "float-b": "float",
        "dock-b": "dock",
        "maximize-b": "maximize",
        "restore-b": "restore",
        "move-b-missing": "move",
    }[ctx.triggered_id]
    result: dict[str, Any] = {
        "action": action,
        "panelId": "b",
        "requestId": f"{ctx.triggered_id}-{sum(value or 0 for value in clicks)}",
    }
    if ctx.triggered_id == "move-b":
        result["position"] = {
            "referencePanel": "a",
            "direction": "within",
            "index": 0,
        }
    elif ctx.triggered_id == "move-b-missing":
        result["position"] = {
            "referencePanel": "missing",
            "direction": "left",
        }
    elif action == "float":
        result["floating"] = {
            "position": {"top": 30, "left": 40},
            "width": 360,
            "height": 220,
        }
    elif action == "dock":
        result["position"] = {
            "referencePanel": "a",
            "direction": "right",
        }
    return result


@callback(
    Output("workspace", "locked"),
    Output("lock-state", "children"),
    Input("lock-layout", "n_clicks"),
)
def lock_layout(clicks):
    locked = bool((clicks or 0) % 2)
    return locked, f"Layout lock: {'on' if locked else 'off'}"


@callback(Output("action-result", "children"), Input("workspace", "panelActionResult"))
def show_action_result(result):
    return json.dumps(result, sort_keys=True)


@callback(Output("panel-event", "children"), Input("workspace", "panelEvent"))
def show_panel_event(event):
    return json.dumps(event, sort_keys=True)


@callback(
    Output("tab-control-event", "children"),
    Input("workspace", "tabControlEvent"),
)
def show_tab_control_event(event):
    return json.dumps(event, sort_keys=True)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8056")))
