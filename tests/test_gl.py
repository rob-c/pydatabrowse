"""Standalone tests for ``pydatabrowse.gl`` and default ``pyfit.Function`` hook."""

from __future__ import annotations

import sys

import numpy as np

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
