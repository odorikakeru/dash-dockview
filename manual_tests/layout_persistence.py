"""Persistence: Dash built-in persistence of `layout`.

Operations: drag a tab, reload the page.
Expected: the arrangement is restored and Count keeps working.
Failure: the default arrangement returns after reload.
"""

import os

from dash import Dash, Input, Output, _dash_renderer, callback, html

import dash_dockview as ddv

READABLE = {"backgroundColor": "white", "color": "black"}

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__)

app.layout = html.Div(
    [
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    [
                        html.Button("Count", id="count-button", n_clicks=0, style=READABLE),
                        html.Div("0", id="count", style=READABLE),
                    ],
                    id="a",
                    title="A",
                ),
                ddv.DockviewPanel(html.Div("Panel B", style=READABLE), id="b", title="B"),
            ],
            id="workspace",
            persistence=True,
            persistence_type="local",
            persisted_props=["layout"],
            style={"height": "400px"},
        ),
    ]
)


@callback(
        Output("count", "children"),
        Input("count-button", "n_clicks"),
        prevent_initial_call=True
)
def count(clicks):
    return str(clicks)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8055")))
