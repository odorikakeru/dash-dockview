import os

from dash import Dash, Input, Output, dcc, html

import dash_dockview as ddv

os.environ["REACT_VERSION"] = "19.2.4"
app = Dash(__name__, suppress_callback_exceptions=True)


def panels(include_extra=False):
    result = [
        ddv.DockviewPanel(
            [
                html.Button("Update", id="update-button"),
                html.Div("Initial content", id="output"),
                html.Label("Input state (should survive a move)"),
                dcc.Input(placeholder="Type here", debounce=True),
            ],
            id="controls-panel",
            title="Controls",
        ),
        ddv.DockviewPanel(
            [
                html.Button("Change graph", id="graph-button"),
                dcc.Graph(id="graph", figure={"data": [{"y": [1, 2, 1]}]}),
            ],
            id="graph-panel",
            title="Graph",
        ),
    ]
    if include_extra:
        result.append(ddv.DockviewPanel("Extra content", id="extra-panel", title="Extra"))
    return result


def workspace():
    return ddv.Dockview(panels(), id="workspace", style={"height": "70vh"})


app.layout = html.Div(
    [
        html.H1("Dash Dockview lifecycle demo"),
        html.P("Move or tab the panels, then use the controls again."),
        html.Button("Unmount / remount workspace", id="toggle-workspace"),
        html.Button("Add / remove extra panel", id="toggle-panel"),
        html.Div(workspace(), id="workspace-container"),
    ]
)


@app.callback(
        Output("workspace-container", "children"),
        Input("toggle-workspace", "n_clicks"),
        prevent_initial_call=True
)
def toggle_workspace(n_clicks):
    return None if n_clicks % 2 else workspace()


@app.callback(
        Output("workspace", "children"),
        Input("toggle-panel", "n_clicks"),
        prevent_initial_call=True
)
def toggle_panel(n_clicks):
    return panels(bool(n_clicks % 2))


@app.callback(
        Output("output", "children"),
        Input("update-button", "n_clicks"),
        prevent_initial_call=True
)
def update_output(n_clicks):
    return f"Updated {n_clicks} times"


@app.callback(
        Output("graph", "figure"),
        Input("graph-button", "n_clicks"),
        prevent_initial_call=True
)
def update_graph(n_clicks):
    return {"data": [{"y": [n_clicks, n_clicks + 1, n_clicks]}]}


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8050")))
