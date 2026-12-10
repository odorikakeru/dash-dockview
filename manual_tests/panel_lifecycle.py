"""Exercise declarative panel lifecycle and stable content hosts.

Expected: closing either panel publishes its ID; Close with Dash and Open with
Dash remove and restore the same React panel host without changing the child
declaration. The host remains addressable by contentId.
"""

import os

from dash import Dash, Input, Output, _dash_renderer, callback, html, no_update

import dash_dockview as ddv

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__)

app.layout = html.Div(
    [
        html.Button("Close with Dash", id="close-panel"),
        html.Button("Open with Dash", id="open-panel"),
        html.Button("Activate with Dash", id="activate-panel"),
        html.Div(id="closed-panel"),
        html.Div(id="closed-sequence"),
        html.Div(id="active-panel"),
        html.Div(id="panel-event-kind"),
        html.Div(id="panel-event-origin"),
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    html.Div("Controls content", id="panel-content"),
                    id="controls",
                    title="Controls",
                    contentId="controls-host",
                    contentClassName="controls-host",
                ),
                ddv.DockviewPanel(
                    html.Div("Target content"),
                    id="target",
                    title="Target",
                ),
            ],
            id="workspace",
            style={"height": "400px"},
        ),
    ]
)


@callback(
    Output("workspace", "panel_action"),
    Input("close-panel", "n_clicks"),
    Input("open-panel", "n_clicks"),
    Input("activate-panel", "n_clicks"),
    prevent_initial_call=True,
)
def control_panel(close_clicks, open_clicks, activate_clicks):
    from dash import ctx
    if ctx.triggered_id is None:
        return no_update

    action = {
        "close-panel": "close",
        "open-panel": "open",
        "activate-panel": "activate",
    }[ctx.triggered_id]
    request = close_clicks or open_clicks or activate_clicks
    return {
        "action": action,
        "panelId": "controls",
        "requestId": f"{ctx.triggered_id}-{request}",
    }


@callback(Output("closed-panel", "children"), Input("workspace", "panelClosed"))
def report_closed(panel_closed):
    return "" if panel_closed is None else panel_closed["panelId"]


@callback(
    Output("closed-sequence", "children"),
    Input("workspace", "panelClosed"),
)
def report_closed_sequence(panel_closed):
    return "" if panel_closed is None else str(panel_closed["sequence"])


@callback(Output("active-panel", "children"), Input("workspace", "activePanel"))
def report_active(active_panel):
    return active_panel or ""


@callback(
    Output("panel-event-kind", "children"),
    Output("panel-event-origin", "children"),
    Input("workspace", "panelEvent"),
)
def report_panel_event(panel_event):
    if panel_event is None:
        return "", ""
    return panel_event["kind"], panel_event["origin"]


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8055")))
