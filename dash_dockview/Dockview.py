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

- activePanel (string; optional):
    Active runtime panel ID.

- className (string; optional):
    Additional CSS class.

- layout (boolean | number | string | dict | list; optional):
    Serialized Dockview layout (Dockview's native `toJSON()` output).
    Updated when the user changes the arrangement; setting it restores
    that arrangement. `children` remain authoritative for which panels
    exist.

- panelClosed (dict; optional):
    Most recent runtime panel close.

    `panelClosed` is a dict with keys:

    - panelId (string; required)

    - sequence (number; required)

- panel_action (boolean | number | string | dict | list; optional):
    Open, close, or activate a declared panel.

- persisted_props (boolean | number | string | dict | list; optional):
    Props to persist.

- persistence (string | number | boolean; optional):
    Enable Dash persistence of the layout.

- persistence_type (a value equal to: None, 'local', 'session', 'memory'; optional):
    Where persisted props are stored.

- setProps (optional):
    Dash callback used to publish prop updates.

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


    def __init__(
        self,
        children: typing.Optional[ComponentType] = None,
        id: typing.Optional[typing.Union[str, dict]] = None,
        style: typing.Optional[typing.Any] = None,
        className: typing.Optional[typing.Union[str]] = None,
        layout: typing.Optional[typing.Any] = None,
        panel_action: typing.Optional[typing.Any] = None,
        activePanel: typing.Optional[typing.Union[str]] = None,
        panelClosed: typing.Optional[typing.Union["PanelClosed"]] = None,
        theme: typing.Optional[typing.Any] = None,
        theme_preset: typing.Optional[Literal[None, "mantine"]] = None,
        theme_overrides: typing.Optional[typing.Any] = None,
        tab_variant: typing.Optional[Literal[None, "default", "outline", "pills"]] = None,
        persistence: typing.Optional[typing.Union[str, NumberType, bool]] = None,
        persisted_props: typing.Optional[typing.Any] = None,
        persistence_type: typing.Optional[Literal[None, "local", "session", "memory"]] = None,
        **kwargs
    ):
        self._prop_names = ['children', 'id', 'activePanel', 'className', 'layout', 'panelClosed', 'panel_action', 'persisted_props', 'persistence', 'persistence_type', 'setProps', 'style', 'tab_variant', 'theme', 'theme_overrides', 'theme_preset']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['children', 'id', 'activePanel', 'className', 'layout', 'panelClosed', 'panel_action', 'persisted_props', 'persistence', 'persistence_type', 'setProps', 'style', 'tab_variant', 'theme', 'theme_overrides', 'theme_preset']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args if k != 'children'}

        super(Dockview, self).__init__(children=children, **args)

setattr(Dockview, "__init__", _explicitize_args(Dockview.__init__))
