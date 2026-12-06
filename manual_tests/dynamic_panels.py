from dash import Dash, Input, Output, State, callback, html

import dash_dockview as ddv


def make_panels(show_optional: bool):
    panels = [
        ddv.DockviewPanel(
            html.Div("Permanent content", id="permanent-content"),
            id="permanent-panel",
            title="Permanent",
        )
    ]

    if show_optional:
        panels.append(
            ddv.DockviewPanel(
                html.Div("Optional content", id="optional-content"),
                id="optional-panel",
                title="Optional",
            )
        )

    return panels


app = Dash(__name__)

app.layout = html.Div(
    [
        html.Button(
            "Toggle optional panel",
            id="toggle-button",
            n_clicks=0,
        ),
        html.Div(
            "visible",
            id="visibility-state",
        ),
        ddv.Dockview(
            make_panels(True),
            id="dockview",
            style={"height": "500px"},
        ),
    ]
)


@callback(
    Output("dockview", "children"),
    Output("visibility-state", "children"),
    Input("toggle-button", "n_clicks"),
    State("visibility-state", "children"),
    prevent_initial_call=True,
)
def toggle_panel(_n_clicks, current_state):
    show_optional = current_state != "visible"

    return (
        make_panels(show_optional),
        "visible" if show_optional else "hidden",
    )


if __name__ == "__main__":
    app.run(debug=True)
