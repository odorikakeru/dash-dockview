import os

os.environ["REACT_VERSION"] = "19.2.4"

from dash import Dash, Input, Output, State, callback, html
import dash_mantine_components as dmc

import dash_dockview as ddv


app = Dash(__name__)


def nested_workspace():
    return ddv.Dockview(
        [
            ddv.DockviewPanel(
                dmc.Text("Nested Dockview panel A"),
                id="nested-a",
                title="Nested A",
            ),
            ddv.DockviewPanel(
                dmc.Text("Nested Dockview panel B"),
                id="nested-b",
                title="Nested B",
            ),
        ],
        id="nested-dockview",
        style={"height": "180px", "marginTop": "8px"},
    )


app.layout = dmc.MantineProvider(
    [
        html.Div(
            [
                html.H2("DMC and Dockview compatibility"),
                html.Pre(
                    "Dash 4.5.2 | DMC 3.0.0 | React 19.2.4",
                    id="version-info",
                ),
            ],
            style={"padding": "8px"},
        ),
        ddv.Dockview(
            [
                ddv.DockviewPanel(
                    dmc.Stack(
                        [
                            dmc.TextInput(
                                id="dmc-input",
                                label="Text input",
                                placeholder="Type here",
                            ),
                            dmc.Select(
                                id="dmc-select",
                                label="Select",
                                data=["React", "Dash", "Dockview"],
                                value="Dash",
                            ),
                            dmc.Checkbox(
                                id="dmc-checkbox",
                                label="Checkbox",
                                checked=True,
                            ),
                            dmc.Slider(
                                id="dmc-slider",
                                label="Slider",
                                min=0,
                                max=100,
                                value=25,
                            ),
                            dmc.Text(id="dmc-state"),
                            dmc.Button(
                                "Open drawer",
                                id="open-drawer",
                                variant="light",
                            ),
                            dmc.Button(
                                "Open modal",
                                id="open-modal",
                                variant="light",
                            ),
                            dmc.Popover(
                                [
                                    dmc.PopoverTarget(
                                        dmc.Button("Open popover", id="popover-target")
                                    ),
                                    dmc.PopoverDropdown(
                                        dmc.Text("Popover content", id="popover-content")
                                    ),
                                ],
                                id="dmc-popover",
                                opened=False,
                            ),
                            dmc.HoverCard(
                                [
                                    dmc.HoverCardTarget(
                                        dmc.Button("Hover here", id="hover-target")
                                    ),
                                    dmc.HoverCardDropdown(
                                        dmc.Text("Hover card content", id="hover-content")
                                    ),
                                ],
                                id="dmc-hover",
                                openDelay=100,
                                closeDelay=100,
                            ),
                            dmc.Tooltip(
                                dmc.Button("Tooltip target", id="tooltip-target"),
                                label="Tooltip content",
                            ),
                            nested_workspace(),
                        ],
                        gap="sm",
                        p="md",
                    ),
                    id="dmc-controls",
                    title="DMC Controls",
                ),
                ddv.DockviewPanel(
                    dmc.Box(
                        [
                            dmc.Text("Move this panel and open the Drawer."),
                            dmc.Button(
                                "Open floating window",
                                id="open-floating",
                                variant="light",
                            ),
                            dmc.FloatingWindow(
                                [
                                    dmc.Text("Floating window", id="floating-title"),
                                    dmc.FloatingWindowResizeHandle(
                                        dmc.Button("Resize"),
                                        id="floating-resize",
                                        pos="absolute",
                                        right=8,
                                        bottom=8,
                                    ),
                                ],
                                id="dmc-floating",
                                initialPosition={"top": 140, "right": 40},
                                dimensions={
                                    "initialWidth": 260,
                                    "initialHeight": 150,
                                    "minWidth": 220,
                                    "minHeight": 120,
                                },
                                w=260,
                                h=150,
                                withBorder=True,
                                shadow="md",
                            ),
                        ],
                        p="md",
                    ),
                    id="dmc-overlay",
                    title="DMC Overlay",
                ),
            ],
            id="dmc-dockview",
            style={"height": "620px"},
        ),
        dmc.Drawer(
            dmc.Text("Drawer content", id="drawer-content"),
            id="dmc-drawer",
            title="DMC Drawer",
            opened=False,
            position="right",
        ),
        dmc.Modal(
            dmc.Text("Modal content", id="modal-content"),
            id="dmc-modal",
            title="DMC Modal",
            opened=False,
        ),
    ],
    theme={"primaryColor": "blue"},
)


@callback(
    Output("dmc-state", "children"),
    Input("dmc-input", "value"),
    Input("dmc-select", "value"),
    Input("dmc-checkbox", "checked"),
    Input("dmc-slider", "value"),
)
def update_control_state(text, select, checked, slider):
    return f"{text or ''} | {select or ''} | {checked} | {slider}"


@callback(
    Output("dmc-drawer", "opened"),
    Input("open-drawer", "n_clicks"),
    State("dmc-drawer", "opened"),
    prevent_initial_call=True,
)
def toggle_drawer(_clicks, opened):
    return not opened


@callback(
    Output("dmc-modal", "opened"),
    Input("open-modal", "n_clicks"),
    State("dmc-modal", "opened"),
    prevent_initial_call=True,
)
def toggle_modal(_clicks, opened):
    return not opened


@callback(
    Output("dmc-floating", "position"),
    Input("open-floating", "n_clicks"),
    prevent_initial_call=True,
)
def show_floating(_clicks):
    return {"right": 60, "bottom": 80}


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "8054")))
