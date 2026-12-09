# pydatabrowse

Pure-Python scientific data workbench and interactive 1-D/2-D/3-D Qt plotting toolkit.

Extracted from [`xrdroot`](https://github.com/rob-c/xrdroot) as a standalone, dependency-light
library with no CERN ROOT dependency.

## Features

- **Declarative plot data model (`pydatabrowse.bench.plotdata`)**: immutable `PlotData`, `Bars`,
  `Cells`, `Curve`, `Points`, `Profile`, `Surface`, `Pulls`, `Band`, and `Shape` descriptors.
- **Interactive 1-D / 2-D / 3-D Qt canvas (`pydatabrowse.qt`)**:
  - 1-D histograms with pull/ratio strips, error bars, log axes, and drag-to-select regions.
  - 2-D heatmaps, Bird/Viridis colour maps, marching-squares contours, and polygonal/rectangular
    region drawing.
  - Interactive rotatable 3-D `LEGO` / `SURF` / `PCOL` (point cloud) canvases with smooth drag
    decimation and depth-sorted face painting (`pydatabrowse.bench.view3d` +
    `pydatabrowse.qt.plot3d`).
- **Session persistence (`pydatabrowse.session`)**: JSON-serialisable `Session`, `NamedCut`,
  `MarkedRegion`, and `MarkedShape` state for replayable exploratory workflows.
- **Workbench controller (`pydatabrowse.bench`)**: streaming chunked data reading, LRU column
  cache, spline/curve/2-D surface fitting explorers, and pluggable host backends via
  `pydatabrowse.hooks.use_backend()`.

## Installation

```bash
pip install "pydatabrowse @ git+https://github.com/rob-c/pydatabrowse@v1.0.0"
# With Qt desktop widgets:
pip install "pydatabrowse[qt] @ git+https://github.com/rob-c/pydatabrowse@v1.0.0"
```

## Quick example

```python
import numpy as np
from pydatabrowse import Bars, PlotData, View

edges = np.linspace(-3.0, 3.0, 41)
counts = np.exp(-0.5 * (0.5 * (edges[:-1] + edges[1:])) ** 2) * 100.0
plot = PlotData(
    title="Gaussian",
    x_label="x",
    y_label="Entries",
    bars=(Bars(edges=edges, values=counts, errors=np.sqrt(counts), label="Gaussian"),),
)
view = View(theta=30.0, phi=35.0).turned(15.0, -5.0)
```
