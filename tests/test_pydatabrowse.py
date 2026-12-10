"""Standalone tests for pydatabrowse without CERN ROOT or xrdroot."""

from __future__ import annotations

import importlib
import pathlib
import sys

import numpy as np
import pytest

import pydatabrowse
from pydatabrowse import (
    Bars,
    Cells,
    DataBrowseError,
    MarkedRegion,
    MarkedShape,
    NamedCut,
    PlotData,
    Points,
    Session,
    Surface,
    UnsupportedFeatureError,
    View,
)
from pydatabrowse.errors import kept_mistakes, mistakes, use_error_types
from pydatabrowse.hooks import backend, child_bootstrap, parse_url, use_backend, use_child_bootstrap


def test_all_modules_import_without_xrdroot(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "xrdroot", None)
    root = pathlib.Path(pydatabrowse.__file__).parent
    imported = 0
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root.parent).with_suffix("")
        parts = list(rel.parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        importlib.import_module(".".join(parts))
        imported += 1
    assert imported >= 45


def test_session_round_trips_regions_shapes_and_cuts() -> None:
    session = Session(
        file="/data/sample.root",
        tree="events",
        cuts=[NamedCut(name="c1", expression="x > 0", enabled=True)],
        regions={"x": [MarkedRegion(name="r1", low=-1.0, high=1.0)]},
        shapes={
            "y:x": [
                MarkedShape(
                    name="s1",
                    kind="polygon",
                    x_expression="x",
                    y_expression="y",
                    x=(0.0, 1.0, 1.0),
                    y=(0.0, 0.0, 1.0),
                )
            ]
        },
    )
    loaded = Session.from_json(session.to_json())
    assert loaded.tree == "events"
    assert loaded.cuts == session.cuts
    assert loaded.regions == session.regions
    assert loaded.shapes == session.shapes
    assert loaded.selection() == "x > 0"


def test_view3d_projection_and_rotation_stay_finite() -> None:
    view = View(theta=30.0, phi=35.0)
    rotated = view.turned(45.0, -15.0)
    assert rotated.phi != view.phi
    px, py = rotated.project(0.5, 0.5, 0.5)
    assert np.isfinite(px) and np.isfinite(py)
    walls = rotated.walls()
    assert len(walls.floor) == 4


def test_hooks_and_error_seams_work_cleanly() -> None:
    assert parse_url("file:///tmp/demo.root").is_local is True
    assert parse_url("root://host//file.root").is_local is False
    with pytest.raises(UnsupportedFeatureError):
        backend("open_root")("demo.root")

    use_child_bootstrap("demo.bootstrap")
    assert child_bootstrap() == "demo.bootstrap"
    use_child_bootstrap("")

    class CustomBase(Exception):
        pass

    class CustomUnsupported(CustomBase):
        pass

    try:
        use_error_types(CustomBase, CustomUnsupported)
        assert CustomBase in mistakes()
        assert CustomUnsupported in kept_mistakes()
    finally:
        use_error_types(DataBrowseError, UnsupportedFeatureError)

    sentinel = object()
    old = backend("ESTIMATE")
    try:
        use_backend(ESTIMATE=sentinel)
        assert backend("ESTIMATE") is sentinel
    finally:
        use_backend(ESTIMATE=old)


def test_qt_plot_widget_paints_1d_2d_and_3d_surfaces_and_clouds() -> None:
    PySide6 = pytest.importorskip("PySide6")
    assert PySide6 is not None
    from pydatabrowse import qtbridge
    from pydatabrowse.qt.plot import PlotWidget
    from pydatabrowse.qt.plot3d import _heights, coarsened
    from pydatabrowse.qt.plotparts import Look

    qtbridge.application()
    widget = PlotWidget()
    widget.resize(360, 260)

    # 1-D histogram
    edges = np.linspace(-3.0, 3.0, 21)
    counts = np.exp(-0.5 * (0.5 * (edges[:-1] + edges[1:])) ** 2) * 50.0
    plot1d = PlotData(
        title="1-D",
        x_label="x",
        y_label="Entries",
        bars=(Bars(edges=edges, values=counts, errors=np.sqrt(counts), label="h1"),),
    )
    widget.set_data(plot1d)
    assert widget.grab().width() > 0

    # 2-D heatmap + contour surface
    gx = np.linspace(-2.0, 2.0, 13)
    gy = np.linspace(-2.0, 2.0, 13)
    zz = np.outer(np.exp(-0.5 * gx[:-1] ** 2), np.exp(-0.5 * gy[:-1] ** 2)) * 20.0
    plot2d = PlotData(
        title="2-D",
        x_label="x",
        y_label="y",
        cells=Cells(x_edges=gx, y_edges=gy, values=zz),
        surface=Surface(x=gx[:-1], y=gy[:-1], z=zz, levels=(5.0, 10.0, 15.0)),
        chart="COLZ",
    )
    widget.set_data(plot2d)
    assert widget.grab().width() > 0

    # 3-D SURF1 surface: coarsening during drag must preserve z-height scale (no 4x amplification)
    gx3 = np.linspace(-3.0, 3.0, 41)
    gy3 = np.linspace(-3.0, 3.0, 41)
    xx, yy = np.meshgrid(0.5 * (gx3[:-1] + gx3[1:]), 0.5 * (gy3[:-1] + gy3[1:]), indexing="ij")
    wave = np.sin(xx) * np.cos(yy)
    cells3d = Cells(x_edges=gx3, y_edges=gy3, values=wave)
    plot3d = PlotData(
        title="Wave",
        x_label="x",
        y_label="y",
        z_label="z",
        cells=cells3d,
        chart="SURF1",
    )
    full_z = _heights(cells3d, plot3d, Look(360, 260, coarse=False))
    drag_z = _heights(coarsened(cells3d), plot3d, Look(360, 260, coarse=True))
    assert float(np.max(drag_z)) <= float(np.max(full_z)) + 1e-12
    assert float(np.min(drag_z)) >= float(np.min(full_z)) - 1e-12
    widget.set_data(plot3d)
    assert widget.grab().width() > 0

    # 3-D point cloud
    rng = np.random.default_rng(7)
    pts = rng.normal(0.0, 1.0, (200, 3))
    plot_cloud = PlotData(
        title="Cloud",
        x_label="x",
        y_label="y",
        z_label="z",
        points=Points(
            x=pts[:, 0],
            y=pts[:, 1],
            z=pts[:, 2],
            ranges=((-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0)),
            total=200,
        ),
        chart="PCOL",
    )
    widget.set_data(plot_cloud)
    assert widget.grab().width() > 0

    # 2-D scatter points
    plot_pts = PlotData(
        title="Points",
        x_label="x",
        y_label="y",
        points=Points(x=pts[:20, 0], y=pts[:20, 1], ranges=((-3.0, 3.0), (-3.0, 3.0)), total=20),
        chart="SCAT",
    )
    widget.set_data(plot_pts)
    assert widget.grab().width() > 0
