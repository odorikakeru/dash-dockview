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

`Dockview` is the workspace; its direct children are `DockviewPanel`
declarations and optional `DockviewGroupHeader` content.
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

The default Dockview close button only closes the runtime panel; it does not
remove its declaration from Dash. The workspace publishes that event through
`panelClosed`, and a closed declaration can be reopened with `panel_action`.
Remove panels through `children` when they should no longer exist. Structural
reordering of the Dash children list, changing a panel ID, replacing the root,
and explicit removal can remount children; only Dockview positioning and
normal child prop updates are intended to preserve them. Keep each declared
panel ID stable.

`panel_action` accepts a fresh dictionary. Supported actions are `open`,
`close`, `activate`, `move`, `maximize`, `restore`, `float`, and `dock`:

```python
{
    "action": "move",
    "panelId": "controls",
    "requestId": "move-controls-1",  # change for each programmatic request
    "position": {
        "referencePanel": "results",
        "direction": "left",  # within, left, right, above, or below
        "index": 0,           # optional tab index when direction is within
    },
}
```

For an `open`, `position` is applied only when the declaration is currently
closed. If no reference panel is needed, pass an edge direction such as
`{"direction": "right"}`. To open into a floating group, use either
`"floating": True` or a dictionary with `x`, `y`, `width`, `height`,
`position` (`top`/`bottom` plus `left`/`right`), and `dragHandle`.

`float` accepts the same floating dictionary. `dock` accepts the same
`position` shape as `move`; omit the reference to create a group at the right
edge or specify another edge direction. `maximize` and `restore` operate on
the containing grid group. A floating panel must be docked before it can be
maximized. Popout groups are intentionally not exposed.

Panel placement also accepts a group as the target. This is useful for opening
or moving a declared panel into an empty programmatic group:

```python
{
    "action": "open",
    "panelId": "notes",
    "requestId": "open-notes-1",
    "position": {
        "referenceGroup": "sidebar",
        "direction": "within",
    },
}
```

Every action publishes `panelActionResult`:

```python
{
    "action": "move",
    "panelId": "controls",
    "requestId": "move-controls-1",
    "status": "success",  # success, ignored, or error
    "sequence": 1,
    "message": None,
}
```

`panelEvent` reports semantic runtime changes as Dash values:

```python
{
    "kind": "float",      # open, close, activate, move, maximize, restore,
                          # float, or dock
    "panelId": "controls",
    "origin": "user",     # user or api
    "sequence": 2,
    "requestId": "float-controls-1",  # present for correlated API actions
}
```

`panelClosed` remains as the backward-compatible close-specific prop and is
`{panelId, sequence}`. `activePanel` is the current runtime panel ID (or
`None`). Removing a Dockview runtime tab and removing its Dash declaration are
deliberately separate operations, so a callback may first close an overlay and
then update `children`.

## Programmatic groups

Use `group_action` for group-level operations. The payload names follow the
existing `panel_action` convention and mirror Dockview's JavaScript fields, so
`referenceGroup` and `referencePanel` map directly to upstream options:

```python
{
    "action": "add",
    "groupId": "notes-group",  # optional for add
    "requestId": "add-notes-1",
    "position": {
        "referencePanel": "editor",
        "direction": "right",  # left, right, above, or below
    },
}
```

Supported group actions are:

- `add`: create an empty group at an absolute direction or relative to a
  panel/group.
- `move`: move a group relative to another panel/group or to an absolute edge.
- `remove`: remove a group and close its runtime panels.
- `lock`: set an upstream group lock to `True`, `False`, or
  `"no-drop-target"`.

Group actions publish `groupActionResult` with `action`, `groupId`, `status`,
`sequence`, optional `requestId`, and an optional `message`. As with panel
actions, use a fresh dictionary and request ID for each request. Invalid
references return `status="error"`; failed operations do not alter the
workspace.

`groups` is a read-only snapshot of Dockview's runtime groups:

```python
{
    "groupId": "notes-group",
    "panelIds": ["notes"],
    "activePanelId": "notes",
    "active": False,
    "locked": False,
    "location": "grid",
    "edge": None,
    "headerPosition": "top",
}
```

`activeGroup` is the current runtime group ID, or `None`. Group IDs are
Dockview IDs: an explicit `groupId` supplied to an `add` action is reused when
possible, and generated IDs otherwise follow Dockview's normal behavior.
Applications should read `groups`, `activeGroup`, and `panels` rather than keep
a separate layout model. Intentionally empty groups created by `add` survive
normal layout serialization/restoration. Groups emptied solely because a saved
layout references an undeclared panel are still pruned so removed Dash
declarations are not resurrected.

## Custom group headers

Declare Dash content for a known group with `DockviewGroupHeader`. The
`prefix`, `left`, and `right` properties correspond to Dockview's documented
header-action regions:

```python
ddv.DockviewGroupHeader(
    id="notes-header",
    groupId="notes-group",
    prefix=html.Span("Notes"),
    right=html.Button(
        "Split right",
        id={
            "type": "split-group",
            "group": "notes-group",
            "direction": "right",
        },
    ),
)
```

The component can be declared before its group exists. When Dockview creates
or recreates that group, the Dash children are portalled into the exact header
hosts and cleaned up when the group is removed. For generated group IDs, read
`groups` and return `DockviewGroupHeader` declarations with pattern-matching
child IDs. A callback then receives the originating group directly in
`ctx.triggered_id`; it does not need to infer identity from the globally active
group.

Dockview remains responsible for group lifecycle and layout. The wrapper does
not provide built-in split buttons or prescribe control behavior. The
application decides which Dash components to place in each header and which
`group_action` or `panel_action` those callbacks issue.

See `manual_tests/group_controls.py` for the complete interaction example.

## Upstream API and licensing

These operations and header regions use the documented free `dockview-react`
8.11.1 APIs: `addGroup`, `removeGroup`, group `moveTo`, group `locked`, panel
placement with `referenceGroup`, and the left/right/prefix header renderer
factories. Both `dockview` and `dockview-react` 8.11.1 are MIT-licensed.
Dockview Enterprise is a separate package; this project does not depend on,
inspect, copy, or approximate Enterprise modules. Global `locked` and
`disableDnd`, plus per-group locking, only restrict user interaction and leave
programmatic API operations available. Dockview 8.11.1's serialized layout
does not retain runtime per-group `locked` values, so applications that persist
restricted layouts must reapply the desired `lock` actions after restoration.

Dockview 8.11.1 does not have a single option that disables only drag-created
groups. Its documented `onWillShowOverlay` and `onWillDrop` hooks do allow that
policy to be implemented without replacing Dockview's docking engine.
`disableGroupCreation=True` wraps those upstream hooks: tab reordering and
center drops into existing groups remain available, while panel split and
layout-edge drops are cancelled. Full `disableDnd=True` remains available when
all user drag-and-drop should be disabled.

## Panel state registry

`Dockview.panels` is a snapshot of every declared `DockviewPanel`, including
runtime-closed panels:

```python
[
    {
        "panelId": "controls",
        "title": "Controls",
        "declared": True,
        "mounted": True,
        "open": True,
        "active": False,
        "location": "grid",  # grid, floating, edge, popout, or closed
        "groupId": "1",
        "maximized": False,
        "edge": None,
    }
]
```

Use this prop with `Input("workspace", "panels")` or
`State("workspace", "panels")` when a callback needs the complete workspace
inventory. A runtime close does not remove the panel from this list: it changes
`open` to `False` and `location` to `"closed"`. Removing the declaration from
`children` removes the entry. `layout` remains the geometry/arrangement value;
`panels` is the lifecycle and identity registry.

Each `DockviewPanel` also publishes the same value as `panelState`. Existing
string IDs remain unchanged:

```python
ddv.DockviewPanel(..., id="controls", title="Controls")
```

To use Dash pattern-matching IDs, keep the Dockview runtime ID separate:

```python
ddv.DockviewPanel(
    ...,
    id={"type": "dock-panel", "index": "controls"},
    panelId="controls",
    title="Controls",
)
```

This supports per-panel `MATCH` callbacks and `ALL` state lists:

```python
@callback(
    Output("all-panel-state", "children"),
    Input({"type": "dock-panel", "index": ALL}, "panelState"),
)
def show_all_states(states):
    return str(states)
```

A dictionary `id` requires `panelId`; a string `id` supplies the runtime
`panelId` automatically. Runtime panel IDs remain the values used by
`panel_action`, `layout`, and panel events.

`mounted=True` is deliberate for a declared but closed panel: React continues
to own its stable portal host so uncontrolled input and component state can
survive close/reopen. Applications that need to reclaim that memory should
remove the panel declaration from `children`; merely closing the runtime tab
does not do so.

Panel declarations can provide placement and constraints for their initial
runtime creation:

```python
ddv.DockviewPanel(
    ...,
    id="controls",
    title="Controls",
    initialPosition={"referencePanel": "results", "direction": "left"},
    initialWidth=320,
    minimumWidth=240,
    maximumWidth=600,
)
```

`initialPosition`, initial/floating placement, and initial dimensions apply
when a panel is created or reopened. Size constraints also update on an open
panel. If a referenced panel is not yet declared or open, the wrapper retries
after the current React/Dash update and falls back to Dockview's default
position rather than hiding the panel.

## Workspace behavior options

The workspace exposes commonly useful Dockview policy options as normal Dash
props:

```python
ddv.Dockview(
    ...,
    locked=False,
    disableDnd=False,
    defaultHeaderPosition="top",  # top, bottom, left, or right
    singleTabMode="fullwidth",    # fullwidth or default
    disableFloatingGroups=False,
    floatingGroupBounds="boundedWithinViewport",
    floatingGroupDragHandle="titlebar",  # titlebar or tabbar
    closeEmptyGroups=True,
    noPanelsOverlay="watermark",  # watermark or emptyGroup
)
```

These options are passed when Dockview is created and updated with
`api.updateOptions(...)` when their Dash props change. `locked` and
`disableDnd` are different controls: locking prevents interactive
drop/movement operations while retaining the programmatic API, and
`disableDnd` disables Dockview drag and drop more broadly.

## Opt-in tab controls

Panel tabs can expose an ellipsis menu for common Dockview operations:

```python
ddv.Dockview(
    [...],
    id="workspace",
    tabControls=True,
)
```

The default menu contains `maximize/restore` and `float/dock`. It is disabled
unless explicitly enabled. Configuration can be scoped to the workspace and
overridden by a panel:

```python
ddv.Dockview(
    [
        ddv.DockviewPanel(
            ...,
            id="output",
            title="Output",
            tabControls={
                "menuLabel": "Panel actions for {title}",
                "items": [
                    {
                        "action": "float_dock",
                        "label": {
                            "default": "Float",
                            "alternate": "Dock",
                        },
                    },
                    {"separator": True},
                    {
                        "id": "settings",
                        "label": "Settings",
                    },
                ],
            },
        ),
        ddv.DockviewPanel(
            ...,
            id="log",
            title="Log",
            tabControls=False,
        ),
    ],
    tabControls=True,
)
```

`True` enables the standard items, `False` disables the menu, and an object
with `items` supplies that tab's menu. A panel's value takes precedence over
the workspace default; omitting it inherits the workspace value. These are
initial-render controls because changing a Dockview tab renderer at runtime
would otherwise require replacing the runtime panel and can remount content.

An item may be a built-in action name, or an object. Built-in actions can
override `id`, `label`, `ariaLabel`, and `disabled`. Stateful labels use
`default` and `alternate` values for maximize/restore and float/dock. Custom
items provide `id` and `label`; selecting one publishes `tabControlEvent`:

```python
{
    "panelId": "output",
    "itemId": "settings",
    "sequence": 1,
}
```

`menuLabel` supports a `{title}` placeholder for localization. A
`{"separator": True}` item adds a divider.

The existing close button is independent and remains the rightmost action.
Built-in menu actions publish the same `panelEvent` values as callback-driven
actions, with `"origin": "user"`. Maximize operates on the panel's whole
Dockview group. The menu supports keyboard navigation, Escape, outside click,
and focus restoration. Icon rendering is intentionally not coupled to a
specific icon library in this initial API; custom menu events allow
applications to own richer follow-up UI without adding a dependency to
dash-dockview.

## Layout state

`Dockview.layout` is Dockview's native `toJSON()` output and works as normal
Dash `Input`, `State` and `Output`. It starts as `None` (no external layout).
No schema wrapper is added: Dockview's JSON has no version field, so a
`{"schemaVersion": 1, "layout": ...}` envelope would only start to pay off
once this library needs to migrate saved layouts; it can be added then
without touching the Dockview API calls.

* **Dockview to Dash.** The component subscribes to `onDidLayoutChange` (all
  reasons: structure, geometry, active tab) and calls `setProps({layout})`
  with `toJSON()`. Dockview coalesces its own notifications per microtask, but
  a sash drag emits geometry changes on every pointer move, so publishing is
  held while a pointer button is down inside the workspace and flushed on
  `pointerup`/`pointercancel`: one update with the final sizes. A tab drag
  may publish twice (tab activated, then moved).
* **Dash to Dockview.** A changed `layout` prop is applied with
  `fromJSON(layout, {reuseExistingPanels: true})` on the existing Dockview
  instance. Panels are reused, so each panel's content host element and its
  React children are not remounted: callbacks, `dcc.Graph`, DOM identity and
  uncontrolled input text survive (covered by `tests/test_layout.py`).
  Dockview does rebuild its group and tab elements (and loses tab focus).
* **No feedback loop.** The component remembers the JSON of the last layout
  both sides agree on (published or applied). A prop equal to it is ignored,
  and after an apply the next layout notification is only published if
  `toJSON()` differs from it. Nothing uses timers.
* **`children` own panel existence; `layout` owns arrangement.** Before
  applying, entries for undeclared panels are dropped (titles come from the
  declared panels), declared panels absent from the layout are added at
  Dockview's default position, and groups left empty are removed. An invalid
  layout or a failed `fromJSON` is logged and declared panels are re-added.
  The corrected arrangement is then published back to Dash.
* **Persistence.** Dash's built-in persistence works:
  `persistence=True, persistence_type="local", persisted_props=["layout"]`
  (see `manual_tests/layout_persistence.py`); the component declares no
  defaults for these props, so pass them explicitly.

Limitations: setting `layout=None` from a callback does nothing; closing a
tab with its X and floating/pop-out groups are not supported (a layout that
contains them is passed to Dockview unchanged); if Dash echoes back an older
published layout after a newer one was published (very rapid consecutive
changes), the older one would be re-applied.

Manual scripts live in `manual_tests/layout_*.py`; each states the operation,
expected result and failure condition. `tests/test_layout.py` automates them.
Run `python manual_tests/panel_state.py` to inspect the workspace `panels`
snapshot and per-panel Dash `MATCH`/`ALL` state callbacks.

No custom localStorage persistence, floating/pop-out API,
custom headers, event API, or other Dockview views are provided.

## Stable content hosts

Every `DockviewPanel` creates a persistent content host with
`data-dash-dockview-panel` and `data-dash-dockview-panel-id` attributes.
`contentId`, `contentClassName`, and `contentStyle` can make that host directly
addressable for CSS, measurement, or portal targets. `contentId` must be
unique in the page.

For example, a portal-based component can use `portalProps.target` set to
`"#controls-portal-host"` when the corresponding panel declares
`contentId="controls-portal-host"`. This is opt-in: fixed-position viewport
overlays often should continue to portal to `body`.

## Stacking and containment

Dockview panel hosts use scrolling overflow, but body-portaled overlays are no
longer descendants of that host. Consequently:

- A body portal is not clipped by the panel and generally uses viewport
  coordinates. It can outlive a runtime panel close until its owning Dash
  component is unmounted or its `opened` prop is set to false.
- A panel-host portal is clipped by that panel and participates in its
  scrolling and stacking context. Use this only for overlays that should be
  panel-contained.
- Z-index must be coordinated at the application level. A Dockview tab or
  floating group should not depend on a particular UI framework's overlay
  z-index.
- Focus traps, outside-click handling, Escape handling, and scroll locking
  belong to the overlay component, not Dockview. Closing a panel should close
  panel-owned overlays before removing the Dash declaration.

## Dash Mantine Components compatibility

The compatibility probe targets Dash Mantine Components 3.0.0 with Dash 4.5.2
and React 19.2.4. It includes normal controls, Slider, Popover, HoverCard,
Tooltip, Drawer, Modal, and the DMC `FloatingWindow` component. Run it with:

```bash
python manual_tests/dmc_compatibility.py
python -m pytest tests/test_dmc_compatibility.py
```

Observed behavior:

| Surface | Behavior |
| --- | --- |
| Text input, Select, Checkbox, Slider | Render and remain usable after panel drag, tab regrouping, and group changes; callbacks continue to run. |
| Popover | Opens from a DMC target and remains associated with the target after panel movement. |
| HoverCard and Tooltip | Render and open normally in the panel. |
| Drawer and Modal | Render correctly; Escape closes them and no console or page errors are reported. |
| FloatingWindow | Renders as a viewport-fixed, portaled window. It remains visible after closing its declaring Dockview panel. |
| Dockview inside DMC containers | A nested Dockview workspace renders inside a DMC panel and can retain its own tabs. |

The high-risk limitation is panel close with portaled overlays. Dockview's
close button removes the runtime panel but does not remove or remount its Dash
declaration. DMC components that portal to `document.body`, especially
`FloatingWindow`, Modal, and Drawer, can therefore outlive or lose the context
of their declaring panel. Modal and Drawer dismissal worked in the probe, but
any close-policy change should be coordinated with Dockview panel close and
declaration lifecycle.

Other likely limitations to validate in larger applications are stacking
contexts and z-index ownership, viewport-fixed positioning after panel
movement, nested scrolling, focus traps, and programmatic reopen after runtime
close. The current mitigation is to keep overlays in the panel as normal,
non-destructive flows unless portal behavior is explicitly required. If a
panel must control an overlay, use callback state that closes the overlay
before removing the panel declaration.

## Compatibility remediation priorities

1. **Add a Dockview close/remove event.** The runtime close button and
   declarative Dash child list are currently independent. Expose closed panel
   IDs or a close-request callback so applications can close DMC overlays and
   update `children` deliberately instead of leaving both lifecycles implicit.
2. **Make panel hosts observable and safely scoped.** A stable panel ID or
   named host attribute would let DMC and other portal-based components choose
   a panel-local portal target when desired. This should remain opt-in because
   viewport-fixed windows and modals should commonly keep viewport/body portals.
3. **Document stacking and containment boundaries.** Dockview should not
   attempt to move or clip DMC overlays itself. Apps should choose
   `withinPortal=False` only when panel containment is intentional, and DMC
   popups should use DMC's `portalProps.target` when a stable named target is
   required.
4. **Keep DMC and Dockview independent.** The observed normal DMC
   components already work through the existing React portal. A DMC-side change
   is warranted only if repeated testing finds a library-wide portal or close
   lifecycle defect rather than a Dockview close-policy problem. Dockview must
   not import or depend on DMC, and DMC must not be required for any Dockview
   feature.

## Optional theme integration

Dockview's default appearance remains `dockview-theme-abyss`. An explicit
Mantine-compatible preset is available without importing DMC or inspecting a
React context:

```python
ddv.Dockview(
    ...,
    theme_preset="mantine",
    tab_variant="default",
)
```

The preset reads Mantine CSS variables when `MantineProvider` is present and
falls back to a neutral light palette otherwise. It follows Mantine
light/dark and primary-color changes automatically. `tab_variant` is
independent of the palette and accepts `default` (underline), `outline`, or
`pills`.

For custom styling, `theme` also accepts a dictionary of Dockview CSS
variables. `theme_overrides` can override either the Mantine preset or a
dictionary theme:

```python
ddv.Dockview(
    ...,
    theme_preset="mantine",
    tab_variant="outline",
    theme_overrides={
        "--dv-tabs-and-actions-container-height": "48px",
    },
)
```

There is no automatic `inheritMantineTheme` behavior. The preset is opt-in,
uses CSS inheritance rather than a DMC import, and keeps DMC as an optional
peer in the application rather than a package requirement.
