import logging

import cartopy.crs as ccrs
import cf
import numpy as np

from . import utility
from .state import plotvars
from .validate import _check_data

logger = logging.getLogger(__name__)


def stipple(
    f=None,
    x=None,
    y=None,
    min=None,
    max=None,
    size=80,
    color="k",
    pts=50,
    marker=".",
    edgecolors="k",
    alpha=1.0,
    ylog=False,
    zorder=1,
):
    """Create a stipple plot to mark areas of interest.

    Parameter breakdown (see below for full detail). The following parameters:
        - specify the input data:
            - ``f``, ``x``, ``y``
        - set stippling thresholds:
            - ``min``, ``max``
        - set stippling size and spacing:
            - ``pts``, ``size``
        - configure the general plot style:
            - ``color``, ``marker``, ``edgecolors``, ``alpha``,
              ``zorder``, ``ylog``

    Args:
        f: CF Field or field to plot.
        x: x-coordinates of the field points.
        y: y-coordinates of the field points.

        min: Minimum threshold for stippling.
        max: Maximum threshold for stippling.

        pts: Number of points in the x-direction. Defaults to ``50``.
        size: Default size for stipple markers. Defaults to ``80``.

        color: Default colour for stipple markers. Defaults to ``'k'``.
        marker: Marker style for stipple points. Defaults to ``'.'``.
        edgecolors: Outline colour. Defaults to ``'k'``.
        alpha: Transparency setting. Defaults to ``1.0`` (fully opaque).
        zorder: Plotting order. Defaults to ``2``.
        ylog: If ``True``, produce a stipple plot with a logarithmic
            pressure axis.

    Returns:
        None.
    """

    if plotvars.plot_type not in [1, 2, 3]:
        errstr = (
            "Cannot make stipple plot: only X-Y, X-Z and Y-Z "
            "stippling supported at present. (If you would like "
            "further stippling support please raise a feature request "
            "via the cf-plot Issue Tracker at: "
            "https://github.com/NCAS-CMS/cf-plot/issues.)"
        )
        raise ValueError(errstr)

    # Extract required data for contouring
    # If a cf-python field
    if isinstance(f, cf.Field):
        colorbar_title = ""
        (
            field,
            xpts,
            ypts,
            ptype,
            colorbar_title,
            xlabel,
            ylabel,
            xpole,
            ypole,
        ) = utility.cf_data_assign(f, colorbar_title, proj=plotvars.proj)
    elif isinstance(f, cf.FieldList):
        raise TypeError(
            "Stipple: cannot plot a field list. Extract a single "
            "field from it to plot (or try aggregating fields together "
            "using cf.aggregate if they are expected to be aggregatable)."
        )
    else:
        field = f  # field data passed in as f
        _check_data(field, x, y)
        xpts = x
        ypts = y

    if plotvars.plot_type == 1:
        # Cylindrical projection
        # Add cyclic information if missing.
        lonrange = np.nanmax(xpts) - np.nanmin(xpts)
        if lonrange < 360:
            # field, xpts = cartopy_util.add_cyclic_point(field, xpts)
            field, xpts = utility.add_cyclic(field, xpts)

        # if plotvars.proj == 'cyl':
        if plotvars.proj in ["cyl", "robin", "merc", "ortho", "moll"]:
            # Calculate interpolation points
            xnew, ynew = utility.stipple_points(
                xmin=np.nanmin(xpts),
                xmax=np.nanmax(xpts),
                ymin=np.nanmin(ypts),
                ymax=np.nanmax(ypts),
                pts=pts,
                stype=2,
            )

            # Calculate points in map space
            xnew_map = xnew
            ynew_map = ynew

        if plotvars.proj == "npstere" or plotvars.proj == "spstere":
            # Calculate interpolation points
            xnew, ynew, xnew_map, ynew_map = utility.polar_regular_grid(
                pts=pts,
                proj=plotvars.proj,
                boundinglat=plotvars.boundinglat,
                lon_0=plotvars.lon_0,
            )
            # Convert longitudes to be 0 to 360
            # negative longitudes are incorrectly regridded in polar
            # stereographic projection
            xnew = np.mod(xnew + 360.0, 360.0)

    if plotvars.plot_type >= 2 and plotvars.plot_type <= 3:

        # Flip data if a lat-height plot and lats start at the north pole
        if plotvars.plot_type == 2:
            if xpts[0] > xpts[-1]:
                xpts = xpts[::-1]
                field = np.fliplr(field)

        # Calculate interpolation points
        ymin = np.nanmin(ypts)
        ymax = np.nanmax(ypts)
        if ylog:
            ymin = np.log10(ymin)
            ymax = np.log10(ymax)

        xnew, ynew = utility.stipple_points(
            xmin=np.nanmin(xpts),
            xmax=np.nanmax(xpts),
            ymin=ymin,
            ymax=ymax,
            pts=pts,
            stype=2,
        )

        if ylog:
            ynew = 10**ynew

    # Get values at the new points
    vals = utility.regrid(f=field, x=xpts, y=ypts, xnew=xnew, ynew=ynew)

    # Work out which of the points are valid
    valid_points = np.array([], dtype="int64")
    for i in np.arange(np.size(vals)):
        if vals[i] >= min and vals[i] <= max:
            valid_points = np.append(valid_points, i)

    if plotvars.plot_type == 1:
        proj = ccrs.PlateCarree()

        if np.size(valid_points) > 0:
            plotvars.mymap.scatter(
                xnew[valid_points],
                ynew[valid_points],
                s=size,
                c=color,
                marker=marker,
                edgecolors=edgecolors,
                alpha=alpha,
                transform=proj,
                zorder=zorder,
            )

    if plotvars.plot_type >= 2 and plotvars.plot_type <= 3:
        plotvars.plot.scatter(
            xnew[valid_points],
            ynew[valid_points],
            s=size,
            c=color,
            marker=marker,
            edgecolors=edgecolors,
            alpha=alpha,
            zorder=zorder,
        )
