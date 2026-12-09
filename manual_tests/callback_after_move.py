import os

from dash import Dash, Input, Output, State, _dash_renderer, callback, html

import dash_dockview as ddv

_dash_renderer._set_react_version("19.2.4")
app = Dash(__name__)

app.layout = html.Div(
    [
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    [
                        html.Button(
                            "Increment",
                            id="increment-button",
                            n_clicks=0,
                        ),
                        html.Div(
                            "0",
                            id="counter-output",
                        ),
                    ],
                    id="controls-panel",
                    title="Controls",
                ),
                ddv.DockviewPanel(
                    html.Div("Move the Controls panel, then click again."),
                    id="target-panel",
                    title="Target",
                ),
            ],
            id="dockview",
            style={"height": "500px"},
        )
    ]
)


@callback(
    Output("counter-output", "children"),
    Input("increment-button", "n_clicks"),
    State("counter-output", "children"),
    prevent_initial_call=True,
)
def increment_counter(_n_clicks, current_value):
    return str(int(current_value) + 1)


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "8051")))
