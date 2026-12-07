from dash import Dash, Input, Output, clientside_callback, dcc, html

import dash_dockview as ddv

app = Dash(__name__)

app.layout = html.Div(
    [
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    [
                        html.Div(
                            "Tracked DOM node",
                            id="tracked-node",
                        ),
                        html.Div(
                            id="identity-output",
                        ),
                        dcc.Interval(
                            id="identity-check",
                            interval=250,
                            n_intervals=0,
                        ),
                    ],
                    id="tracked-panel",
                    title="Tracked",
                ),
                ddv.DockviewPanel(
                    html.Div("Move the Tracked panel around this panel."),
                    id="target-panel",
                    title="Target",
                ),
            ],
            id="dockview",
            style={"height": "500px"},
        )
    ]
)


clientside_callback(
    """
    function(n_intervals) {
        const node = document.getElementById("tracked-node");

        if (!node) {
            return "ERROR: tracked node not found";
        }

        if (!window.__dockviewIdentityTest) {
            window.__dockviewIdentityTest = {
                mountCount: 0
            };
        }

        if (!node.dataset.identityToken) {
            window.__dockviewIdentityTest.mountCount += 1;

            node.dataset.identityToken =
                crypto.randomUUID !== undefined
                    ? crypto.randomUUID()
                    : Math.random().toString(36).slice(2);
        }

        return [
            "mountCount=" + window.__dockviewIdentityTest.mountCount,
            "token=" + node.dataset.identityToken
        ].join(" | ");
    }
    """,
    Output("identity-output", "children"),
    Input("identity-check", "n_intervals"),
)


if __name__ == "__main__":
    app.run(debug=True)
