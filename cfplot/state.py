"""Shared plotting state for cf-plot."""

from __future__ import annotations

import logging
import os
import shutil
import sys
from dataclasses import MISSING, dataclass, field
from dataclasses import fields as dc_fields
from typing import Any, ClassVar

import cartopy
import matplotlib
import matplotlib.pyplot as pyplot

from .colour.colourmaps import cscale1

logger = logging.getLogger(__name__)


class pvars:
    """Stores plotting variables in `cfp.plotvars`."""

    @dataclass
    class MapState:
        # Projection and resolution
        proj: str = "cyl"
        resolution: str = "110m"

        # Grid mapping related
        lonmin: float = -180
        lonmax: float = 180
        latmin: float = -90
        latmax: float = 90
        lon_0: float = 0
        lat_0: float = 40
        boundinglat: float = 0

        # Rotated grid spacing related
        rotated_grid_spacing: float = 10
        rotated_deg_spacing: float = 0.75
        rotated_continents: bool = True
        rotated_grid: bool = True
        rotated_grid_thickness: float = 1.0
        rotated_labels: bool = True

    @dataclass
    class AxesState:
        # Minima and maxima
        xmin: Any = None
        xmax: Any = None
        ymin: Any = None
        ymax: Any = None
        plot_xmin: Any = None
        plot_xmax: Any = None
        plot_ymin: Any = None
        plot_ymax: Any = None
        graph_xmin: Any = None
        graph_xmax: Any = None
        graph_ymin: Any = None
        graph_ymax: Any = None

        # Ticks and tick labelling
        xticks: Any = None
        xticklabels: Any = None
        yticks: Any = None
        yticklabels: Any = None
        xtick_label_rotation: int = 0
        xtick_label_align: str = "center"
        ytick_label_rotation: int = 0
        ytick_label_align: str = "right"
        xlabel: Any = None
        ylabel: Any = None

        # Misc.
        xlog: Any = None
        ylog: Any = None
        xstep: Any = None
        ystep: Any = None
        twinx: Any = False
        twiny: Any = False
        axis_width: Any = None

    @dataclass
    class DecorationState:
        # Title related
        title: Any = None
        title_fontsize: int = 15
        title_fontweight: str = "normal"
        master_title: Any = None
        master_title_fontsize: int = 30
        master_title_fontweight: str = "normal"
        master_title_location: list[float] = field(
            default_factory=lambda: [0.5, 0.95]
        )
        titles_con_called: bool = False

        # General text related
        text_fontsize: int = 11
        text_fontweight: str = "normal"
        fontweight: str = "normal"  # TODO SLB is this required?

        # Legend related
        legend_text_weight: str = "normal"
        legend_frame: bool = True
        legend_frame_edge_color: str = "k"
        legend_frame_face_color: Any = None

        # Land border / coastline related
        land_color: Any = None
        ocean_color: Any = None
        lake_color: Any = None
        continent_color: Any = None
        continent_thickness: Any = None
        continent_linestyle: Any = None

        # Grid related
        grid: bool = False
        grid_x_spacing: float = 60
        grid_y_spacing: float = 30
        grid_zorder: int = 100
        grid_colour: str = "k"
        grid_linestyle: str = "--"
        grid_thickness: float = 1.0

        # Colourbar related
        colorbar_fontsize: int = 11
        colorbar_fontweight: str = "normal"

        # Axis labelled related
        axis_label_fontsize: int = 11
        axis_label_fontweight: str = "normal"

        # Misc.
        legend_text_size: int = 11
        feature_zorder: int = 999
        degsym: bool = False

    @dataclass
    class LayoutState:
        # Orientation and aspect
        orientation: str = "landscape"
        aspect: str = "equal"

        # Rows and columns
        rows: int = 1
        columns: int = 1

        # Positioning (in a gpos sense)
        pos: int = 1
        gpos_called: bool = False

    @dataclass
    class ScaleState:
        # Levels related
        levels: Any = None
        levels_min: Any = None
        levels_max: Any = None
        levels_step: Any = None
        levels_extend: str = "both"
        level_spacing: Any = None

        # Colour scale related
        cs_uniform: bool = True
        cs: Any = None
        cscale_flag: int = 0
        cs_user: str = "cscale1"

        # Misc.
        norm: Any = None

    @dataclass
    class RuntimeState:
        # General runtime
        plot_type: int = 1
        master_plot: Any = None
        plot: Any = None
        mymap: Any = None
        image: Any = None

        # User-configured runtime
        # TODO SLB can we consolidate this away?
        user_mapset: int = 0
        user_gset: int = 0
        user_levs: int = 0
        user_plot: int = 0

        # Animation related
        _contour_session_open: bool = False
        _contour_animation_artists: list[Any] = field(default_factory=list)
        _contour_animation_map_feature_artists: list[Any] = field(
            default_factory=list
        )
        _contour_animation_title_artist: Any = None
        _contour_animation_colorbar: Any = None
        _animation_session_id: str = ""
        _animation_meta_callback: Any = None
        _animation_frame_callback: Any = None
        _animation_meta_emitted: bool = False
        _animation_frame_index: int = 0

    @dataclass
    class OutputState:
        # Display and file related
        file: Any = None
        viewer: Any = "display"
        global_viewer: str = "display"  # TODO SLB is this required?
        dpi: Any = None
        tight: bool = False

        # Time axis spacing
        tspace_year: Any = None
        tspace_month: Any = None
        tspace_day: Any = None
        tspace_hour: Any = None

        # TeX configuration
        use_tex: bool = False
        font_family: Any = field(
            default_factory=lambda: matplotlib.rcParamsDefault[
                "font.family"
            ].copy()
        )

    _SECTION_TYPES: ClassVar[dict[str, type]] = {
        "map": MapState,
        "axes": AxesState,
        "decoration": DecorationState,
        "layout": LayoutState,
        "scale": ScaleState,
        "runtime": RuntimeState,
        "output": OutputState,
    }
    _ATTR_TO_SECTION: ClassVar[dict[str, str]] = {}

    def __init__(self, **kwargs):
        object.__setattr__(self, "map", self.MapState())
        object.__setattr__(self, "axes", self.AxesState())
        object.__setattr__(self, "decoration", self.DecorationState())
        object.__setattr__(self, "layout", self.LayoutState())
        object.__setattr__(self, "scale", self.ScaleState())
        object.__setattr__(self, "runtime", self.RuntimeState())
        object.__setattr__(self, "output", self.OutputState())

        for attr, value in kwargs.items():
            if isinstance(value, (list, dict, set)):
                value = value.copy()
            setattr(self, attr, value)

    def __getattr__(self, attr: str) -> Any:
        section_name = self._ATTR_TO_SECTION.get(attr)
        if section_name is None:
            raise AttributeError(attr)
        return getattr(getattr(self, section_name), attr)

    def __setattr__(self, attr: str, value: Any) -> None:
        section_name = self._ATTR_TO_SECTION.get(attr)
        if section_name is not None:
            setattr(getattr(self, section_name), attr, value)
            return

        if attr in {
            "map",
            "axes",
            "decoration",
            "layout",
            "scale",
            "runtime",
            "output",
        } or attr.startswith("_"):
            object.__setattr__(self, attr, value)
            return

        # Preserve legacy extensibility for ad-hoc state attributes.
        object.__setattr__(self, attr, value)

    def __str__(self):
        out = []
        for a in sorted(self._ATTR_TO_SECTION):
            v = getattr(self, a)
            out.append(f"{a} = {repr(v)}")

        for a, v in self.__dict__.items():
            if a in {
                "map",
                "axes",
                "decoration",
                "layout",
                "scale",
                "runtime",
                "output",
            }:
                continue
            out.append(f"{a} = {repr(v)}")

        return "\n".join(out)


def _reset_runtime_state() -> None:
    """Reset shared plotting runtime state back to defaults."""

    # SLB TODO check all plotvars are reset here, why only a subset?
    plotvars.master_plot = None
    plotvars.plot = None
    plotvars.mymap = None
    plotvars.norm = None
    plotvars.image = None
    plotvars.rows = 1
    plotvars.columns = 1
    plotvars.pos = 1
    plotvars.gpos_called = False
    plotvars.user_plot = 0
    plotvars._contour_session_open = False
    plotvars._contour_animation_artists = []
    plotvars._contour_animation_map_feature_artists = []
    plotvars._contour_animation_title_artist = None
    plotvars._contour_animation_colorbar = None
    plotvars._animation_session_id = ""
    plotvars._animation_meta_callback = None
    plotvars._animation_frame_callback = None
    plotvars._animation_meta_emitted = False
    plotvars._animation_frame_index = 0
    plotvars.twinx = None
    plotvars.twiny = None
    plotvars.plot_xmin = None
    plotvars.plot_xmax = None
    plotvars.plot_ymin = None
    plotvars.plot_ymax = None
    plotvars.graph_xmin = None
    plotvars.graph_xmax = None
    plotvars.graph_ymin = None
    plotvars.graph_ymax = None
    plotvars.titles_con_called = False


try:
    disp = os.environ["DISPLAY"]
except Exception:
    matplotlib.use("Agg")

try:
    pre_existing_data_dir = os.environ["pre_existing_data_dir"]
    cartopy.config["pre_existing_data_dir"] = pre_existing_data_dir
except KeyError:
    pass

global_fill = True
global_lines = True
global_blockfill = False
global_degsym = False
global_viewer = "display"

defaults_file = os.path.expanduser("~") + "/.cfplot_defaults"
if os.path.exists(defaults_file):
    with open(defaults_file) as file:
        for line in file:
            vals = line.split(" ")
            com, val = vals
            v = False
            if val.strip() == "True":
                v = True
            if com == "blockfill":
                global_blockfill = v
            if com == "lines":
                global_lines = v
            if com == "fill":
                global_fill = v
            if com == "degsym":
                global_degsym = v
            if com == "viewer":
                global_viewer = val.strip()


def _dataclass_defaults(dc_type: type) -> dict[str, Any]:
    defaults: dict[str, Any] = {}
    for fld in dc_fields(dc_type):
        if fld.default_factory is not MISSING:
            defaults[fld.name] = fld.default_factory()
        else:
            defaults[fld.name] = fld.default
    return defaults


def _refresh_state_schemas() -> None:
    attr_to_section: dict[str, str] = {}
    for section, dc_type in pvars._SECTION_TYPES.items():
        for fld in dc_fields(dc_type):
            attr_to_section[fld.name] = section
    pvars._ATTR_TO_SECTION = attr_to_section


def _build_plotvars_defaults() -> dict[str, Any]:
    defaults: dict[str, Any] = {}
    for dc_type in pvars._SECTION_TYPES.values():
        defaults.update(_dataclass_defaults(dc_type))

    # Environment and startup-specific overrides.
    defaults["global_viewer"] = global_viewer
    defaults["viewer"] = global_viewer
    defaults["degsym"] = global_degsym
    defaults["cs"] = cscale1
    return defaults


_refresh_state_schemas()
plotvars_defaults = _build_plotvars_defaults()

_SETVARS_KEYS = [
    "viewer",
    "file",
    "dpi",
    "tight",
    "use_tex",
    "font_family",
    "tspace_year",
    "tspace_month",
    "tspace_day",
    "tspace_hour",
    "xtick_label_rotation",
    "xtick_label_align",
    "ytick_label_rotation",
    "ytick_label_align",
    "text_fontsize",
    "axis_label_fontsize",
    "colorbar_fontsize",
    "title",
    "title_fontsize",
    "master_title_fontsize",
    "legend_text_size",
    "fontweight",
    "text_fontweight",
    "axis_label_fontweight",
    "colorbar_fontweight",
    "title_fontweight",
    "master_title_fontweight",
    "legend_text_weight",
    "master_title",
    "master_title_location",
    "legend_frame",
    "legend_frame_edge_color",
    "legend_frame_face_color",
    "grid",
    "grid_x_spacing",
    "grid_y_spacing",
    "grid_zorder",
    "grid_colour",
    "grid_linestyle",
    "grid_thickness",
    "rotated_grid_spacing",
    "rotated_deg_spacing",
    "rotated_continents",
    "rotated_grid",
    "rotated_grid_thickness",
    "rotated_labels",
    "feature_zorder",
    "land_color",
    "ocean_color",
    "lake_color",
    "continent_color",
    "continent_thickness",
    "continent_linestyle",
    "axis_width",
    "degsym",
    "level_spacing",
    "cs_uniform",
]
setvars_defaults = {key: plotvars_defaults[key] for key in _SETVARS_KEYS}

allvars_defaults = {**setvars_defaults, **plotvars_defaults}
plotvars = pvars(**allvars_defaults)

# Keep shared-state viewer defaults aligned with legacy startup behavior.
is_inline = "inline" in matplotlib.get_backend()
if is_inline:
    plotvars.viewer = None

if sys.platform == "darwin":
    plotvars.global_viewer = "matplotlib"
    plotvars.viewer = "matplotlib"


def _check_latex():
    """Check that a LaTeX installation is available."""
    if shutil.which("latex") is None:
        raise RuntimeError(
            "LaTeX rendering requested (use_tex=True), but no LaTeX "
            "installation could be found. Install a LaTeX distribution "
            "and ensure that the 'latex' executable is available on "
            "your PATH, or disable LaTeX rendering with "
            "cfp.setvars(use_tex=False)."
        )


def setvars(**kwargs: Any) -> None:
    """Set plotting variables and their defaults.

    Set plotting configuration variables to their default values, with
    optional overrides supplied as keyword arguments.

    Parameter breakdown (see below for full detail). The following
    parameters:
        - configure plot output:
            - ``file``, ``viewer``, ``dpi``, ``tight``
        - configure land, ocean and lake features:
            - ``land_color``, ``ocean_color``, ``lake_color``,
              ``continent_color``, ``continent_thickness``,
              ``continent_linestyle``
        - configure general text appearance:
            - ``text_fontsize``, ``text_fontweight``, ``fontweight``
        - configure colourbar text:
            - ``colorbar_fontsize``, ``colorbar_fontweight``
        - configure axis label appearance:
            - ``axis_label_fontsize``, ``axis_label_fontweight``
        - configure axes and tick labels:
            - ``xtick_label_rotation``, ``xtick_label_align``,
              ``ytick_label_rotation``, ``ytick_label_align``,
              ``axis_width``
        - configure titles:
            - ``title``, ``title_fontsize``, ``title_fontweight``,
              ``master_title``, ``master_title_fontsize``,
              ``master_title_fontweight``, ``master_title_location``
        - configure legends:
            - ``legend_text_weight``, ``legend_frame``,
              ``legend_frame_edge_color``, ``legend_frame_face_color``
        - configure grid appearance:
            - ``grid``, ``grid_x_spacing``, ``grid_y_spacing``,
              ``grid_zorder``, ``grid_colour``, ``grid_linestyle``,
              ``grid_thickness``
        - configure other decoration:
            - ``legend_text_size``, ``feature_zorder``, ``degsym``
        - configure colour scales and contour levels:
            - ``level_spacing``, ``cs_uniform``
        - configure time axis spacing:
            - ``tspace_year``, ``tspace_month``, ``tspace_day``,
              ``tspace_hour``
        - configure rotated grids:
            - ``rotated_grid_spacing``, ``rotated_deg_spacing``,
              ``rotated_continents``, ``rotated_grid``,
              ``rotated_grid_thickness``, ``rotated_labels``
        - configure LaTeX rendering and fonts:
            - ``use_tex``, ``font_family``

    Args:

        file: Output file name. Default is ``None`` which results in a
            default file of name 'cfplot.png'.
        viewer: Plot viewer. Default is ``"display"`` (ImageMagick
            display program). Use ``"matplotlib"`` to display the
            figure using Matplotlib.
        dpi: Resolution in dots per inch. Defaults
            to ``None`` which defers to the matplotlib default value
            (normally ``100.0``, see :ref:`matplotlib configuration
            <matplotlib:customizing>` and the
            `Matplotlib figure.dpi configuration
            <https://matplotlib.org/stable/users/explain/configuration.html#figure>`_).
        tight: Whether to remove whitespace around the plot.
            Default is ``False``.

        land_color: Land colour. Default is ``None`` for no colour.
        ocean_color: Ocean colour. Default is ``None`` for no colour.
        lake_color: Lake colour. Default is ``None`` for no colour.
        continent_color: Continent colour. Default is ``"k"`` (black).
        continent_thickness: Continent line thickness. Default is ``1.5``.
        continent_linestyle: Continent line style. Default is ``"solid"``.

        text_fontsize: Text font size. Default is ``11``.
        text_fontweight: Text font weight. Default is ``"normal"``.
        fontweight: General font weight. Default is ``"normal"``.

        colorbar_fontsize: Colorbar text size. Default is ``11``.
        colorbar_fontweight: Colorbar font weight. Default is ``"normal"``.

        axis_label_fontsize: Axis label font size. Default is ``11``.
        axis_label_fontweight: Axis label font weight. Default is
            ``"normal``.

        xtick_label_rotation: Rotation of x-axis tick labels.
            Default is ``0``.
        xtick_label_align: Alignment of x-axis tick labels.
            Default is ``"center"``.
        ytick_label_rotation: Rotation of y-axis tick labels.
            Default is ``0``.
        ytick_label_align: Alignment of y-axis tick labels.
            Default is ``"right"``.
        axis_width: Width of the axes lines, in points. Default is
            ``None`` which uses Matplotlib's default of ``0.8``.

        title: Title text. Default is ``None`` for no title.
        title_fontsize: Title font size. Default is ``15``.
        title_fontweight: Title font weight. Default is ``"normal"``.
        master_title: Master title text. Default is ``None`` for no
            master title.
        master_title_fontsize: Master title font size. Default is ``30``.
        master_title_fontweight: Master title font weight. Default is
            ``"normal"``.
        master_title_location: Master title location. Default is
            ``[0.5, 0.95]``.

        legend_text_weight: Legend text weight. Default is ``"normal"``.
        legend_frame: Whether to draw a frame around a line plot legend.
            Default is ``True``.
        legend_frame_edge_color: Colour of the legend frame.
            Default is ``"k"`` (black).
        legend_frame_face_color: Colour of the legend background.
            Default is ``None``.

        grid: Whether to draw a grid. Default is ``False`` for no grid.
        grid_x_spacing: Grid longitude spacing in degrees. Default is ``60``.
        grid_y_spacing: Grid latitude spacing in degrees. Default is ``30``.
        grid_zorder: Plotting order for grid lines. Default is ``100``.
        grid_colour: Grid colour. Default is ``"k"`` (black).
        grid_linestyle: Grid line style. Default is ``"--"``.
        grid_thickness: Grid line thickness. Default is ``1.0``.

        legend_text_size: Legend text size. Default is ``11``.
        feature_zorder: Plotting z-order for land, ocean and lake features.
            Default is 999, which is so high a value as to be almost
            always foregrounded.
        degsym: Whether to add degree symbols to longitude and latitude
            axis labels. Default is ``False`` to not add these.

        level_spacing: Default contour level spacing. Options are
            ``"linear"``, ``"log"``, ``"loglike"``, ``"outlier"``
            and ``"inspect"``. Default is ``None`` which takes the
            "linear" value.
        cs_uniform: Whether to use a uniform differential colour scale.
            Default is ``True`` to use such a scale.

        tspace_year: Time axis spacing in years. Default is ``None``
            which results in auto-calculation to produce a
            balanced spacing based on the relevant time axes of the
            input data.
        tspace_month: Time axis spacing in months. Default is ``None``
            which results in auto-calculation to produce a
            balanced spacing based on the relevant time axes of the
            input data.
        tspace_day: Time axis spacing in days. Default is ``None``
            which results in auto-calculation to produce a
            balanced spacing based on the relevant time axes of the
            input data.
        tspace_hour: Time axis spacing in hours. Default is ``None``
            which results in auto-calculation to produce a
            balanced spacing based on the relevant time axes of the
            input data.

        rotated_grid_spacing: Rotated grid spacing in degrees.
            Default is ``10``.
        rotated_deg_spacing: Spacing between rotated graticule dots in
            degrees. Default is ``0.75``.
        rotated_continents: Whether to draw rotated continents.
            Default is ``True`` to draw these.
        rotated_grid: Whether to draw the rotated grid. Default is
            ``True`` to draw this.
        rotated_grid_thickness: Rotated longitude and latitude line
            thickness. Default is ``1.0``.
        rotated_labels: Whether to draw rotated grid labels.
            Default is ``True`` to draw these.

        use_tex: Whether to use an external LaTeX installation for text
            rendering instead of Matplotlib's built-in MathText renderer.
            Default is ``False`` to not use this.
        font_family: Matplotlib font family used for plot text, e.g.
            ``"serif"``, ``"sans-serif"`` or ``"monospace"``.
            Default is Matplotlib's default font family.

    Notes:
        Calling ``setvars()`` without arguments resets all configuration
        variables to their defaults. Supplying keyword arguments resets
        all configuration variables to their defaults before applying
        the specified overrides.

        Enabling ``use_tex`` requires an external LaTeX installation and
        any additional dependencies required by Matplotlib. The font
        configuration is applied through Matplotlib's global ``rcParams``
        and therefore also affects plots created outside cf-plot.

    """
    for set_var in kwargs:
        if set_var not in setvars_defaults:
            raise ValueError(
                f"Unrecognised keyword argument for setvars. Got: '{set_var}'."
            )

    # Check that TeX is available locally if the user has requested to use it
    if "use_tex" in kwargs:
        _check_latex()

    for def_var, def_value in setvars_defaults.items():
        # Must ensure mutable defaults are not modified by copying these
        if isinstance(def_value, (list, dict, set)):
            def_value = def_value.copy()

        setattr(plotvars, def_var, def_value)

    for set_var, set_value in kwargs.items():
        setattr(plotvars, set_var, set_value)

    if "grid" not in kwargs and (
        "grid_x_spacing" in kwargs or "grid_y_spacing" in kwargs
    ):
        plotvars.grid = (
            plotvars.grid_x_spacing != setvars_defaults["grid_x_spacing"]
            or plotvars.grid_y_spacing != setvars_defaults["grid_y_spacing"]
        )

    pyplot.ioff()

    matplotlib.rcParams["text.usetex"] = plotvars.use_tex
    matplotlib.rcParams["font.family"] = plotvars.font_family
