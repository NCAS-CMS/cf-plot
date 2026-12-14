import matplotlib.colors as mcolors
import numpy as np

import cfplot as cfp
import cfplot.stream as stream_module
from cfplot.colour import get_colour_scale_map


def setup_function():
    cfp.reset()


def teardown_function():
    cfp.reset()


class _FakeField:
    def __init__(self):
        self.data = np.ones((2, 3), dtype=float)


class _FakeMap:
    def __init__(self, captured):
        self._captured = captured

    def streamplot(self, *args, **kwargs):
        self._captured.update(kwargs)


def _patch_stream(monkeypatch, captured):
    monkeypatch.setattr(stream_module.cf, "Field", _FakeField)
    monkeypatch.setattr(stream_module.cf, "FieldList", tuple)

    def fake_cf_data_assign(field, colorbar_title, proj=None):
        x = np.array([0.0, 10.0, 20.0])
        y = np.array([40.0, 42.0])
        return (
            np.ones((2, 3)),
            x,
            y,
            1,
            colorbar_title,
            "",
            "",
            None,
            None,
        )

    monkeypatch.setattr(
        stream_module.utility, "cf_data_assign", fake_cf_data_assign
    )
    monkeypatch.setattr(
        stream_module,
        "_ensure_map_axes",
        lambda: setattr(cfp.plotvars, "mymap", _FakeMap(captured)),
    )
    monkeypatch.setattr(
        stream_module,
        "_apply_map_axes_with_toggles",
        lambda **kwargs: None,
    )
    monkeypatch.setattr(
        stream_module, "_apply_map_features", lambda **kwargs: None
    )
    monkeypatch.setattr(
        stream_module, "_apply_current_map_title", lambda title: None
    )
    monkeypatch.setattr(stream_module, "mapset", lambda **kwargs: None)
    monkeypatch.setattr(
        stream_module, "ensure_runtime_session", lambda *a, **k: True
    )
    monkeypatch.setattr(
        stream_module, "finalize_runtime_session", lambda *a, **k: None
    )


def test_stream_colours_values_with_configured_scale(monkeypatch):
    captured = {}
    _patch_stream(monkeypatch, captured)

    cfp.cscale("plasma", ncols=13)
    cfp.stream(
        u=_FakeField(),
        v=_FakeField(),
        density=2,
        color=np.ones((2, 3)),
    )

    cmap = captured["cmap"]
    colours = [mcolors.to_hex(c) for c in cmap.colors]
    assert colours == get_colour_scale_map()
    assert mcolors.to_hex(cmap.get_under()) == cfp.plotvars.cs[0]
    assert mcolors.to_hex(cmap.get_over()) == cfp.plotvars.cs[-1]


def test_stream_single_colour_passes_no_cmap(monkeypatch):
    captured = {}
    _patch_stream(monkeypatch, captured)

    cfp.stream(u=_FakeField(), v=_FakeField(), color="red")

    assert captured["color"] == "red"
    assert "cmap" not in captured
