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

- title (string; required):
    Text displayed on the panel tab."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_dockview'
    _type = 'DockviewPanel'


    def __init__(
        self,
        children: typing.Optional[ComponentType] = None,
        id: typing.Optional[typing.Union[str, dict]] = None,
        title: typing.Optional[str] = None,
        **kwargs
    ):
        self._prop_names = ['children', 'id', 'title']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['children', 'id', 'title']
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
