"""Exercise callback-driven group management and custom header controls."""

import json
import os
from typing import Any

from dash import (
    ALL,
    Dash,
    Input,
    Output,
    State,
    _dash_renderer,
    callback,
    ctx,
    dash,
    dcc,
    html,
)

import dash_dockview as ddv

_dash_renderer._set_react_version("19.2.4")
app = Dash(__name__)


def panels():
    return [
        ddv.DockviewPanel(
            html.Div("Panel A"),
            id="a",
            title="A",
            initialWidth=320,
        ),
        ddv.DockviewPanel(
            html.Div("Panel B"),
            id="b",
            title="B",
            initialPosition={"referencePanel": "a", "direction": "right"},
        ),
        ddv.DockviewPanel(
            html.Div("Panel C"),
            id="c",
            title="C",
            initialPosition={"referencePanel": "a", "direction": "within"},
        ),
    ]


app.layout = html.Div(
    [
        html.H2("Programmatic groups and header actions"),
        html.Button("Add right group", id="add-right"),
        html.Button("Add below group", id="add-below"),
        html.Button("Close C", id="close-c"),
        html.Button("Open C in right group", id="open-c-right"),
        html.Button("Move C to below group", id="move-c-below"),
        html.Button("Move below group", id="move-below"),
        html.Button("Lock right group", id="lock-right"),
        html.Button("Remove right group", id="remove-right"),
        html.Button("Test missing group", id="move-missing"),
        html.Button("Save layout", id="save-layout"),
        html.Button("Restore layout", id="restore-layout"),
        dcc.Store(id="saved-layout"),
        html.Strong("Group action result"),
        html.Pre(id="group-action-result"),
        html.Strong("Panel action result"),
        html.Pre(id="panel-action-result"),
        html.Strong("Group header action"),
        html.Pre(id="header-event"),
        html.Strong("Groups"),
        html.Pre(id="groups"),
        html.Strong("Layout"),
        html.Pre(id="layout"),
        ddv.Dockview(
            [
                *panels(),
                ddv.DockviewGroupHeader(
                    id="right-group-header",
                    groupId="group-right",
                    prefix=html.Span("R", id="right-prefix"),
                    left=html.Button(
                        "Left action",
                        id={
                            "type": "group-header-action",
                            "group": "group-right",
                            "region": "left",
                        },
                    ),
                    right=html.Button(
                        "Right action",
                        id={
                            "type": "group-header-action",
                            "group": "group-right",
                            "region": "right",
                        },
                    ),
                ),
                ddv.DockviewGroupHeader(
                    id="below-group-header",
                    groupId="group-below",
                    right=html.Button(
                        "Below action",
                        id={
                            "type": "group-header-action",
                            "group": "group-below",
                            "region": "right",
                        },
                    ),
                ),
            ],
            id="workspace",
            closeEmptyGroups=False,
            disableGroupCreation=True,
            style={"height": "420px"},
        ),
    ]
)


@callback(
    Output("workspace", "group_action"),
    Input("add-right", "n_clicks"),
    Input("add-below", "n_clicks"),
    Input("lock-right", "n_clicks"),
    Input("move-below", "n_clicks"),
    Input("remove-right", "n_clicks"),
    Input("move-missing", "n_clicks"),
    State("workspace", "groups"),
    prevent_initial_call=True,
)
def control_groups(*args):
    clicks = args[:-1]
    groups = args[-1] or []
    triggered = ctx.triggered_id
    if not triggered:
        return dash.no_update
    sequence = sum(value or 0 for value in clicks)
    common: dict[str, Any] = {
        "requestId": f"{triggered}-{sequence}",
    }
    if triggered == "add-right":
        return {
            **common,
            "action": "add",
            "groupId": "group-right",
            "position": {"referencePanel": "a", "direction": "right"},
        }
    if triggered == "add-below":
        a_group = next(group["groupId"] for group in groups if "a" in group["panelIds"])
        return {
            **common,
            "action": "add",
            "groupId": "group-below",
            "position": {"referenceGroup": a_group, "direction": "below"},
        }
    if triggered == "lock-right":
        return {
            **common,
            "action": "lock",
            "groupId": "group-right",
            "locked": "no-drop-target",
        }
    if triggered == "move-below":
        return {
            **common,
            "action": "move",
            "groupId": "group-below",
            "position": {"referenceGroup": "group-right", "direction": "above"},
        }
    if triggered == "remove-right":
        return {
            **common,
            "action": "remove",
            "groupId": "group-right",
        }
    return {
        **common,
        "action": "move",
        "groupId": "missing",
        "position": {"direction": "right"},
    }


@callback(
    Output("workspace", "panel_action"),
    Input("close-c", "n_clicks"),
    Input("open-c-right", "n_clicks"),
    Input("move-c-below", "n_clicks"),
    prevent_initial_call=True,
)
def control_panels(*clicks):
    triggered = ctx.triggered_id
    if not triggered:
        return dash.no_update
    action = "close" if triggered == "close-c" else "move"
    result: dict[str, Any] = {
        "action": "open" if triggered == "open-c-right" else action,
        "panelId": "c",
        "requestId": f"{triggered}-{sum(value or 0 for value in clicks)}",
    }
    if triggered == "open-c-right":
        result["position"] = {
            "referenceGroup": "group-right",
            "direction": "within",
        }
    elif triggered == "move-c-below":
        result["position"] = {
            "referenceGroup": "group-below",
            "direction": "within",
        }
    return result


@callback(
    Output("header-event", "children"),
    Input(
        {
            "type": "group-header-action",
            "group": ALL,
            "region": ALL,
        },
        "n_clicks",
    ),
    prevent_initial_call=True,
)
def header_action(_clicks):
    return json.dumps(ctx.triggered_id, sort_keys=True)


@callback(
    Output("group-action-result", "children"),
    Input("workspace", "groupActionResult"),
)
def group_result(result):
    return json.dumps(result, sort_keys=True)


@callback(
    Output("panel-action-result", "children"),
    Input("workspace", "panelActionResult"),
)
def panel_result(result):
    return json.dumps(result, sort_keys=True)


@callback(Output("groups", "children"), Input("workspace", "groups"))
def show_groups(groups):
    return json.dumps(groups, sort_keys=True)


@callback(Output("layout", "children"), Input("workspace", "layout"))
def show_layout(layout):
    return json.dumps(layout, sort_keys=True)


@callback(
    Output("saved-layout", "data"),
    Input("save-layout", "n_clicks"),
    State("workspace", "layout"),
    prevent_initial_call=True,
)
def save_layout(_clicks, layout):
    return layout


@callback(
    Output("workspace", "layout"),
    Input("restore-layout", "n_clicks"),
    State("saved-layout", "data"),
    prevent_initial_call=True,
)
def restore_layout(_clicks, layout):
    return layout


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8057")))
