"""Create groups and render application-owned controls in their headers."""

import json
import os

from dash import ALL, Dash, Input, Output, _dash_renderer, callback, ctx, html

import dash_dockview as ddv

_dash_renderer._set_react_version("19.2.4")
app = Dash(__name__)


def workspace_children(groups):
    panels = [
        ddv.DockviewPanel("Panel A", id="a", title="A"),
        ddv.DockviewPanel(
            "Panel B",
            id="b",
            title="B",
            initialPosition={"referencePanel": "a", "direction": "right"},
        ),
    ]
    headers = [
        ddv.DockviewGroupHeader(
            id={"type": "dockview-group-header", "group": group["groupId"]},
            groupId=group["groupId"],
            prefix=html.Span(f"Group {group['groupId']}"),
            right=html.Button(
                f"Header action ({group['groupId']})",
                id={
                    "type": "custom-group-action",
                    "group": group["groupId"],
                },
            ),
        )
        for group in groups or []
    ]
    return [*panels, *headers]


app.layout = html.Div(
    [
        html.H2("Group management"),
        html.Button("Add group right of A", id="add-group"),
        html.Button(
            "Allow drag-created groups",
            id="toggle-drag-group-creation",
        ),
        html.Pre(id="result"),
        html.Pre(id="group-click"),
        html.Pre(id="groups"),
        ddv.Dockview(
            workspace_children([]),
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
        "position": {"referencePanel": "a", "direction": "right"},
        "requestId": f"add-{clicks}",
    }


@callback(
    Output("workspace", "disableGroupCreation"),
    Output("toggle-drag-group-creation", "children"),
    Input("toggle-drag-group-creation", "n_clicks"),
)
def toggle_drag_group_creation(clicks):
    disabled = bool((clicks or 0) % 2)
    return disabled, (
        "Preventing drag-created groups" if disabled else "Allow drag-created groups"
    )


@callback(
    Output("workspace", "children"),
    Input("workspace", "groups"),
)
def sync_group_headers(groups):
    return workspace_children(groups)


@callback(Output("result", "children"), Input("workspace", "groupActionResult"))
def show_result(result):
    return json.dumps(result, sort_keys=True)


@callback(Output("groups", "children"), Input("workspace", "groups"))
def show_groups(groups):
    return json.dumps(groups, sort_keys=True)


@callback(
    Output("group-click", "children"),
    Input({"type": "custom-group-action", "group": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def show_group_click(_clicks):
    return json.dumps(ctx.triggered_id, sort_keys=True)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8058")))
