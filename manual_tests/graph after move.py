import plotly.graph_objects as go  # type: ignore
from dash import Dash, Input, Output, callback, dcc, html

import dash_dockview as ddv


def make_figure(update_number: int) -> go.Figure:
    return go.Figure(
        data=[
            go.Bar(
                x=["A", "B", "C"],
                y=[
                    update_number,
                    update_number + 1,
                    update_number + 2,
                ],
            )
        ],
        layout={
            "title": f"Update {update_number}",
            "uirevision": "graph-test",
        },
    )


app = Dash(__name__)

app.layout = html.Div(
    [
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    [
                        html.Button(
                            "Update graph",
                            id="update-graph-button",
                            n_clicks=0,
                        ),
                        html.Div(
                            "update=0",
                            id="graph-update-output",
                        ),
                    ],
                    id="graph-controls-panel",
                    title="Controls",
                ),
                ddv.DockviewPanel(
                    dcc.Graph(
                        id="test-graph",
                        figure=make_figure(0),
                    ),
                    id="graph-panel",
                    title="Graph",
                ),
            ],
            id="dockview",
            style={"height": "500px"},
        )
    ]
)


@callback(
    Output("test-graph", "figure"),
    Output("graph-update-output", "children"),
    Input("update-graph-button", "n_clicks"),
)
def update_graph(n_clicks):
    return make_figure(n_clicks), f"update={n_clicks}"


if __name__ == "__main__":
    app.run(debug=True)
