import json
from pathlib import Path

import pytest
from dash import Dash, dcc, html

import dash_dockview as ddv


def test_generated_components_keep_independent_ids():
    panel = ddv.DockviewPanel(
        [dcc.Graph(id="graph"), html.Div("plain"), html.Div(id={"type": "item", "index": 1})],
        id="graph-panel",
        title="Graph",
    )
    workspace = ddv.Dockview(
        [panel, ddv.DockviewPanel("Hello", id="other", title="Other")],
        id="workspace"
    )
    layout = workspace.to_plotly_json()
    assert layout["props"]["children"][0].id == "graph-panel"
    assert panel.children[0].id == "graph"
    assert panel.children[2].id == {"type": "item", "index": 1}
    assert len(layout["props"]["children"]) == 2


def test_panel_supports_pattern_matching_dash_id_and_runtime_id():
    panel = ddv.DockviewPanel(
        "Hello",
        id={"type": "dock-panel", "index": "hello"},
        panelId="hello",
        title="Hello",
    )
    assert panel.id == {"type": "dock-panel", "index": "hello"}
    assert panel.panelId == "hello"


def test_required_panel_metadata():
    with pytest.raises(TypeError):
        ddv.DockviewPanel("content", title="Missing ID")


def test_extended_layout_props_are_serialized():
    panel = ddv.DockviewPanel(
        "content",
        id="panel",
        title="Panel",
        initialPosition={"referencePanel": "other", "direction": "right"},
        floating={"width": 320, "height": 240, "position": {"top": 10, "left": 20}},
        minimumWidth=160,
        maximumHeight=600,
    )
    workspace = ddv.Dockview(
        panel,
        id="workspace",
        locked=True,
        disableDnd=True,
        disableGroupCreation=True,
        defaultHeaderPosition="left",
        singleTabMode="fullwidth",
        disableFloatingGroups=False,
        floatingGroupBounds={"minimumHeightWithinViewport": 100},
        floatingGroupDragHandle="titlebar",
        closeEmptyGroups=False,
        noPanelsOverlay="emptyGroup",
    )

    panel_props = panel.to_plotly_json()["props"]
    workspace_props = workspace.to_plotly_json()["props"]
    assert panel_props["initialPosition"]["referencePanel"] == "other"
    assert panel_props["floating"]["position"] == {"top": 10, "left": 20}
    assert panel_props["minimumWidth"] == 160
    assert workspace_props["locked"] is True
    assert workspace_props["disableGroupCreation"] is True
    assert workspace_props["defaultHeaderPosition"] == "left"
    assert workspace_props["floatingGroupBounds"] == {
        "minimumHeightWithinViewport": 100
    }


def test_group_management_and_header_props_are_serialized():
    header = ddv.DockviewGroupHeader(
        id="right-header",
        groupId="group-right",
        prefix=html.Span("Status"),
        left=html.Button("Left"),
        right=html.Button("Right"),
    )
    workspace = ddv.Dockview(
        header,
        id="workspace",
        group_action={
            "action": "add",
            "groupId": "group-right",
            "position": {"referencePanel": "main", "direction": "right"},
            "requestId": "split-1",
        },
    )

    assert header.to_plotly_json()["props"]["groupId"] == "group-right"
    assert workspace.to_plotly_json()["props"]["group_action"] == {
        "action": "add",
        "groupId": "group-right",
        "position": {"referencePanel": "main", "direction": "right"},
        "requestId": "split-1",
    }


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


def test_dockview_set_props_prop_type_accepts_dash_callback():
    """Development prop validation must accept Dash's injected setProps function."""
    prop_types = Path(ddv.__file__).with_name("proptypes.js").read_text(
        encoding="utf-8"
    )
    dockview_types = prop_types.split("pk.Dockview.propTypes = ", 1)[1].split(
        "pk.DockviewPanel.propTypes", 1
    )[0]
    set_props = [
        line.strip()
        for line in dockview_types.splitlines()
        if line.strip().startswith("setProps:")
    ]
    assert set_props == ["setProps:pt.any,"]

    metadata = json.loads(
        Path(ddv.__file__).with_name("metadata.json").read_text(encoding="utf-8")
    )
    prop = metadata["src/components/Dockview.tsx"]["props"]["setProps"]
    assert prop["required"] is False
    assert prop["type"]["name"] == "any"
