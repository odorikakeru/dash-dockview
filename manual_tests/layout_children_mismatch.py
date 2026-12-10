"""Test 5: declared children versus a saved layout.

5A: Children A,B -> Save -> Children A,B,C -> Restore.
    Expected: C stays visible (a tab) and A, B keep the saved arrangement.
5B: Children A,B,C -> Save -> Children A,B -> Restore.
    Expected: no C tab or content anywhere; A and B still work.
Failure: C disappears (5A), or C reappears / a duplicate or empty group is left
behind (5B).
"""
import os

from dash import Dash, Input, Output, State, _dash_renderer, callback, ctx, dcc, html

import dash_dockview as ddv

READABLE = {"backgroundColor": "white", "color": "black"}

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__)


def panels(ids):
    return [
        ddv.DockviewPanel(
            [
                html.Button(f"Count {name}", id=f"count-{name}", n_clicks=0, style=READABLE),
                html.Div("0", id=f"out-{name}", style=READABLE),
            ],
            id=name,
            title=name.upper(),
        )
        for name in ids
    ]


app.layout = html.Div(
    [
        html.Button("Save", id="save", style=READABLE),
        html.Button("Children A,B", id="ab", style=READABLE),
        html.Button("Children A,B,C", id="abc", style=READABLE),
        html.Button("Restore", id="restore", style=READABLE),
        dcc.Store(id="saved"),
        ddv.Dockview(panels("ab"), id="workspace", style={"height": "400px"}),
    ]
)
app.validation_layout = html.Div([app.layout, *panels("abc")])


@callback(
        Output("workspace", "children"),
        Input("ab", "n_clicks"),
        Input("abc", "n_clicks"),
        prevent_initial_call=True,
)
def set_children(_ab, _abc):
    return panels("abc" if ctx.triggered_id == "abc" else "ab")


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


for name in "abc":

    @callback(
            Output(f"out-{name}", "children"),
            Input(f"count-{name}", "n_clicks"),
            prevent_initial_call=True
    )
    def count(clicks):
        return str(clicks)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8054")))
