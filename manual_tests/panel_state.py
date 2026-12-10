"""Exercise workspace and pattern-matching panel state snapshots."""

import json
import os

from dash import ALL, MATCH, Dash, Input, Output, _dash_renderer, callback, ctx, html

import dash_dockview as ddv

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__, suppress_callback_exceptions=True)


def panels(include_b=True):
    result = [
        ddv.DockviewPanel(
            [
                html.Div("Panel A content", id="panel-a-content"),
                html.Div(
                    id={"type": "panel-state-mirror", "index": "a"},
                ),
            ],
            id={"type": "dock-panel", "index": "a"},
            panelId="a",
            title="A",
        )
    ]
    if include_b:
        result.append(
            ddv.DockviewPanel(
                [
                    html.Div("Panel B content"),
                    html.Div(
                        id={"type": "panel-state-mirror", "index": "b"},
                    ),
                ],
                id={"type": "dock-panel", "index": "b"},
                panelId="b",
                title="B",
            )
        )
    return result


app.layout = html.Div(
    [
        html.Button("Close A", id="close-a"),
        html.Button("Open A", id="open-a"),
        html.Button("Remove B declaration", id="remove-b"),
        html.Div("Declared B", id="b-declaration-state"),
        html.Strong("Workspace state"),
        html.Pre(id="workspace-state"),
        html.Strong("ALL per-panel state"),
        html.Pre(id="all-panel-state"),
        ddv.Dockview(
            panels(),
            id="workspace",
            style={"height": "400px"},
        ),
    ]
)


@callback(
    Output("workspace", "panel_action"),
    Input("close-a", "n_clicks"),
    Input("open-a", "n_clicks"),
    prevent_initial_call=True,
)
def control_panel(close_clicks, open_clicks):
    action = "close" if ctx.triggered_id == "close-a" else "open"
    return {
        "action": action,
        "panelId": "a",
        "requestId": f"{ctx.triggered_id}-{(close_clicks or 0) + (open_clicks or 0)}",
    }


@callback(
        Output("workspace", "children"),
        Output("b-declaration-state", "children"),
        Input("remove-b", "n_clicks"),
        prevent_initial_call=True,
)
def remove_b(_clicks):
    return panels(include_b=False), "B declaration removed"


@callback(
        Output("workspace-state", "children"),
        Input("workspace", "panels")
)
def show_workspace_state(states):
    return json.dumps(states, indent=2, sort_keys=True)


@callback(
        Output("all-panel-state", "children"),
        Input({"type": "dock-panel", "index": ALL}, "panelState"),
)
def show_all_panel_state(states):
    return json.dumps(states, indent=2, sort_keys=True)


@callback(
        Output({"type": "panel-state-mirror", "index": MATCH}, "children"),
        Input({"type": "dock-panel", "index": MATCH}, "panelState"),
)
def show_matching_panel_state(state):
    if state is None:
        return ""
    return f"{state['panelId']}: open={state['open']} active={state['active']}"


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8057")))
