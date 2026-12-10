"""Test 2/4: restore `layout`.

Operations: click Save (layout A), drag a tab to rearrange (layout B), click
Restore. Interleave clicks on Count, typing in the input and Update graph.
Expected: Restore visibly returns to layout A; `#count` keeps counting; the
input keeps its text (panels are reused, not remounted); the graph still
updates.
Failure: the arrangement does not change back, a count restarts, the typed
text disappears, or the graph stops updating.
"""

import os

from dash import Dash, Input, Output, State, _dash_renderer, callback, dcc, html

import dash_dockview as ddv

READABLE = {"backgroundColor": "white", "color": "black"}

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__)

app.layout = html.Div(
    [
        html.Button("Save", id="save", style=READABLE),
        html.Button("Restore", id="restore", style=READABLE),
        dcc.Store(id="saved"),
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    [
                        html.Button("Count", id="count-button", n_clicks=0, style=READABLE),
                        html.Div("0", id="count", style=READABLE),
                        dcc.Input(id="text", placeholder="Type here", persistence=False),
                    ],
                    id="a",
                    title="A",
                ),
                ddv.DockviewPanel(
                    [
                        html.Button("Update graph", id="graph-button", style=READABLE),
                        dcc.Graph(id="graph", figure={"data": [{"y": [1, 2, 1]}]}),
                    ],
                    id="b",
                    title="B",
                ),
                ddv.DockviewPanel(html.Div("Panel C", style=READABLE), id="c", title="C"),
            ],
            id="workspace",
            style={"height": "400px"},
        ),
    ]
)


@callback(
    Output("saved", "data"),
    Input("save", "n_clicks"),
    State("workspace", "layout"),
    prevent_initial_call=True
)
def save(_clicks, layout):
    return layout


@callback(
        Output("workspace", "layout"),
        Input("restore", "n_clicks"),
        State("saved", "data"),
        prevent_initial_call=True
)
def restore(_clicks, saved):
    return saved


@callback(
        Output("count", "children"),
        Input("count-button", "n_clicks"),
        prevent_initial_call=True
)
def count(clicks):
    return str(clicks)


@callback(
        Output("graph", "figure"),
        Input("graph-button", "n_clicks"),
        prevent_initial_call=True
)
def update_graph(clicks):
    return {"data": [{"y": [clicks, clicks + 1, clicks]}]}


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8053")))
