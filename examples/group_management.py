"""Create groups and render application-owned controls in their headers."""

import json
import os

from dash import ALL, Dash, Input, Output, _dash_renderer, callback, ctx, html

import dash_dockview as ddv

_dash_renderer._set_react_version("19.2.4")
app = Dash(__name__)

app.layout = html.Div(
    [
        html.H2("Group management"),
        html.Button("Add group right of A", id="add-group"),
        html.Pre(id="result"),
        html.Pre(id="group-click"),
        ddv.Dockview(
            [
                ddv.DockviewPanel("Panel A", id="a", title="A"),
                ddv.DockviewPanel(
                    "Panel B",
                    id="b",
                    title="B",
                    initialPosition={"referencePanel": "a", "direction": "right"},
                ),
                ddv.DockviewGroupHeader(
                    id="group-header",
                    groupId="custom-group",
                    prefix=html.Span("Custom", id="group-status"),
                    right=html.Button(
                        "Header action",
                        id={
                            "type": "custom-group-action",
                            "group": "custom-group",
                        },
                    ),
                ),
            ],
            id="workspace",
            closeEmptyGroups=False,
            style={"height": "420px"},
        ),
    ]
)


@callback(
    Output("workspace", "group_action"),
    Input("add-group", "n_clicks"),
    prevent_initial_call=True,
)
def add_group(clicks):
    return {
        "action": "add",
        "groupId": "custom-group",
        "position": {"referencePanel": "a", "direction": "right"},
        "requestId": f"add-{clicks}",
    }


@callback(Output("result", "children"), Input("workspace", "groupActionResult"))
def show_result(result):
    return json.dumps(result, sort_keys=True)


@callback(
    Output("group-click", "children"),
    Input({"type": "custom-group-action", "group": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def show_group_click(_clicks):
    return json.dumps(ctx.triggered_id, sort_keys=True)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8058")))
