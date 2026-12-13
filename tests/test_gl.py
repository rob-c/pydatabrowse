"""Standalone tests for ``pydatabrowse.gl`` and default ``pyfit.Function`` hook."""

from __future__ import annotations

import sys

import numpy as np
import pytest

from pydatabrowse import gl, hooks
from pydatabrowse.gl.scene import camera_data, scene_data


def test_gl_scene_and_fit_function_default_without_xrdroot(monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "xrdroot", None)
    assert hooks.backend("FitFunction").__name__ == "Function"
    cam = camera_data(0)
    assert isinstance(cam, dict)
    data = scene_data([])
    assert isinstance(data, dict)
    assert np.isfinite(gl.DEFAULTS["opacity"])


def test_a_viewer_no_window_shows_still_loads_its_page_and_is_left_hidden(monkeypatch) -> None:
    """In batch nothing is ever shown, and a browser may leave a hidden page's scripts unloaded."""
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    qtbridge = pytest.importorskip("pydatabrowse.qtbridge")
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    from PySide6.QtCore import Qt

    assert qtbridge.web_engine() is not None
    application = qtbridge.application()
    view = gl.GLView(panel=False)
    try:
        assert application is not None and view.settle(60.0)
        assert view.summary()["pieces"] == 0
        assert not view.widget.isVisible()
        assert not view.widget.testAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    finally:
        view.close()
