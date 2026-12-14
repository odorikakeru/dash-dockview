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


class DockviewGroupHeader(Component):
    """A DockviewGroupHeader component.
Dash content rendered in one Dockview group header.

Keyword arguments:

- id (string; optional):
    Dash component ID used for React reconciliation.

- groupId (string; required):
    Dockview runtime group ID.

- left (a list of or a singular dash component, string or number; optional):
    Dash content rendered on the left side of the group header.

- prefix (a list of or a singular dash component, string or number; optional):
    Dash content rendered before the group tabs.

- right (a list of or a singular dash component, string or number; optional):
    Dash content rendered on the right side of the group header."""
    _children_props: typing.List[str] = ['prefix', 'left', 'right']
    _base_nodes = ['prefix', 'left', 'right', 'children']
    _namespace = 'dash_dockview'
    _type = 'DockviewGroupHeader'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        groupId: typing.Optional[str] = None,
        prefix: typing.Optional[ComponentType] = None,
        left: typing.Optional[ComponentType] = None,
        right: typing.Optional[ComponentType] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'groupId', 'left', 'prefix', 'right']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'groupId', 'left', 'prefix', 'right']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        for k in ['groupId']:
            if k not in args:
                raise TypeError(
                    'Required argument `' + k + '` was not specified.')

        super(DockviewGroupHeader, self).__init__(**args)

setattr(DockviewGroupHeader, "__init__", _explicitize_args(DockviewGroupHeader.__init__))
