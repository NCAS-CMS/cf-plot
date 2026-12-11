from unittest.mock import patch

import matplotlib
import pytest

import cfplot as cfp
from cfplot.state import _check_latex


def teardown_function():
    cfp.reset()


def test_grouped_to_legacy_sync():
    cfp.plotvars.map.lonmin = -123
    cfp.plotvars.axes.xmax = 88
    cfp.plotvars.decoration.title_fontsize = 22
    cfp.plotvars.layout.rows = 4
    cfp.plotvars.scale.levels_extend = "min"
    cfp.plotvars.runtime.user_mapset = 1
    cfp.plotvars.output.viewer = "matplotlib"

    assert cfp.plotvars.lonmin == -123
    assert cfp.plotvars.xmax == 88
    assert cfp.plotvars.title_fontsize == 22
    assert cfp.plotvars.rows == 4
    assert cfp.plotvars.levels_extend == "min"
    assert cfp.plotvars.user_mapset == 1
    assert cfp.plotvars.viewer == "matplotlib"


def test_legacy_to_grouped_sync():
    cfp.plotvars.lonmax = 179
    cfp.plotvars.ymin = -50
    cfp.plotvars.axis_label_fontweight = "bold"
    cfp.plotvars.columns = 3
    cfp.plotvars.cs_user = "viridis"
    cfp.plotvars.user_gset = 1
    cfp.plotvars.tspace_day = 5

    assert cfp.plotvars.map.lonmax == 179
    assert cfp.plotvars.axes.ymin == -50
    assert cfp.plotvars.decoration.axis_label_fontweight == "bold"
    assert cfp.plotvars.layout.columns == 3
    assert cfp.plotvars.scale.cs_user == "viridis"
    assert cfp.plotvars.runtime.user_gset == 1
    assert cfp.plotvars.output.tspace_day == 5


def test_levs_updates_grouped_scale_state():
    cfp.levs(min=-2, max=2, step=1, extend="both")

    assert cfp.plotvars.runtime.user_levs == 1
    assert cfp.plotvars.scale.levels is not None
    assert cfp.plotvars.levels_extend == "both"

    cfp.levs()

    assert cfp.plotvars.scale.levels is None
    assert cfp.plotvars.scale.levels_min is None
    assert cfp.plotvars.scale.levels_max is None
    assert cfp.plotvars.scale.levels_step is None
    assert cfp.plotvars.scale.norm is None
    assert cfp.plotvars.runtime.user_levs == 0


def test_setvars_tex_and_font_family():
    with patch("cfplot.state._check_latex"):
        cfp.setvars(use_tex=True, font_family="serif")

    assert matplotlib.rcParams["text.usetex"] is True
    assert matplotlib.rcParams["font.family"] == ["serif"]


def test_setvars_font_family_list():
    font_family = ["serif", "sans-serif"]

    cfp.setvars(font_family=font_family)

    assert matplotlib.rcParams["font.family"] == font_family


def test_setvars_tex_and_font_family_defaults():
    with patch("cfplot.state._check_latex"):
        cfp.setvars(use_tex=True, font_family="serif")

    cfp.setvars()

    assert matplotlib.rcParams["text.usetex"] is False
    assert (
        matplotlib.rcParams["font.family"]
        == matplotlib.rcParamsDefault["font.family"]
    )


def test_check_latex_available():
    """Test that an available LaTeX executable passes validation."""
    with patch("cfplot.state.shutil.which", return_value="/usr/bin/latex"):
        _check_latex()


def test_check_latex_missing():
    """Test that missing LaTeX raises an informative error."""
    with patch("cfplot.state.shutil.which", return_value=None):
        with pytest.raises(RuntimeError, match="LaTeX rendering requested"):
            _check_latex()
