from dash import Dash, dcc, html

import dash_dockview as ddv

app = Dash(__name__)

app.layout = html.Div(
    [
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    [
                        html.Label("Type TEST-123 below:"),
                        dcc.Input(
                            id="local-input",
                            value="",
                            persistence=False,
                        ),
                    ],
                    id="input-panel",
                    title="Input",
                ),
                ddv.DockviewPanel(
                    html.Div("Dock the Input panel here as a tab."),
                    id="target-panel",
                    title="Target",
                ),
            ],
            id="dockview",
            style={"height": "500px"},
        )
    ]
)


if __name__ == "__main__":
    app.run(debug=True)
