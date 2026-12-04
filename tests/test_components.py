import pytest
from dash import Dash, dcc, html
import dash_dockview as ddv


def test_generated_components_keep_independent_ids():
    panel = ddv.DockviewPanel(
        [dcc.Graph(id="graph"), html.Div("plain"), html.Div(id={"type": "item", "index": 1})],
        id="graph-panel",
        title="Graph",
    )
    workspace = ddv.Dockview([panel, ddv.DockviewPanel("Hello", id="other", title="Other")], id="workspace")
    layout = workspace.to_plotly_json()
    assert layout["props"]["children"][0].id == "graph-panel"
    assert panel.children[0].id == "graph"
    assert panel.children[2].id == {"type": "item", "index": 1}
    assert len(layout["props"]["children"]) == 2


def test_required_panel_metadata():
    with pytest.raises(TypeError):
        ddv.DockviewPanel("content", title="Missing ID")


def test_dash_serves_bundle_and_layout():
    app = Dash(__name__)
    app.layout = ddv.Dockview(
        ddv.DockviewPanel(html.Div("content", id="inner"), id="panel", title="Panel"),
        id="workspace",
    )
    client = app.server.test_client()
    assert client.get("/_dash-layout").status_code == 200
    response = client.get("/_dash-component-suites/dash_dockview/dash_dockview.min.js")
    assert response.status_code == 200
    assert b"dockview" in response.data
