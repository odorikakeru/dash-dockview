# dash-dockview

Experimental feasibility prototype for a [Dockview](https://dockview.dev/) Dash
component library. This is not production-ready.

## Compatibility

The development target is **Dash 4.5** with **React and React DOM 19.2.4**,
and `dockview-react` 8.11.1. Dash 4.5's React 19 support is experimental and
is **not the default**. Set `REACT_VERSION=19.2.4` before importing Dash (or
starting Python). Other Dash and React versions are outside this prototype's
support policy. The library does not depend on dash-mantine-components.

## Local development

Python 3.9+, Node.js and npm are required. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
npm ci
npm run typecheck
npm run generate
npm run build
npm run format:check
python -m playwright install chromium
python -m pytest
python -m build
```

`dash-generate-components` is Dash's current component generator; it reads
the TypeScript props and generates the Python classes and metadata in
`dash_dockview/`. The generated Python files, metadata, prop types and bundled
JS are committed so a built wheel can be used without Node. Edit `src/`, not
the generated files. The webpack bundle includes Dockview and its CSS but
externalizes React, React DOM, and JSX runtimes to the globals supplied by Dash
4.5. The exact React dev dependencies are for build/type checking only;
Dockview's peer dependencies support React 19. Dash loads its React 19 shim
before the component bundle.

The browser test uses Playwright's installed Chromium. To use an existing
Chromium binary instead, set `DASH_DOCKVIEW_CHROMIUM` to its absolute path.

## Usage

```python
import os
os.environ["REACT_VERSION"] = "19.2.4"  # before importing dash

from dash import Dash, Input, Output, callback, dcc, html
import dash_dockview as ddv

app = Dash(__name__)
app.layout = ddv.Dockview(
    [
        ddv.DockviewPanel(
            dcc.Graph(id="graph"),
            id="graph-panel",
            title="Graph",
        ),
        ddv.DockviewPanel(
            [html.Button("Update", id="button"), html.Div("Initial", id="output")],
            id="controls-panel",
            title="Controls",
        ),
    ],
    id="workspace",
    style={"height": "70vh"},
)

@callback(Output("output", "children"), Input("button", "n_clicks"), prevent_initial_call=True)
def update(n):
    return f"Updated {n} times"

if __name__ == "__main__":
    app.run()
```

`Dockview` is the workspace; each direct child should be a `DockviewPanel`.
Panel IDs must be unique strings and are Dockview panel identities, not the
IDs of their children. Children may contain nested trees, components without
IDs, or Dash pattern-matching IDs. `title` and `id` are required for a panel.
The workspace defaults to 500px high and 100% wide; `style` can override
these dimensions. The bundled Dockview CSS and `dockview-theme-abyss` class
provide the UI; no external UI framework or custom stylesheet is required.

## Demo and manual lifecycle check

```bash
python examples/app.py
```

Open the displayed URL. Click **Controls**, type in the input, and use
**Update**. Click **Graph** and use **Change graph**. Drag a tab to the side
of the workspace to split it, resize the divider, and use both buttons again.
Drag one tab onto the other tab bar to form a group, switch tabs, and confirm
the input value and callbacks still work. Use **Add / remove extra panel**
to exercise declarative reconciliation, and **Unmount / remount workspace**
to exercise cleanup. Automated Chromium coverage includes the drag, regroup,
callbacks, DOM identity, duplicate IDs, panel changes, and unmount/remount;
other browsers and complex drag gestures still need manual testing.

## Architecture and limitations

Dash renders the actual `DockviewPanel` components normally. Each panel
registers its own ID, title and stable empty content host with the enclosing
workspace and renders its Dash children into that host with a React portal.
Dockview manages the host's placement, while React continues to own the
children; we do not inspect child IDs, clone children, or move React-rendered
child nodes ourselves. Panels use Dockview's `always` renderer so inactive
tabs remain mounted. Moving or resizing panels does not replace the portal
target. Updating children does not recreate the workspace. Registration and
cleanup add/remove individual panel IDs, title changes update the existing
panel, and unmounting disposes the Dockview API and its resources.

The workspace is currently uncontrolled: user layout changes stay in
Dockview and do not call Dash `setProps`. The default Dockview close button
only closes the runtime panel; it does not remove its declaration from Dash,
and reopening it is not implemented. Remove panels through `children`
instead. Structural reordering of the Dash children list, changing a panel
ID, replacing the root, and explicit removal can remount children; only
Dockview positioning and normal child prop updates are intended to preserve
them. Keep each declared panel ID stable.

There is deliberately no `layout` prop yet. Dockview supplies `toJSON()` and
`fromJSON()`; a future controlled/persisted Dash prop should use that format,
reconcile its panel IDs with declared children, avoid feedback loops and
high-frequency callback traffic, and investigate `reuseExistingPanels` when
restoring layouts. No custom localStorage persistence, floating/pop-out API,
custom headers, event API, or other Dockview views are provided.
