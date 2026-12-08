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


class DockviewPanel(Component):
    """A DockviewPanel component.
A logical panel in a Dockview workspace.

Keyword arguments:

- children (a list of or a singular dash component, string or number; optional):
    Arbitrary Dash children.

- id (string; required):
    Unique Dockview panel ID, independent of IDs inside the panel.

- contentClassName (string; optional):
    Optional CSS class for the stable panel content host.

- contentId (string; optional):
    Optional DOM ID for the stable panel content host.

- contentStyle (boolean | number | string | dict | list; optional):
    Optional CSS styles for the stable panel content host.

- floating (dict; optional):
    Open this panel in a floating group, optionally at a specific
    position and size.

    `floating` is a boolean | dict with keys:

    - x (number; optional)

    - y (number; optional)

    - width (number; optional)

    - height (number; optional)

    - position (dict; optional)

        `position` is a dict with keys:

        - top (number; required)

        - left (number; required)

    - dragHandle (a value equal to: None, 'titlebar', 'tabbar'; optional)

- inactive (boolean; optional):
    Add the panel without making it active.

- initialHeight (number; optional):
    Preferred initial panel height.

- initialPosition (boolean | number | string | dict | list; optional):
    Initial placement, relative to another panel.

- initialWidth (number; optional):
    Preferred initial panel width.

- maximumHeight (number; optional):
    Maximum allowed panel height.

- maximumWidth (number; optional):
    Maximum allowed panel width.

- minimumHeight (number; optional):
    Minimum allowed panel height.

- minimumWidth (number; optional):
    Minimum allowed panel width.

- panelId (string; optional):
    Dockview runtime panel ID. Required when `id` is a
    pattern-matching object.

- panelState (boolean | number | string | dict | list; optional):
    Current state of this declared panel.

- setProps (optional):
    Dash callback used to publish panel state.

- tabControls (dict; optional):
    Initial tab menu configuration.

    `tabControls` is a boolean | dict with keys:

    - menuLabel (string; optional)

    - items (boolean | number | string | dict | list; optional)

- title (string; required):
    Text displayed on the panel tab."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_dockview'
    _type = 'DockviewPanel'
    FloatingPosition = TypedDict(
        "FloatingPosition",
            {
            "top": NumberType,
            "left": NumberType
        }
    )

    Floating = TypedDict(
        "Floating",
            {
            "x": NotRequired[typing.Union[NumberType]],
            "y": NotRequired[typing.Union[NumberType]],
            "width": NotRequired[typing.Union[NumberType]],
            "height": NotRequired[typing.Union[NumberType]],
            "position": NotRequired[typing.Union["FloatingPosition"]],
            "dragHandle": NotRequired[Literal[None, "titlebar", "tabbar"]]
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
        panelId: typing.Optional[typing.Union[str]] = None,
        title: typing.Optional[str] = None,
        initialPosition: typing.Optional[typing.Any] = None,
        floating: typing.Optional[typing.Union[bool, "Floating"]] = None,
        inactive: typing.Optional[typing.Union[bool]] = None,
        initialWidth: typing.Optional[typing.Union[NumberType]] = None,
        initialHeight: typing.Optional[typing.Union[NumberType]] = None,
        minimumWidth: typing.Optional[typing.Union[NumberType]] = None,
        minimumHeight: typing.Optional[typing.Union[NumberType]] = None,
        maximumWidth: typing.Optional[typing.Union[NumberType]] = None,
        maximumHeight: typing.Optional[typing.Union[NumberType]] = None,
        contentId: typing.Optional[typing.Union[str]] = None,
        contentClassName: typing.Optional[typing.Union[str]] = None,
        contentStyle: typing.Optional[typing.Any] = None,
        tabControls: typing.Optional[typing.Union[bool, "TabControls"]] = None,
        panelState: typing.Optional[typing.Any] = None,
        **kwargs
    ):
        self._prop_names = ['children', 'id', 'contentClassName', 'contentId', 'contentStyle', 'floating', 'inactive', 'initialHeight', 'initialPosition', 'initialWidth', 'maximumHeight', 'maximumWidth', 'minimumHeight', 'minimumWidth', 'panelId', 'panelState', 'setProps', 'tabControls', 'title']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['children', 'id', 'contentClassName', 'contentId', 'contentStyle', 'floating', 'inactive', 'initialHeight', 'initialPosition', 'initialWidth', 'maximumHeight', 'maximumWidth', 'minimumHeight', 'minimumWidth', 'panelId', 'panelState', 'setProps', 'tabControls', 'title']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args if k != 'children'}

        for k in ['id', 'title']:
            if k not in args:
                raise TypeError(
                    'Required argument `' + k + '` was not specified.')

        super(DockviewPanel, self).__init__(children=children, **args)

setattr(DockviewPanel, "__init__", _explicitize_args(DockviewPanel.__init__))
