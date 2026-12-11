"""Integration tests for contour plot examples.

Migrated from cfplot/test/test_examples.py::ExamplesTest
These tests verify that con() plotting functions work with real data.
"""

import shutil
from pathlib import Path

import cf
import matplotlib.pyplot as plt
import matplotlib.testing.compare as mpl_compare
import numpy as np
import pytest

import cfplot as cfp
import cfplot.layout_runtime as layout_runtime

# Path to test data
DATA_DIR = (
    Path(__file__).parent.parent.parent
    / "docs"
    / "source"
    / "example-datasets"
)
TEST_GEN_DIR = (
    Path(__file__).parent.parent.parent / "generated-example-images-cont"
)
REF_IMAGE_DIR = Path(__file__).parent.parent / "v350-controlled-env-ref-images"
LOCAL_DATA_DIR = Path(__file__).parent.parent / "data"
TEST_GEN_DIR.mkdir(parents=True, exist_ok=True)


def _is_targeted_example_run(pytestconfig: pytest.Config) -> bool:
    """Return True when pytest was invoked for a narrow subset of tests."""
    args = tuple(str(arg) for arg in pytestconfig.invocation_params.args)
    if any("::" in arg for arg in args):
        return True

    for index, arg in enumerate(args):
        if arg == "-k":
            return index + 1 < len(args) and bool(args[index + 1].strip())
        if arg.startswith("-k"):
            expression = arg[2:]
            return expression.startswith("=") or bool(expression.strip())

    return False


@pytest.fixture(scope="session", autouse=True)
def clean_generated_example_dir(pytestconfig: pytest.Config):
    """Remove stale generated images for broad runs, but preserve targeted runs."""
    if _is_targeted_example_run(pytestconfig):
        return

    for path in TEST_GEN_DIR.iterdir():
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()


@pytest.fixture
def ggap_file():
    """Return GGAP fields keyed by identity."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")
    flds = cf.read(str(DATA_DIR / "ggap.nc"))
    fdict = {f.identity(): f for f in flds}
    return fdict


def _configure_example_output(example_id: str) -> None:
    """Route plot output to the expected generated example filename."""
    fname = str(TEST_GEN_DIR / f"gen_fig_{example_id}.png")
    cfp.setvars(file=fname, viewer="matplotlib")


def _assert_reference_match(example_id: str) -> None:
    """Compare generated plot against legacy reference image."""
    ref = REF_IMAGE_DIR / f"ref_fig_{example_id}.png"
    gen = TEST_GEN_DIR / f"gen_fig_{example_id}.png"
    if not ref.exists():
        pytest.skip(f"Missing reference image: {ref}")
    if not gen.exists():
        pytest.fail(f"Generated image missing for example {example_id}: {gen}")
    result = mpl_compare.compare_images(
        str(ref),
        str(gen),
        tol=0.01,
        in_decorator=True,
    )
    if result is not None:
        pytest.fail(f"Image mismatch for example {example_id}: {result}")


def _assert_reference_match_strict(generated: Path, reference: Path) -> None:
    """Compare a generated image against a reference with zero tolerance."""
    if not reference.exists():
        pytest.skip(f"Missing reference image: {reference}")
    if not generated.exists():
        pytest.fail(f"Generated image missing: {generated}")

    result = mpl_compare.compare_images(
        str(reference),
        str(generated),
        tol=0.0,
        in_decorator=True,
    )
    if result is not None:
        pytest.fail(f"Image mismatch: {result}")


@pytest.fixture(autouse=True)
def setup_cfplot():
    """Set up cfplot for each test."""
    plt.close("all")
    cfp.reset()
    yield
    cfp.reset()
    plt.close("all")


@pytest.mark.integration
def test_gclose_view_false_does_not_launch_viewer(monkeypatch):
    """Ensure gclose(view=False) does not trigger display or matplotlib viewer."""
    calls = {"show": 0, "popen": 0}

    def fake_show(*args, **kwargs):
        calls["show"] += 1

    def fake_popen(*args, **kwargs):
        calls["popen"] += 1
        return None

    monkeypatch.setattr(plt, "show", fake_show)
    monkeypatch.setattr(layout_runtime.subprocess, "Popen", fake_popen)

    cfp.setvars(file=None, viewer="display")
    cfp.gopen()
    cfp.gclose(view=False)

    assert calls["show"] == 0
    assert calls["popen"] == 0


@pytest.mark.integration
def test_example_1_basic_cylindrical():
    """Test Example 1: a basic cylindrical projection."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("1")

    cfp.con(f.subspace(time=15), linestyles="dashed", linewidths=0.75)

    _assert_reference_match("1")


@pytest.mark.integration
def test_example_2_blockfill():
    """Test Example 2: cylindrical projection with blockfill."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("2")

    # This should not raise (blockfill with filled colors)
    cfp.con(f.subspace(time=15), blockfill=True, lines=False)
    _assert_reference_match("2")


@pytest.mark.integration
def test_example_3_map_limits_and_levels():
    """Test Example 3: altering the map limits and contour levels."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]

    _configure_example_output("3")

    cfp.mapset(lonmin=-90, lonmax=-30, latmin=-60, latmax=20, resolution="10m")
    cfp.levs(min=280, max=300, step=2)

    cfp.con(f.subspace(time=15), linestyles="dotted")

    _assert_reference_match("3")


@pytest.mark.integration
def test_example_4_north_pole_stereographic(ggap_file):
    """Test Example 4: north pole polar stereographic projection."""

    f = ggap_file["eastward_wind"]

    _configure_example_output("4")

    cfp.mapset(proj="npstere")
    cfp.con(
        f.subspace(pressure=2),
        linewidths=0.75,
        colors="slategrey",
    )

    _assert_reference_match("4")


@pytest.mark.integration
def test_example_5_south_pole_with_boundary(ggap_file):
    """Test Example 5: south pole with bounding latitude."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    f = ggap_file["northward_wind"]
    _configure_example_output("5")

    cfp.mapset(proj="spstere", boundinglat=-30, lon_0=180)

    cfp.con(
        f.subspace(pressure=1000),
        linewidths=0.75,
        colors="slategrey",
        line_labels=False,  # else it gets a bit busy with these contours
    )

    _assert_reference_match("5")


@pytest.mark.integration
def test_regression_seaice_ortho_bbox_image():
    """Regression image test for sea-ice orthographic rendering with bbox."""
    seaice_path = LOCAL_DATA_DIR / "example_seaice.nc"
    if not seaice_path.exists():
        pytest.skip(f"Missing test data: {seaice_path}")

    f = cf.read(str(seaice_path))[0]

    _configure_example_output("seaice_ortho_bbox")

    cfp.mapset(
        proj="ortho",
        resolution="110m",
        lonmin=-180.0,
        lonmax=180.0,
        latmin=-90.0,
        latmax=90.0,
        lon_0=0.0,
        lat_0=0.0,
    )
    cfp.con(
        f, fill=True, lines=False, line_labels=False, title="seaice_ortho_bbox"
    )

    _assert_reference_match("seaice_ortho_bbox")


@pytest.mark.integration
def test_regression_npstere_da193_image():
    """Regression image test for npstere seam/striping behavior."""
    da193_path = LOCAL_DATA_DIR / "da193_example.nc"
    if not da193_path.exists():
        pytest.skip(f"Missing test data: {da193_path}")

    f = cf.read(str(da193_path))[0]

    _configure_example_output("npstere_da193")

    cfp.mapset(
        proj="npstere",
        resolution="110m",
        boundinglat=0.0,
        lon_0=0.0,
    )
    cfp.con(
        f, fill=True, lines=False, line_labels=False, title="npstere_da193"
    )

    _assert_reference_match("npstere_da193")


@pytest.mark.integration
def test_example_6_latitude_pressure_plot(ggap_file):
    """Test Example 6: latitude-pressure plot."""

    f = ggap_file["geopotential"]
    _configure_example_output("6")

    cfp.con(f.subspace(longitude=0))
    _assert_reference_match("6")


@pytest.mark.integration
def test_example_7_lat_pressure_zonal_mean(ggap_file):
    """Test Example 7: latitude-pressure plot of a zonal mean."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    f = ggap_file["eastward_wind"]
    _configure_example_output("7")

    cfp.con(f.collapse("mean", "longitude"))
    _assert_reference_match("7")


@pytest.mark.integration
def test_example_8_log_scale_pressure(ggap_file):
    """Test Example 8: plot showing latitude against log-scale pressure."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    f = ggap_file["eastward_wind"]
    _configure_example_output("8")

    cfp.con(f.collapse("mean", "longitude"), ylog=1)
    _assert_reference_match("8")


@pytest.mark.integration
# @pytest.mark.xfail(reason="cf-python issue #799")
def test_example_9_longitude_pressure_plot(ggap_file):
    """Test Example 9: longitude-pressure plot."""

    f = ggap_file["air_temperature"]
    _configure_example_output("9")

    cfp.con(f.collapse("mean", "latitude"))
    _assert_reference_match("9")


@pytest.mark.integration
def test_example_10_latitude_time_hovmuller():
    """Test Example 10: latitude-time Hovmuller plot."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("10")

    cfp.cscale("plasma")
    cfp.con(f.subspace(longitude=0), lines=0)
    _assert_reference_match("10")


@pytest.mark.integration
def test_example_11_latitude_time_subset_hovmuller():
    """Test Example 11: latitude-time subset Hovmuller plot."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("11")

    cfp.gset(-30, 30, "1960-1-1", "1980-1-1")
    cfp.levs(min=280, max=305, step=1)
    cfp.cscale("plasma")
    cfp.con(f.subspace(longitude=0), lines=0)
    _assert_reference_match("11")


@pytest.mark.integration
def test_example_12_longitude_time_hovmuller():
    """Test Example 12: longitude-time Hovmuller plot."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("12")

    cfp.cscale("plasma")
    cfp.con(f.subspace(latitude=0), lines=0)
    _assert_reference_match("12")


@pytest.mark.integration
def test_example_19a_multiple_subplots(ggap_file):
    """Test Example 19a: multiple plots as subplots."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    f = ggap_file["eastward_wind"]
    f_500 = f.subspace(pressure=500)

    _configure_example_output("19a")

    cfp.gopen(rows=2, columns=2, bottom=0.2)

    proj_list = ["cyl", "moll", "npstere", "spstere"]
    for index, proj_name in enumerate(proj_list):
        cfp.gpos(index + 1)  # gpos(1), gpos(2), etc. to position each
        cfp.mapset(proj=proj_name)

        if index < len(proj_list) - 1:  # all but last plot
            cfp.con(f_500, lines=False, colorbar=None)
        else:
            cfp.con(
                f_500,
                lines=False,
                colorbar_position=[0.1, 0.1, 0.8, 0.02],
                colorbar_orientation="horizontal",
            )

    cfp.gclose()

    _assert_reference_match("19a")


@pytest.mark.integration
def test_example_19b_user_positioned_subplots(ggap_file):
    """Test Example 19b: user specified subplot positions."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    f = ggap_file["eastward_wind"]
    _configure_example_output("19b")

    cfp.cscale("cmp_haxby")
    cfp.gopen(user_position=True)

    cfp.gpos(xmin=0.1, xmax=0.5, ymin=0.55, ymax=1.0)
    cfp.con(f.subspace(Z=500), title="At 500 mb pressure", lines=False)

    cfp.gpos(xmin=0.55, xmax=0.95, ymin=0.55, ymax=1.0)
    cfp.con(f.subspace(Z=100), title="At 100 mb", lines=False)

    cfp.gpos(xmin=0.3, xmax=0.7, ymin=0.1, ymax=0.55)
    cfp.con(f.subspace(Z=10), title="At 10 mb", lines=False)

    cfp.gclose()

    _assert_reference_match("19b")


@pytest.mark.integration
def test_example_19c(ggap_file):
    """Test Example 19c: accommodating more than one colour bar."""
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    u = ggap_file["eastward_wind"]
    v = ggap_file["northward_wind"]

    # Process fields to prepare for plotting
    u = u.subspace(pressure=500)
    v = v.subspace(pressure=500)
    u = u.anchor("X", -180)
    v = v.anchor("X", -180)

    # Calculate magnitude to pass to the streamplot
    magnitude = (u**2 + v**2) ** 0.5
    mag = magnitude.squeeze().data.array

    # NOTE WELL: must not use _configure_example_output("19c") here until
    # we set up a means to use setvars without resetting other config.,
    # else it resets the viewer so the actual plot doesn't (all) get
    # plotted on and associated with the test file to compare to.
    fname = str(TEST_GEN_DIR / "gen_fig_19c.png")
    cfp.setvars(
        file=fname,
        viewer="matplotlib",
        continent_thickness=0.75,
    )

    cfp.gopen(user_position=True)
    cfp.gpos()

    cfp.cscale("GreenYellow", ncols=20)
    levs2 = np.arange(-36, 40, 4)
    cfp.levs(levs2)

    # Place first colour bar, to be used for the next plot call (cfp.con)
    cfp.cbar(
        levs=levs2,
        position=[0.2, 0.1, 0.6, 0.02],
        title="Contour fill: eastward wind component magnitude",
    )
    cfp.con(u, lines=False, colorbar=False, zorder=0)

    cfp.cscale("viridis", ncols=8)
    levs1 = np.arange(-20, 50, 10)
    cfp.levs(levs1)

    # Place second colour bar, to be used for the next plot call (cfp.stream)
    cfp.cbar(
        levs=levs1,
        position=[0.01, 0.2, 0.02, 0.6],
        orientation="vertical",
        title="Stream lines: full wind magnitude",
    )
    cfp.stream(u=u, v=v, density=2, color=mag, zorder=3)

    cfp.gclose()

    _assert_reference_match("19c")


@pytest.mark.integration
def test_example_19d_multiple_subplots_via_gfigure(ggap_file):
    """Test Example 19d: multiple plots as subplots.

    The same test as 19a except using `gfigure` rather than `gopen`-`gclose`,
    to test that these produce the same result.
    """
    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    f = ggap_file["eastward_wind"]
    f_500 = f.subspace(pressure=500)

    _configure_example_output("19d")

    with cfp.gfigure(rows=2, columns=2, bottom=0.2):
        proj_list = ["cyl", "moll", "npstere", "spstere"]
        for index, proj_name in enumerate(proj_list):
            cfp.gpos(index + 1)  # gpos(1), gpos(2), etc. to position each
            cfp.mapset(proj=proj_name)

            if index < len(proj_list) - 1:  # all but last plot
                cfp.con(f_500, lines=False, colorbar=None)
            else:
                cfp.con(
                    f_500,
                    lines=False,
                    colorbar_position=[0.1, 0.1, 0.8, 0.02],
                    colorbar_orientation="horizontal",
                )

    _assert_reference_match("19d")


@pytest.mark.integration
def test_example_20_rotated_pole_data():
    """Test Example 20: user labelling of axes with rotated pole data."""
    if not (DATA_DIR / "Geostropic_Adjustment.nc").exists():
        pytest.skip(
            f"Missing test data: {DATA_DIR / 'Geostropic_Adjustment.nc'}"
        )

    flds = cf.read(str(DATA_DIR / "Geostropic_Adjustment.nc"))
    f = {f.identity(): f for f in flds}["ncvar%v"]
    _configure_example_output("20")

    # Legacy examples contour a 2D slice of this rotated-pole field.
    cfp.con(f.subspace[9])
    _assert_reference_match("20")


@pytest.mark.integration
def test_example_21_rotated_pole_custom_ticks():
    """Test Example 21: rotated pole data plot with custom ticks."""
    if not (DATA_DIR / "Geostropic_Adjustment.nc").exists():
        pytest.skip(
            f"Missing test data: {DATA_DIR / 'Geostropic_Adjustment.nc'}"
        )

    flds = cf.read(str(DATA_DIR / "Geostropic_Adjustment.nc"))
    f = {f.identity(): f for f in flds}["ncvar%v"]

    _configure_example_output("21")

    cfp.con(
        f.subspace[9],
        title="test data",
        xticks=np.arange(5) * 100000 + 100000,
        yticks=np.arange(7) * 2000 + 2000,
        xlabel="x-axis",
        ylabel="z-axis",
    )
    _assert_reference_match("21")


@pytest.mark.integration
def test_example_21other_rgp_plasma():
    """Test Example 21other: RGP data with plasma colorscale."""
    if not (DATA_DIR / "rgp.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'rgp.nc'}")

    f = cf.read(str(DATA_DIR / "rgp.nc"))[0]

    _configure_example_output("21other")

    cfp.cscale("plasma")
    cfp.con(f, lines=False)

    _assert_reference_match("21other")


@pytest.mark.integration
def test_example_22_rgp_rotated_projection():
    """Test RGP data with rotated projection."""
    if not (DATA_DIR / "rgp.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'rgp.nc'}")

    f = cf.read(str(DATA_DIR / "rgp.nc"))[0]
    _configure_example_output("22")

    cfp.cscale("plasma")
    cfp.mapset(proj="rotated")
    cfp.con(
        f,
        linewidths=0.5,
        linestyle="dashed",
    )

    _assert_reference_match("22")


@pytest.mark.integration
def test_example_23_rotated_grid_axes_overlay():
    """Test Example 23: rotated-grid axes overlay."""
    if not (DATA_DIR / "rgp.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'rgp.nc'}")

    f = cf.read(str(DATA_DIR / "rgp.nc"))[0]
    data = f.array
    xvec = f.construct("ncvar%x")
    yvec = f.construct("ncvar%y")

    _configure_example_output("23")

    cfp.gopen()

    # Set up the data
    xpts = np.arange(np.size(xvec))
    ypts = np.arange(np.size(yvec))
    cfp.gset(xmin=0, xmax=np.size(xvec) - 1, ymin=0, ymax=np.size(yvec) - 1)

    # Configure the plot
    cfp.cscale("plasma")
    cfp.levs(min=680, max=1020, step=20)
    cfp.con(
        data,
        xpts,
        ypts[::-1],
        linewidths=0.5,
        linestyle="dashed",
    )

    # Add the rotated pole axes grid and labels separately
    xpole = 160
    ypole = 30
    cfp.rgaxes(xpole=xpole, ypole=ypole, xvec=xvec, yvec=yvec)

    cfp.gclose()

    _assert_reference_match("23")


@pytest.mark.integration
def test_example_23other_incompass_contour_vectors():
    """Test Example 23other: contour + vectors on INCOMPASS data."""
    incompass_file = (
        DATA_DIR / "20160601-05T0000Z_INCOMPASS_km4p4_uv_RH_500.nc"
    )
    if not incompass_file.exists():
        pytest.skip(f"Missing test data: {incompass_file}")

    fl = cf.read(str(incompass_file))
    _configure_example_output("23other")

    r = fl.select_by_identity("long_name=Relative humidity")[0]
    u = fl.select_by_identity("eastward_wind")[0]
    v = fl.select_by_identity("northward_wind")[0]

    cfp.mapset(50, 100, 5, 35)
    # Blues for humidity, with darkest not too dark as to obscure land lines
    cfp.cscale("scale24")
    cfp.levs(0, 90, 15, extend="neither")

    cfp.gopen()
    cfp.con(r, lines=False)
    cfp.vect(u=u, v=v, stride=40, key_length=10)
    cfp.gclose()

    _assert_reference_match("23other")


@pytest.mark.integration
def test_example_31_ukcp_projection():
    """Test Example 31: UKCP projection."""
    ukcp_file = DATA_DIR / "ukcp_rcm_test.nc"
    if not ukcp_file.exists():
        pytest.skip(f"Missing test data: {ukcp_file}")

    f = cf.read(str(ukcp_file))[0]

    # NOTE WELL: must not use _configure_example_output("31") here until
    # we set up a means to use setvars without resetting other config.,
    # else it resets the viewer so the actual plot doesn't (all) get
    # plotted on and associated with the test file to compare to.
    fname = str(TEST_GEN_DIR / "gen_fig_31.png")
    cfp.setvars(
        file=fname,
        viewer="matplotlib",
        grid_x_spacing=1,
        grid_y_spacing=1,
    )

    cfp.mapset(proj="UKCP", resolution="50m")
    cfp.levs(-3, 7, 0.5)

    cfp.con(f, fill=True, blockfill=False, lines=False)

    _assert_reference_match("31")


@pytest.mark.integration
def test_example_32_ukcp_projection_with_blockfill():
    """Test Example 32: UKCP projection with blockfill."""
    ukcp_file = DATA_DIR / "ukcp_rcm_test.nc"
    if not ukcp_file.exists():
        pytest.skip(f"Missing test data: {ukcp_file}")

    f = cf.read(str(ukcp_file))[0]

    # NOTE WELL: must not use _configure_example_output("31") here until
    # we set up a means to use setvars without resetting other config.,
    # else it resets the viewer so the actual plot doesn't (all) get
    # plotted on and associated with the test file to compare to.
    fname = str(TEST_GEN_DIR / "gen_fig_32.png")
    cfp.setvars(
        file=fname,
        viewer="matplotlib",
        grid_colour="grey",
    )

    cfp.mapset(proj="UKCP", resolution="50m")
    cfp.levs(-3, 7, 0.5)

    cfp.con(
        f,
        lines=False,
        blockfill=True,
        # Centered over UK region with spacing of 1 each
        xticks=np.arange(14) - 11,
        yticks=np.arange(13) + 49,
    )

    _assert_reference_match("32")


@pytest.mark.integration
def test_example_33_osgb_and_europp():
    """Test Example 33: OSGB and EuroPP projections."""
    ukcp_file = DATA_DIR / "ukcp_rcm_test.nc"
    if not ukcp_file.exists():
        pytest.skip(f"Missing test data: {ukcp_file}")

    f = cf.read(str(ukcp_file))[0]
    _configure_example_output("33")

    cfp.levs(-3, 7, 0.5)
    cfp.gopen(columns=2)
    cfp.mapset(proj="OSGB", resolution="50m")
    cfp.con(f, fill=True, blockfill=False, lines=False, colorbar_label_skip=2)
    cfp.gpos(2)
    cfp.mapset(proj="EuroPP", resolution="50m")
    cfp.con(f, fill=True, blockfill=False, lines=False, colorbar_label_skip=2)
    cfp.gclose()

    _assert_reference_match("33")


@pytest.mark.integration
def test_example_34_lambert_conformal():
    """Test Example 34: Cropped Lambert Conformal Conic projection."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("34")

    cfp.mapset(proj="lcc", lonmin=-50, lonmax=50, latmin=20, latmax=85)
    cfp.con(
        f.subspace(time=15),
        linestyles="dashed",
        linewidths=0.75,
        title="Cropped Lambert Conformal Conic (LCC) projection",
    )

    _assert_reference_match("34")


@pytest.mark.integration
def test_example_35_mollweide_projection():
    """Test Example 35: Mollweide projection."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("35")

    cfp.mapset(proj="moll")
    cfp.con(
        f.subspace(time=15),
        linestyles="dashed",
        linewidths=0.75,
        title="Mollweide projection",
    )

    _assert_reference_match("35")


@pytest.mark.integration
def test_example_36_mercator_projection():
    """Test Example 36: Mercator projection."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("36")

    cfp.mapset(proj="merc")
    cfp.con(
        f.subspace(time=15),
        linestyles="dashed",
        linewidths=0.75,
        title="Mercator projection",
    )

    _assert_reference_match("36")


@pytest.mark.integration
def test_example_37_orthographic_projection():
    """Test Example 37: Orthographic projection."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("37")

    cfp.mapset(proj="ortho")
    cfp.con(
        f.subspace(time=15),
        linestyles="dashed",
        linewidths=0.75,
        title="Orthographic projection",
    )

    _assert_reference_match("37")


@pytest.mark.integration
def test_example_38_robinson_projection():
    """Test Example 38: Robinson projection."""
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    _configure_example_output("38")

    cfp.mapset(proj="robin")
    cfp.con(
        f.subspace(time=15),
        linestyles="dashed",
        linewidths=0.75,
        title="Robinson projection",
    )

    _assert_reference_match("38")


@pytest.mark.integration
def test_example_37b_orthographic_full_globe():
    """Test orthographic projection with an explicit full-globe bounding box.

    Exercises the case where lonmin/lonmax/latmin/latmax are all set to the
    full range (-180/180/-90/90), which previously produced rendering artefacts
    (wedge gaps or a seam column through the visible hemisphere).
    """
    data_file = Path(__file__).parent.parent / "data" / "example_ortho_fail.nc"
    if not data_file.exists():
        pytest.skip(f"Missing test data: {data_file}")

    f = cf.read(str(data_file))[0]
    # Get subspace time to use in title of plot
    time = f.coordinate("time").datetime_array.item(0)

    _configure_example_output("37b")

    cfp.mapset(
        proj="ortho",
        resolution="110m",
        lonmin=-180.0,
        lonmax=180.0,
        latmin=-90.0,
        latmax=90.0,
        lon_0=0.0,
        lat_0=0.0,
    )
    cfp.con(
        f,
        fill=True,
        lines=False,
        line_labels=False,
        title=f"At datetime {time!s}",
    )

    _assert_reference_match("37b")


@pytest.mark.integration
def test_example_nemo_1():
    """Test plotting of data on a NEMO grid including with feature close up."""
    data_file = Path(__file__).parent.parent / "data" / "nemo_eg260916.nc"
    if not data_file.exists():
        pytest.skip(f"Missing test data: {data_file}")

    fl = cf.read(str(data_file))
    f = fl[0].squeeze()

    _configure_example_output("nemo1")

    cfp.gopen(rows=2, columns=1, bottom=0.2)
    cfp.cscale("precip2_17lev")
    cfp.gpos(1)
    cfp.con(
        f,
        colorbar=None,
        lines=False,
        title=(
            "Total precipitation flux at midnight 1979-02-15 highlighted "
            "over the Tropical Indo-Pacific"
        ),
    )
    cfp.gpos(2)
    cfp.con(
        f.subspace(X=cf.wi(120, 180), Y=cf.wi(-25, 5)),
        lines=False,
    )
    cfp.gclose()

    _assert_reference_match("nemo1")


@pytest.mark.integration
def test_45_example_latex(ggap_file):
    """Test Example 45: subplots with LaTeX labelling."""
    if shutil.which("latex") is None:
        pytest.skip(
            "LaTeX is required for this test which uses 'use_tex=True'"
        )

    if not (DATA_DIR / "ggap.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'ggap.nc'}")

    u = ggap_file["eastward_wind"]
    v = ggap_file["northward_wind"]

    div = cf.div_xy(u, v, x_wrap=True, radius="earth")
    curl = cf.curl_xy(u, v, x_wrap=True, radius="earth")

    z_value = 200  # chosen Z value to plot the div and curl of

    # NOTE WELL: must not use _configure_example_output("45") here until
    # we set up a means to use setvars without resetting other config.,
    # else it resets the viewer so the actual plot doesn't (all) get
    # plotted on and associated with the test file to compare to.
    fname = str(TEST_GEN_DIR / "gen_fig_45.png")

    cfp.setvars(
        file=fname,
        viewer="matplotlib",
        use_tex=True,
        # Make font sizes larger than usual to make the symbols stand out
        text_fontsize=20,
        title_fontsize=30,
    )

    cfp.cscale("cmp_b2r")

    cfp.gopen(rows=2, orientation="portrait")

    cfp.gpos(1)
    cfp.con(
        div.subspace(Z=z_value),
        lines=False,
        colorbar_title=(r"$\nabla_h \cdot \mathbf{V}_h$ ($\mathrm{s}^{-1}$)"),
        title=(
            r"Wind horizontal divergence,"
            "\n"
            rf"$\nabla_h \cdot \mathbf{{V}}_h$ "
            rf"at $p = {z_value}\;\mathrm{{mbar}}$"
        ),
        colorbar_fontsize=20,
    )

    cfp.gpos(2)

    # This time set the number of colours below and above the midpoint to
    # move the centre (white colour) close to zero, for more comparable
    # midpoint of colour scales across the two plots shown adjacently.
    cfp.cscale("cmp_b2r", below=9, above=6)
    cfp.con(
        curl.subspace(Z=z_value),
        lines=False,
        colorbar_title=(
            r"$\zeta = (\nabla_h \times \mathbf{V}_h)"
            r"\cdot \mathbf{k}$ ($\mathrm{s}^{-1}$)"
        ),
        title=(
            r"Wind relative vorticity, "
            rf"$\zeta$ at $p = {z_value}\;\mathrm{{mbar}}$"
        ),
        colorbar_fontsize=20,
    )

    cfp.gclose()

    _assert_reference_match("45")


@pytest.mark.integration
def test_example_proj_titles():
    """Test Example 45: titles across the projections.

    Tests whether titles fit across the possible supported projections
    (excluding special cases such as UKCP tested separately).

    NOTE. This is a test example but NOT a documentation example (plot is too
    cluttered and therefore ugly, the main intention is to check titles
    appear and we want to keep all elements e.g. labelling to make sure
    everything fits alongside the title).
    """
    if not (DATA_DIR / "tas_A1.nc").exists():
        pytest.skip(f"Missing test data: {DATA_DIR / 'tas_A1.nc'}")

    f = cf.read(str(DATA_DIR / "tas_A1.nc"))[0]
    g = f.subspace(time=15)

    _configure_example_output("proj_titles")

    cfp.gopen(rows=3, columns=3, bottom=0.2)

    proj_names = [
        "cyl",
        "rotated",
        "merc",
        "robin",
        "ortho",
        "moll",
        "npstere",
        "spstere",
    ]

    for index, proj_name in enumerate(proj_names):
        cfp.mapset(proj=proj_name)

        # gpos expects 1 as first value, see:
        # https://github.com/NCAS-CMS/cf-plot/issues/76
        cfp.gpos(index + 1)

        cfp.con(g, title=f"Title for {proj_name} projection")

    # LCC case needs lat and lon boundaries set, so do outside loop
    cfp.gpos(9)
    cfp.mapset(proj="lcc", lonmin=-50, lonmax=50, latmin=20, latmax=85)
    cfp.con(g, title="Title for lcc projection")

    cfp.gclose()

    _assert_reference_match("proj_titles")


@pytest.mark.integration
def test_example_uk_euro_proj_titles():
    """Test Example 45: test title for the UKCP, OSGB and EuroPP projections.

    Tests whether titles fit on the special cases of the three Euro/UK
    projections, to complete the test of 'test_example_45_all_titles'
    covering all supported projections.

    NOTE. This is a test example but NOT a documentation example (plot is too
    cluttered and therefore ugly, the main intention is to check titles
    appear and we want to keep all elements e.g. labelling to make sure
    everything fits alongside the title).
    """
    ukcp_file = DATA_DIR / "ukcp_rcm_test.nc"
    if not ukcp_file.exists():
        pytest.skip(f"Missing test data: {ukcp_file}")

    f = cf.read(str(ukcp_file))[0]

    _configure_example_output("uk_euro_proj_titles")

    cfp.levs(-3, 7, 0.5)
    cfp.gopen(columns=3)

    proj_names = [
        "UKCP",
        "OSGB",
        "EuroPP",
    ]

    for index, proj_name in enumerate(proj_names):
        cfp.mapset(proj=proj_name, resolution="50m")

        # gpos expects 1 as first value, see:
        # https://github.com/NCAS-CMS/cf-plot/issues/76
        cfp.gpos(index + 1)

        cfp.con(f, title=f"Title for {proj_name} projection")

    cfp.gclose()

    _assert_reference_match("uk_euro_proj_titles")


@pytest.mark.integration
def test_example_numpy_arrays():
    """Test contour with raw numpy arrays."""
    # Create synthetic 2D data
    x = np.linspace(0, 10, 50)
    y = np.linspace(0, 10, 50)
    X, Y = np.meshgrid(x, y)
    field = np.sin(X) * np.cos(Y)

    fname = str(TEST_GEN_DIR / "gen_fig_numpy.png")
    cfp.setvars(file=fname, viewer="matplotlib")

    # Should accept raw arrays
    cfp.con(f=field, x=x, y=y)
