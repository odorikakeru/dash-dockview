"""Test 1/3: observe `layout`.

Operations: drag a tab to another edge, drag it elsewhere, drag the sash
between two groups.
Expected: `#layout-display` changes after every operation and `#layout-calls`
increases by about one per operation (never keeps growing while idle).
Failure: `layout` never changes, only changes for some operations, or
`#layout-calls` keeps increasing without interaction.
"""

import json
import os

from dash import Dash, Input, Output, _dash_renderer, callback, html

import dash_dockview as ddv

READABLE = {"backgroundColor": "white", "color": "black"}
calls = {"count": 0}

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__)

app.layout = html.Div(
    [
        ddv.Dockview(
            [
                ddv.DockviewPanel(html.Div("Panel A", style=READABLE), id="a", title="A"),
                ddv.DockviewPanel(html.Div("Panel B", style=READABLE), id="b", title="B"),
                ddv.DockviewPanel(html.Div("Panel C", style=READABLE), id="c", title="C"),
            ],
            id="workspace",
            style={"height": "400px"},
        ),
        html.Div(id="layout-calls", style=READABLE),
        html.Pre(id="layout-display", style={**READABLE, "maxHeight": "300px", "overflow": "auto"}),
    ]
)


@callback(
    Output("layout-display", "children"),
    Output("layout-calls", "children"),
    Input("workspace", "layout"),
)
def display_layout(layout):
    calls["count"] += 1
    return json.dumps(layout, indent=2), str(calls["count"])


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8052")))
