from .colour import cscale
from .contour import levs
from .layout_runtime import gset
from .map_runtime import mapset
from .state import _reset_runtime_state, setvars


# Global reset function, needs to go here but could create new module for it
def reset():
    """Reset plotting state to the default configuration."""
    gset()
    cscale()
    levs()
    mapset()
    setvars()
    _reset_runtime_state()
