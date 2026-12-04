from ._imports_ import *  # noqa: F403
from ._imports_ import __all__

__version__ = "0.1.0"

_js_dist = [
    {
        "relative_package_path": "dash_dockview.min.js",
        "namespace": "dash_dockview",
    },
    {
        "relative_package_path": "proptypes.js",
        "dev_only": True,
        "namespace": "dash_dockview",
    },
]
