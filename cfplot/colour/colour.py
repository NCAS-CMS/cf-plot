import logging
import subprocess
from typing import Any

import matplotlib
import matplotlib.pyplot as plot
import numpy as np

from .. import utility
from ..state import plotvars

logger = logging.getLogger(__name__)


def get_colour_scale_map() -> list[str]:
    """Return the active colour scale trimmed for extend settings."""
    cscale_ncols = len(plotvars.cs)
    if plotvars.levels_extend == "both":
        return plotvars.cs[1 : cscale_ncols - 1]
    if plotvars.levels_extend == "min":
        return plotvars.cs[1:]
    if plotvars.levels_extend == "max":
        return plotvars.cs[: cscale_ncols - 1]
    return plotvars.cs


def apply_colour_scale(
    scale: str | None = None,
    ncols: int | None = None,
    white: Any = None,
    below: int | None = None,
    above: int | None = None,
    reverse: bool = False,
    uniform: bool = False,
) -> None:
    """Apply a colour scale to shared plotting state."""
    if scale is None or scale == "":
        scale = "scale1"

    red, green, blue = utility.load_colour_scale_rgb(scale)

    if reverse:
        red = red[::-1]
        green = green[::-1]
        blue = blue[::-1]

    if ncols is not None:
        positions = np.linspace(0, np.size(red) - 1, num=ncols, endpoint=True)
        red, green, blue = utility.interpolate_colour_channels(
            red, green, blue, positions
        )

    if below is not None or above is not None:
        npoints = np.size(red) // 2

        x_below: np.ndarray | float | list[float] = []
        lower = npoints if below is None else below
        if below is not None and uniform:
            lower = max(above, below)
        if below == 1:
            x_below = 0
        if lower > 1:
            x_below = ((npoints - 1) / float(lower - 1)) * np.arange(lower)

        x_above: np.ndarray | float | list[float] = []
        upper = npoints if above is None else above
        if above is not None and uniform:
            upper = max(above, below)
        if above == 1:
            x_above = npoints * 2 - 1
        if upper > 1:
            x_above = ((npoints - 1) / float(upper - 1)) * np.arange(
                upper
            ) + npoints

        positions = np.append(x_below, x_above)
        red, green, blue = utility.interpolate_colour_channels(
            red, green, blue, positions
        )

        if uniform:
            midpoint = max(below, above)
            red = red[midpoint - below : midpoint + above]
            green = green[midpoint - below : midpoint + above]
            blue = blue[midpoint - below : midpoint + above]

    hexarr = [
        f"#{int(red[idx]):02x}{int(green[idx]):02x}{int(blue[idx]):02x}"
        for idx in np.arange(np.size(red))
    ]

    if white is not None:
        if np.size(white) == 1:
            hexarr[white] = "#ffffff"
        else:
            for col in white:
                hexarr[col] = "#ffffff"

    plotvars.cs = hexarr


def cscale(
    scale: str | None = None,
    ncols: int | None = None,
    white: Any = None,
    below: int | None = None,
    above: int | None = None,
    reverse: bool = False,
    uniform: bool = False,
) -> None:
    """Choose and manipulate colour maps in shared plotting state."""
    if scale is None:
        plotvars.cscale_flag = 0
        return

    plotvars.cs_user = scale
    plotvars.cscale_flag = 1

    vals = [ncols, white, below, above]
    if any(val is not None for val in vals):
        plotvars.cscale_flag = 2
    if reverse is not False or uniform is not False:
        plotvars.cscale_flag = 2

    apply_colour_scale(
        scale=scale,
        ncols=ncols,
        white=white,
        below=below,
        above=above,
        reverse=reverse,
        uniform=uniform,
    )


def _cscale_get_map():
    """
    | Return colour map for use in contour plots.
    | This is an internal routine and is not used by the user.
    |
    | This depends on the colour bar extensions.
    |
    :Returns:
         colour map
    |
    """
    return get_colour_scale_map()


def _process_color_scales():
    """
    | Process colour scales to generate images of them for the web
    | documentation and the rst code for inclusion in the
    | colour_scale.rst file.
    |
    |
    | No inputs
    | This is an internal routine and not used by the user
    |
    :Returns:
     None
    """

    # Define scale categories
    uniform = ["viridis", "magma", "inferno", "plasma", "parula", "gray"]

    ncl_large = [
        "amwg256",
        "BkBlAqGrYeOrReViWh200",
        "BlAqGrYeOrRe",
        "BlAqGrYeOrReVi200",
        "BlGrYeOrReVi200",
        "BlRe",
        "BlueRed",
        "BlueRedGray",
        "BlueWhiteOrangeRed",
        "BlueYellowRed",
        "BlWhRe",
        "cmp_b2r",
        "cmp_haxby",
        "detail",
        "extrema",
        "GrayWhiteGray",
        "GreenYellow",
        "helix",
        "helix1",
        "hotres",
        "matlab_hot",
        "matlab_hsv",
        "matlab_jet",
        "matlab_lines",
        "ncl_default",
        "ncview_default",
        "OceanLakeLandSnow",
        "rainbow",
        "rainbow_white_gray",
        "rainbow_white",
        "rainbow_gray",
        "tbr_240_300",
        "tbr_stdev_0_30",
        "tbr_var_0_500",
        "tbrAvg1",
        "tbrStd1",
        "tbrVar1",
        "thelix",
        "ViBlGrWhYeOrRe",
        "wh_bl_gr_ye_re",
        "WhBlGrYeRe",
        "WhBlReWh",
        "WhiteBlue",
        "WhiteBlueGreenYellowRed",
        "WhiteGreen",
        "WhiteYellowOrangeRed",
        "WhViBlGrYeOrRe",
        "WhViBlGrYeOrReWh",
        "wxpEnIR",
        "3gauss",
        "3saw",
        "BrBG",
    ]

    ncl_meteoswiss = [
        "hotcold_18lev",
        "hotcolr_19lev",
        "mch_default",
        "perc2_9lev",
        "percent_11lev",
        "precip2_15lev",
        "precip2_17lev",
        "precip3_16lev",
        "precip4_11lev",
        "precip4_diff_19lev",
        "precip_11lev",
        "precip_diff_12lev",
        "precip_diff_1lev",
        "rh_19lev",
        "spread_15lev",
    ]

    ncl_color_blindness = [
        "StepSeq25",
        "posneg_2",
        "posneg_1",
        "BlueDarkOrange18",
        "BlueDarkRed18",
        "GreenMagenta16",
        "BlueGreen14",
        "BrownBlue12",
        "Cat12",
    ]

    ncl_small = [
        "amwg",
        "amwg_blueyellowred",
        "BlueDarkRed18",
        "BlueDarkOrange18",
        "BlueGreen14",
        "BrownBlue12",
        "Cat12",
        "cmp_flux",
        "cosam12",
        "cosam",
        "GHRSST_anomaly",
        "GreenMagenta16",
        "hotcold_18lev",
        "hotcolr_19lev",
        "mch_default",
        "nrl_sirkes",
        "nrl_sirkes_nowhite",
        "perc2_9lev",
        "percent_11lev",
        "posneg_2",
        "prcp_1",
        "prcp_2",
        "prcp_3",
        "precip_11lev",
        "precip_diff_12lev",
        "precip_diff_1lev",
        "precip2_15lev",
        "precip2_17lev",
        "precip3_16lev",
        "precip4_11lev",
        "precip4_diff_19lev",
        "radar",
        "radar_1",
        "rh_19lev",
        "seaice_1",
        "seaice_2",
        "so4_21",
        "spread_15lev",
        "StepSeq25",
        "sunshine_9lev",
        "sunshine_diff_12lev",
        "temp_19lev",
        "temp_diff_18lev",
        "temp_diff_1lev",
        "topo_15lev",
        "wgne15",
        "wind_17lev",
    ]

    orography = [
        "os250kmetres",
        "wiki_1_0_2",
        "wiki_1_0_3",
        "wiki_2_0",
        "wiki_2_0_reduced",
        "arctic",
    ]

    idl_guide = []
    for i in np.arange(1, 45):
        idl_guide.append("scale" + str(i))

    # TODO SLB improve string formatting below and consolidate
    for category in [
        "uniform",
        "ncl_meteoswiss",
        "ncl_small",
        "ncl_large",
        "ncl_color_blindness",
        "orography",
        "idl_guide",
    ]:
        if category == "uniform":
            scales = uniform
            div = "================== ====="
            chars = 10
            title = (
                "Perceptually uniform colour maps for use with continuous "
                "data"
            )
            logger.info(title)
            logger.info("----------------------------------------------")
            logger.info("")
            logger.info(div)
            logger.info("Name               Scale")
            logger.info(div)

        if category == "ncl_meteoswiss":
            scales = ncl_meteoswiss
            div = "================== ====="
            chars = 19
            logger.info("NCAR Command Language - MeteoSwiss colour maps")
            logger.info("----------------------------------------------")
            logger.info("")
            logger.info(div)
            logger.info("Name               Scale")
            logger.info(div)
        if category == "ncl_small":
            scales = ncl_small
            div = "=================== ====="
            chars = 20
            logger.info(
                "NCAR Command Language - small color maps (<50 colours)"
            )
            logger.info(
                "------------------------------------------------------"
            )
            logger.info("")
            logger.info(div)
            logger.info("Name                Scale")
            logger.info(div)
        if category == "ncl_large":
            scales = ncl_large
            div = "======================= ====="
            chars = 24
            logger.info(
                "NCAR Command Language - large colour maps (>50 colours)"
            )
            logger.info(
                "-------------------------------------------------------"
            )
            logger.info("")
            logger.info(div)
            logger.info("Name                    Scale")
            logger.info(div)
        if category == "ncl_color_blindness":
            scales = ncl_color_blindness
            div = "================ ====="
            chars = 17
            title = (
                "NCAR Command Language - Enhanced to help with colour "
                "blindness"
            )
            logger.info(title)
            title = (
                "-----------------------------------------------------"
                "---------"
            )
            logger.info(title)
            logger.info("")
            logger.info(div)
            logger.info("Name             Scale")
            logger.info(div)
            chars = 17
        if category == "orography":
            scales = orography
            div = "================ ====="
            chars = 17
            logger.info("Orography/bathymetry colour scales")
            logger.info("----------------------------------")
            logger.info("")
            logger.info(div)
            logger.info("Name             Scale")
            logger.info(div)
            chars = 17
        if category == "idl_guide":
            scales = idl_guide
            div = "======= ====="
            chars = 8
            logger.info("IDL guide scales")
            logger.info("----------------")
            logger.info("")
            logger.info(div)
            logger.info("Name    Scale")
            logger.info(div)
            chars = 8

        for scale in scales:
            # Make image of scale
            fig = plot.figure(figsize=(8, 0.5))
            ax1 = fig.add_axes([0.05, 0.1, 0.9, 0.2])
            cscale(scale)
            cmap = matplotlib.colors.ListedColormap(plotvars.cs)
            cb1 = matplotlib.colorbar.ColorbarBase(
                ax1, cmap=cmap, orientation="horizontal", ticks=None
            )
            cb1.set_ticks([0.0, 1.0])
            cb1.set_ticklabels(["", ""])
            # TODO SLB, update path below to non-specific one
            file = (
                "/home/andy/cf-docs/cfplot_sphinx/images/"
                f"colour_scales/{scale}.png"
            )
            plot.savefig(file)
            plot.close()

            # Use convert to trim the png file to remove white space
            subprocess.call(["convert", "-trim", file, file])

            name_pad = scale
            while len(name_pad) < chars:
                name_pad = name_pad + " "
            fn = f"{name_pad}.. image:: images/colour_scales/{scale}.png"
            logger.info(fn)

        logger.info(div)
        logger.info("")
        logger.info("")
