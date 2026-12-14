# AUTO GENERATED FILE - DO NOT EDIT

import typing  # noqa: F401
from typing_extensions import TypedDict, NotRequired, Literal # noqa: F401
from dash.development.base_component import Component, _explicitize_args
try:
    from dash.types import NumberType  # noqa: F401
except ImportError:
    # Backwards compatibility for dash<=4.1.0
    if typing.TYPE_CHECKING:
        raise
    NumberType = typing.Union[  # noqa: F401
        typing.SupportsFloat, typing.SupportsInt, typing.SupportsComplex
    ]

ComponentSingleType = typing.Union[str, int, float, Component, None]
ComponentType = typing.Union[
    ComponentSingleType,
    typing.Sequence[ComponentSingleType],
]


class Dockview(Component):
    """A Dockview component.
A workspace containing DockviewPanel components.

Keyword arguments:

- children (a list of or a singular dash component, string or number; optional):
    DockviewPanel components.

- id (string; optional):
    Dash component ID.

- activeGroup (string; optional):
    Active runtime group ID.

- activePanel (string; optional):
    Active runtime panel ID.

- className (string; optional):
    Additional CSS class.

- closeEmptyGroups (boolean; optional):
    Remove groups after their last panel closes.

- defaultHeaderPosition (a value equal to: None, 'top', 'bottom', 'left', 'right'; optional):
    Default position of group tab headers.

- disableDnd (boolean; optional):
    Disable all drag-and-drop interactions.

- disableFloatingGroups (boolean; optional):
    Disable floating groups.

- disableGroupCreation (boolean; optional):
    Prevent drag-and-drop operations that split a panel into a new
    group.

- floatingGroupBounds (dict; optional):
    Bounds applied while moving or resizing floating groups.

    `floatingGroupBounds` is a dict with keys:

    - minimumHeightWithinViewport (number; optional)

    - minimumWidthWithinViewport (number; optional)

- floatingGroupDragHandle (a value equal to: None, 'titlebar', 'tabbar'; optional):
    Handle used to drag floating groups.

- groupActionResult (boolean | number | string | dict | list; optional):
    Result of the most recent programmatic group action.

- group_action (boolean | number | string | dict | list; optional):
    Programmatically add, remove, move, or lock a group.

- groups (boolean | number | string | dict | list; optional):
    Snapshot of all runtime groups and their current panel membership.

- layout (boolean | number | string | dict | list; optional):
    Serialized Dockview layout (Dockview's native `toJSON()` output).
    Updated when the user changes the arrangement; setting it restores
    that arrangement. `children` remain authoritative for which panels
    exist.

- locked (boolean; optional):
    Lock panel and group movement.

- noPanelsOverlay (a value equal to: None, 'emptyGroup', 'watermark'; optional):
    Empty workspace treatment.

- panelActionResult (dict; optional):
    Result of the most recent programmatic panel action.

    `panelActionResult` is a dict with keys:

    - action (a value equal to: 'open', 'move', 'dock', 'float', 'close', 'activate', 'maximize', 'restore'; required)

    - panelId (string; required)

    - status (a value equal to: 'success', 'ignored', 'error'; required)

    - sequence (number; required)

    - requestId (string | number; optional)

    - message (string; optional)

- panelClosed (dict; optional):
    Most recent runtime panel close.

    `panelClosed` is a dict with keys:

    - panelId (string; required)

    - sequence (number; required)

- panelEvent (dict; optional):
    Most recent semantic panel lifecycle or movement event.

    `panelEvent` is a dict with keys:

    - kind (a value equal to: 'open', 'move', 'dock', 'float', 'close', 'activate', 'maximize', 'restore'; required)

    - panelId (string; required)

    - origin (a value equal to: 'user', 'api'; required)

    - sequence (number; required)

    - requestId (string | number; optional)

- panel_action (boolean | number | string | dict | list; optional):
    Programmatically open, close, move, float, dock, maximize,
    restore, or activate a panel.

- panels (boolean | number | string | dict | list; optional):
    State for every declared panel, including runtime-closed panels.

- persisted_props (boolean | number | string | dict | list; optional):
    Props to persist.

- persistence (string | number | boolean; optional):
    Enable Dash persistence of the layout.

- persistence_type (a value equal to: None, 'local', 'session', 'memory'; optional):
    Where persisted props are stored.

- setProps (boolean | number | string | dict | list; optional):
    Dash callback used to publish prop updates.

- singleTabMode (a value equal to: None, 'fullwidth', 'default'; optional):
    Width behavior of the tab in single-tab groups.

- tabControlEvent (dict; optional):
    Most recent custom tab-control selection.

    `tabControlEvent` is a dict with keys:

    - panelId (string; required)

    - itemId (string; required)

    - sequence (number; required)

- tabControls (dict; optional):
    Initial tab menu configuration.

    `tabControls` is a boolean | dict with keys:

    - menuLabel (string; optional)

    - items (boolean | number | string | dict | list; optional)

- tab_variant (a value equal to: None, 'default', 'outline', 'pills'; optional):
    Visual treatment for panel tabs.

- theme (boolean | number | string | dict | list; optional):
    CSS variables applied to the workspace.

- theme_overrides (boolean | number | string | dict | list; optional):
    CSS variables that override the selected built-in or custom theme.

- theme_preset (a value equal to: None, 'mantine'; optional):
    Optional built-in theme adapter."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_dockview'
    _type = 'Dockview'
    PanelClosed = TypedDict(
        "PanelClosed",
            {
            "panelId": str,
            "sequence": NumberType
        }
    )

    PanelEvent = TypedDict(
        "PanelEvent",
            {
            "kind": Literal["open", "move", "dock", "float", "close", "activate", "maximize", "restore"],
            "panelId": str,
            "origin": Literal["user", "api"],
            "sequence": NumberType,
            "requestId": NotRequired[typing.Union[str, NumberType]]
        }
    )

    PanelActionResult = TypedDict(
        "PanelActionResult",
            {
            "action": Literal["open", "move", "dock", "float", "close", "activate", "maximize", "restore"],
            "panelId": str,
            "status": Literal["success", "ignored", "error"],
            "sequence": NumberType,
            "requestId": NotRequired[typing.Union[str, NumberType]],
            "message": NotRequired[typing.Union[str]]
        }
    )

    TabControlEvent = TypedDict(
        "TabControlEvent",
            {
            "panelId": str,
            "itemId": str,
            "sequence": NumberType
        }
    )

    FloatingGroupBounds = TypedDict(
        "FloatingGroupBounds",
            {
            "minimumHeightWithinViewport": NotRequired[typing.Union[NumberType]],
            "minimumWidthWithinViewport": NotRequired[typing.Union[NumberType]]
        }
    )

    TabControls = TypedDict(
        "TabControls",
            {
            "menuLabel": NotRequired[typing.Union[str]],
            "items": NotRequired[typing.Any]
        }
    )


    def __init__(
        self,
        children: typing.Optional[ComponentType] = None,
        id: typing.Optional[typing.Union[str, dict]] = None,
        style: typing.Optional[typing.Any] = None,
        className: typing.Optional[typing.Union[str]] = None,
        layout: typing.Optional[typing.Any] = None,
        panels: typing.Optional[typing.Any] = None,
        groups: typing.Optional[typing.Any] = None,
        panel_action: typing.Optional[typing.Any] = None,
        group_action: typing.Optional[typing.Any] = None,
        activePanel: typing.Optional[typing.Union[str]] = None,
        activeGroup: typing.Optional[typing.Union[str]] = None,
        panelClosed: typing.Optional[typing.Union["PanelClosed"]] = None,
        panelEvent: typing.Optional[typing.Union["PanelEvent"]] = None,
        panelActionResult: typing.Optional[typing.Union["PanelActionResult"]] = None,
        groupActionResult: typing.Optional[typing.Any] = None,
        tabControlEvent: typing.Optional[typing.Union["TabControlEvent"]] = None,
        locked: typing.Optional[typing.Union[bool]] = None,
        disableDnd: typing.Optional[typing.Union[bool]] = None,
        disableGroupCreation: typing.Optional[typing.Union[bool]] = None,
        defaultHeaderPosition: typing.Optional[Literal[None, "top", "bottom", "left", "right"]] = None,
        singleTabMode: typing.Optional[Literal[None, "fullwidth", "default"]] = None,
        disableFloatingGroups: typing.Optional[typing.Union[bool]] = None,
        floatingGroupBounds: typing.Optional[typing.Union[Literal["boundedWithinViewport"], "FloatingGroupBounds"]] = None,
        floatingGroupDragHandle: typing.Optional[Literal[None, "titlebar", "tabbar"]] = None,
        closeEmptyGroups: typing.Optional[typing.Union[bool]] = None,
        noPanelsOverlay: typing.Optional[Literal[None, "emptyGroup", "watermark"]] = None,
        theme: typing.Optional[typing.Any] = None,
        theme_preset: typing.Optional[Literal[None, "mantine"]] = None,
        theme_overrides: typing.Optional[typing.Any] = None,
        tab_variant: typing.Optional[Literal[None, "default", "outline", "pills"]] = None,
        tabControls: typing.Optional[typing.Union[bool, "TabControls"]] = None,
        persistence: typing.Optional[typing.Union[str, NumberType, bool]] = None,
        persisted_props: typing.Optional[typing.Any] = None,
        persistence_type: typing.Optional[Literal[None, "local", "session", "memory"]] = None,
        **kwargs
    ):
        self._prop_names = ['children', 'id', 'activeGroup', 'activePanel', 'className', 'closeEmptyGroups', 'defaultHeaderPosition', 'disableDnd', 'disableFloatingGroups', 'disableGroupCreation', 'floatingGroupBounds', 'floatingGroupDragHandle', 'groupActionResult', 'group_action', 'groups', 'layout', 'locked', 'noPanelsOverlay', 'panelActionResult', 'panelClosed', 'panelEvent', 'panel_action', 'panels', 'persisted_props', 'persistence', 'persistence_type', 'setProps', 'singleTabMode', 'style', 'tabControlEvent', 'tabControls', 'tab_variant', 'theme', 'theme_overrides', 'theme_preset']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['children', 'id', 'activeGroup', 'activePanel', 'className', 'closeEmptyGroups', 'defaultHeaderPosition', 'disableDnd', 'disableFloatingGroups', 'disableGroupCreation', 'floatingGroupBounds', 'floatingGroupDragHandle', 'groupActionResult', 'group_action', 'groups', 'layout', 'locked', 'noPanelsOverlay', 'panelActionResult', 'panelClosed', 'panelEvent', 'panel_action', 'panels', 'persisted_props', 'persistence', 'persistence_type', 'setProps', 'singleTabMode', 'style', 'tabControlEvent', 'tabControls', 'tab_variant', 'theme', 'theme_overrides', 'theme_preset']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args if k != 'children'}

        super(Dockview, self).__init__(children=children, **args)

setattr(Dockview, "__init__", _explicitize_args(Dockview.__init__))
