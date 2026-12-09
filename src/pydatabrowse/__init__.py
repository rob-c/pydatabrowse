"""Pure-Python scientific data workbench & interactive 1-D/2-D/3-D Qt plotting toolkit.

Provides a PySide6 + NumPy interactive data explorer and scientific plot renderer (1-D histograms
with pull strips, 2-D heatmaps/contours, interactive rotatable 3-D LEGO/SURF/point-cloud canvases,
drag-to-select regions, live spline/curve fitting, and replayable sessions) with no CERN ROOT
dependency.
"""

from __future__ import annotations

from .bench.plotdata import Band, Bars, Cells, Curve, PlotData, Points, Profile, Pulls, Surface
from .bench.view3d import View
from .errors import DataBrowseError, UnsupportedFeatureError, use_error_types
from .hooks import use_backend
from .session import MarkedRegion, MarkedShape, NamedCut, Session

__all__ = [
    "Band",
    "Bars",
    "Cells",
    "Curve",
    "DataBrowseError",
    "MarkedRegion",
    "MarkedShape",
    "NamedCut",
    "PlotData",
    "Points",
    "Profile",
    "Pulls",
    "Session",
    "Surface",
    "UnsupportedFeatureError",
    "View",
    "use_backend",
    "use_error_types",
]
