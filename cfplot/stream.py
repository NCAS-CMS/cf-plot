import logging
from copy import deepcopy

import cartopy.crs as ccrs
import cf
import matplotlib.colors
import numpy as np

from . import utility
from .colour import get_colour_scale_map
from .layout_runtime import ensure_runtime_session, finalize_runtime_session
from .map_runtime import (
    _apply_current_map_title,
    _apply_map_axes_with_toggles,
    _apply_map_features,
    _ensure_map_axes,
    mapset,
)
from .state import plotvars
from .validate import _check_data

logger = logging.getLogger(__name__)


def _configured_cmap() -> matplotlib.colors.ListedColormap:
    """Return the colormap for the configured colour scale.

    Builds the same colormap the colour bar uses, from the scale set
    with ``cscale``, including the under/over extremes for the current
    levels extension setting.
    """
    cmap = matplotlib.colors.ListedColormap(get_colour_scale_map())

    extremes = {}
    if plotvars.levels_extend in ("min", "both"):
        extremes["under"] = plotvars.cs[0]
    if plotvars.levels_extend in ("max", "both"):
        extremes["over"] = plotvars.cs[-1]
    if extremes:
        cmap = cmap.with_extremes(**extremes)

    return cmap


def stream(
    u=None,
    v=None,
    x=None,
    y=None,
    density=None,
    linewidth=None,
    color=None,
    arrowsize=None,
    arrowstyle=None,
    minlength=None,
    maxlength=None,
    axes=True,
    xaxis=True,
    yaxis=True,
    xticks=None,
    xticklabels=None,
    yticks=None,
    yticklabels=None,
    xlabel=None,
    ylabel=None,
    title=None,
    zorder=None,
):
    """Create a stream plot to show flow and gradients.

    Parameter breakdown  (see below for full detail). The following parameters:
        - specify the vector field and grid coordinates:
            - ``u``, ``v``, ``x``, ``y``
        - control streamline density and length:
            - ``density``, ``minlength``, ``maxlength``
        - configure arrow appearance:
            - ``arrowsize``, ``arrowstyle``
        - configure axis visibility:
            - ``axes``, ``xaxis``, ``yaxis``
        - configure axis ticks and labels:
            - ``xticks``, ``xticklabels``, ``yticks``, ``yticklabels``,
              ``xlabel``, ``ylabel``
        - configure general plot style properties:
            - ``linewidth``, ``color``, ``title``, ``zorder``

    Args:
        u: Horizontal component of the vector field.
        v: Vertical component of the vector field.
        x: x-coordinates of the grid points.
        y: y-coordinates of the grid points.

        density: Streamline density. Controls the spacing of streamlines.
        minlength: Minimum length of a streamline.
        maxlength: Maximum length of a streamline.

        arrowsize: Size of the arrows indicating flow direction.
        arrowstyle: Style of the arrows indicating flow direction.

        axes: If ``True``, display the x- and y-axes.
        xaxis: If ``True``, display the x-axis.
        yaxis: If ``True``, display the y-axis.

        xticks: x-axis tick positions.
        xticklabels: x-axis tick labels.
        yticks: y-axis tick positions.
        yticklabels: y-axis tick labels.
        xlabel: x-axis label.
        ylabel: y-axis label.

        linewidth: Width of the streamlines.
        color: Colour or array of values used to colour the streamlines.
        title: Plot title.
        zorder: Plotting order. Defaults to ``None``.

    Returns:
        None.
    """
    del zorder

    colorbar_title = ""
    if title is None:
        title = ""

    title_fontsize = plotvars.title_fontsize
    if title_fontsize is None:
        title_fontsize = 15

    resolution_orig = plotvars.resolution
    rotated_vect = False

    user_xlabel = xlabel
    user_ylabel = ylabel

    plotargs = {}
    if density is not None:
        plotargs["density"] = density
    if linewidth is not None:
        plotargs["linewidth"] = linewidth
    if color is not None:
        plotargs["color"] = color
        if not isinstance(color, str):
            # Colour values through the configured colour scale so
            # the streamlines match the colour bar, rather than
            # falling back to the matplotlib default colormap.
            plotargs["cmap"] = _configured_cmap()
    if arrowsize is not None:
        plotargs["arrowsize"] = arrowsize
    if arrowstyle is not None:
        plotargs["arrowstyle"] = arrowstyle
    if minlength is not None:
        plotargs["minlength"] = minlength
    if maxlength is not None:
        plotargs["maxlength"] = maxlength

    if isinstance(u, cf.Field):
        ndims = np.squeeze(u.data).ndim
        if ndims != 2:
            errstr = (
                "Stream: a two-dimensional u (eastward/zonal component) "
                f"field is required to make streamlines. Got: '{ndims}' "
            )
            if ndims == 1:
                errstr += "dimension."
            else:
                errstr += "dimensions."
            raise TypeError(errstr)

        (
            u_data,
            u_x,
            u_y,
            ptype,
            colorbar_title,
            xlabel,
            ylabel,
            xpole,
            ypole,
        ) = utility.cf_data_assign(
            u,
            colorbar_title,
            proj=("rotated" if rotated_vect else plotvars.proj),
        )
        del xpole, ypole
    elif isinstance(u, cf.FieldList):
        raise TypeError(
            "Stream: cannot plot a field list (for 'u'). Extract a single "
            "field from it to plot (or try aggregating fields together "
            "using cf.aggregate if they are expected to be aggregatable)."
        )
    else:
        _check_data(u, x, y)
        u_data = deepcopy(u)
        u_x = deepcopy(x)
        u_y = deepcopy(y)
        xlabel = ""
        ylabel = ""

    if isinstance(v, cf.Field):
        ndims = np.squeeze(v.data).ndim
        if ndims != 2:
            errstr = (
                "Stream: a two-dimensional v (northward/meridional component) "
                f"field is required to make streamlines. Got: '{ndims}' "
            )
            if ndims == 1:
                errstr += "dimension."
            else:
                errstr += "dimensions."
            raise TypeError(errstr)

        (
            v_data,
            v_x,
            v_y,
            ptype,
            colorbar_title,
            xlabel,
            ylabel,
            xpole,
            ypole,
        ) = utility.cf_data_assign(
            v,
            colorbar_title,
            proj=("rotated" if rotated_vect else plotvars.proj),
        )
        del v_x, v_y, xpole, ypole
    elif isinstance(v, cf.FieldList):
        raise TypeError(
            "Stream: cannot plot a field list (for 'v'). Extract a single "
            "field from it to plot (or try aggregating fields together "
            "using cf.aggregate if they are expected to be aggregatable)."
        )
    else:
        _check_data(v, x, y)
        v_data = deepcopy(v)
        xlabel = ""
        ylabel = ""

    if user_xlabel is not None:
        xlabel = user_xlabel
    if user_ylabel is not None:
        ylabel = user_ylabel

    if xlabel == "" and plotvars.xlabel is not None:
        xlabel = plotvars.xlabel
    if ylabel == "" and plotvars.ylabel is not None:
        ylabel = plotvars.ylabel
    if xticks is None and plotvars.xticks is not None:
        xticks = plotvars.xticks
        if plotvars.xticklabels is not None:
            xticklabels = plotvars.xticklabels
        else:
            xticklabels = list(map(str, xticks))
    if yticks is None and plotvars.yticks is not None:
        yticks = plotvars.yticks
        if plotvars.yticklabels is not None:
            yticklabels = plotvars.yticklabels
        else:
            yticklabels = list(map(str, yticks))

    auto_session = ensure_runtime_session(pos=1)

    if ptype is not None:
        plotvars.plot_type = ptype

    lonrange = np.nanmax(u_x) - np.nanmin(u_x)
    latrange = np.nanmax(u_y) - np.nanmin(u_y)

    if plotvars.plot_type == 1:
        if (lonrange > 350 and latrange > 170) or plotvars.user_mapset == 1:
            _ensure_map_axes()
        else:
            mapset(
                lonmin=np.nanmin(u_x),
                lonmax=np.nanmax(u_x),
                latmin=np.nanmin(u_y),
                latmax=np.nanmax(u_y),
                user_mapset=0,
                resolution=resolution_orig,
            )
            _ensure_map_axes()

        mymap = plotvars.mymap

        mymap.streamplot(
            u_x,
            u_y,
            u_data,
            v_data,
            transform=ccrs.PlateCarree(),
            **plotargs,
        )

        _apply_map_axes_with_toggles(
            axes=axes,
            xaxis=xaxis,
            yaxis=yaxis,
            xticks=xticks,
            xticklabels=xticklabels,
            yticks=yticks,
            yticklabels=yticklabels,
            user_xlabel=user_xlabel,
            user_ylabel=user_ylabel,
        )

        _apply_map_features(
            mymap=mymap,
            continent_color=plotvars.continent_color,
            continent_thickness=plotvars.continent_thickness,
            continent_linestyle=plotvars.continent_linestyle,
        )

        if title is not None:
            _apply_current_map_title(title)

    finalize_runtime_session(
        auto_session=auto_session,
        reset_limits=True,
        reset_colour_scale=True,
        view=True,
    )

    if plotvars.user_mapset == 0:
        mapset()
        mapset(resolution=resolution_orig)
