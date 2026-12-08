"""Exercise callback-driven panel placement, floating, maximize, and events."""

import json
import os

os.environ["REACT_VERSION"] = "19.2.4"

from dash import Dash, Input, Output, callback, ctx, html

import dash_dockview as ddv


app = Dash(__name__)

app.layout = html.Div(
    [
        html.Button("Move B into A", id="move-b"),
        html.Button("Float B", id="float-b"),
        html.Button("Dock B", id="dock-b"),
        html.Button("Maximize B", id="maximize-b"),
        html.Button("Restore B", id="restore-b"),
        html.Button("Lock layout", id="lock-layout"),
        html.Button("Move B to missing panel", id="move-b-missing"),
        html.Pre(id="action-result"),
        html.Pre(id="panel-event"),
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
                ),
            ],
            id="workspace",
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
    action = {
        "move-b": "move",
        "float-b": "float",
        "dock-b": "dock",
        "maximize-b": "maximize",
        "restore-b": "restore",
        "move-b-missing": "move",
    }[ctx.triggered_id]
    result = {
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


@callback(Output("workspace", "locked"), Input("lock-layout", "n_clicks"))
def lock_layout(clicks):
    return bool((clicks or 0) % 2)


@callback(Output("action-result", "children"), Input("workspace", "panelActionResult"))
def show_action_result(result):
    return json.dumps(result, sort_keys=True)


@callback(Output("panel-event", "children"), Input("workspace", "panelEvent"))
def show_panel_event(event):
    return json.dumps(event, sort_keys=True)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8056")))
