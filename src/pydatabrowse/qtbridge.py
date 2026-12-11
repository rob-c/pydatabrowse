"""Lazy PySide6 module loader and Qt application helpers with host-delegation seam."""

from __future__ import annotations

import os
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

from . import errors as _errors

__all__ = [
    "OPEN",
    "application",
    "busy",
    "closed",
    "event_filter",
    "has_display",
    "opened",
    "process_events",
    "qt_modules",
    "run",
    "single_shot",
    "standard_icon",
    "use_qt_backend",
    "web_engine",
]

OPEN: list[Any] = []
_FILTER: list[type] = []
_HOST_QT_MODULES: Any = None
_HOST_QT_HELPER: Any = None
_HOST_WEB_ENGINE: Any = None

OFFSCREEN_FLAGS = "--no-sandbox --disable-gpu --disable-software-rasterizer"


def use_qt_backend(
    qt_modules_fn: Any = None, qt_helper: Any = None, web_engine_fn: Any = None
) -> None:
    """Delegate Qt loading and window lifecycle helpers to a host package (e.g. ``xrdroot``)."""
    global _HOST_QT_MODULES, _HOST_QT_HELPER, _HOST_WEB_ENGINE
    if qt_modules_fn is not None:
        _HOST_QT_MODULES = qt_modules_fn
    if qt_helper is not None:
        _HOST_QT_HELPER = qt_helper
    if web_engine_fn is not None:
        _HOST_WEB_ENGINE = web_engine_fn


def qt_modules() -> Any:
    """Return ``(QtCore, QtGui, QtWidgets)`` from PySide6, or refuse with install instructions."""
    if _HOST_QT_MODULES is not None:
        return _HOST_QT_MODULES()
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
    except ImportError:
        raise _errors.unsupported_error(
            "pydatabrowse desktop windows need PySide6: pip install 'pydatabrowse[qt]'."
        ) from None
    return QtCore, QtGui, QtWidgets


def has_display() -> bool:
    if _HOST_QT_HELPER is not None:
        return bool(_HOST_QT_HELPER.has_display())
    if os.environ.get("QT_QPA_PLATFORM"):
        return True
    if sys.platform in ("darwin", "win32"):
        return True
    return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))


def application() -> Any:
    if _HOST_QT_HELPER is not None:
        return _HOST_QT_HELPER.application()
    widgets = qt_modules()[2]
    return widgets.QApplication.instance() or widgets.QApplication(sys.argv[:1])


def process_events() -> bool:
    if _HOST_QT_HELPER is not None:
        return bool(_HOST_QT_HELPER.process_events())
    widgets = sys.modules.get("PySide6.QtWidgets")
    running = widgets.QApplication.instance() if widgets is not None else None
    if running is None:
        return False
    running.processEvents()
    return True


@contextmanager
def busy() -> Iterator[None]:
    if _HOST_QT_HELPER is not None:
        with _HOST_QT_HELPER.busy():
            yield
        return
    widgets = sys.modules.get("PySide6.QtWidgets")
    running = widgets.QApplication.instance() if widgets is not None else None
    if running is None:
        yield
        return
    core = sys.modules["PySide6.QtCore"]
    running.setOverrideCursor(core.Qt.CursorShape.WaitCursor)
    try:
        yield
    finally:
        running.restoreOverrideCursor()


def opened(window: Any) -> None:
    if _HOST_QT_HELPER is not None:
        _HOST_QT_HELPER.opened(window)
        return
    if window not in OPEN:
        OPEN.append(window)


def closed(window: Any) -> None:
    if _HOST_QT_HELPER is not None:
        _HOST_QT_HELPER.closed(window)
        return
    if window in OPEN:
        OPEN.remove(window)


def single_shot(ms: int, fn: Callable[[], Any]) -> None:
    if _HOST_QT_HELPER is not None:
        _HOST_QT_HELPER.single_shot(ms, fn)
        return
    core = qt_modules()[0]
    core.QTimer.singleShot(int(ms), fn)


def standard_icon(name: str) -> Any:
    if _HOST_QT_HELPER is not None:
        return _HOST_QT_HELPER.standard_icon(name)
    widgets = qt_modules()[2]
    app = application()
    enum = getattr(widgets.QStyle.StandardPixmap, name, None)
    return app.style().standardIcon(enum) if enum is not None else None


def run() -> int:
    if _HOST_QT_HELPER is not None:
        return int(_HOST_QT_HELPER.run())
    if not OPEN:
        return 0
    return int(application().exec())


def event_filter(watched: Any, handler: Callable[[Any], bool]) -> Any:
    """Watch ``watched``'s events with ``handler``, which says whether it took each one."""
    if _HOST_QT_HELPER is not None:
        return _HOST_QT_HELPER.event_filter(watched, handler)
    if not _FILTER:
        core = qt_modules()[0]

        class Filter(core.QObject):  # type: ignore[misc, name-defined]
            def __init__(self, parent: Any, callback: Callable[[], Any]) -> None:
                super().__init__(parent)
                self._handler = callback

            def eventFilter(self, _watched: Any, event: Any) -> bool:
                live = self._handler()
                return bool(live(event)) if live is not None else False

        _FILTER.append(Filter)
    import weakref

    held: Callable[[], Any] = (
        weakref.WeakMethod(handler) if hasattr(handler, "__self__") else (lambda: handler)
    )
    made = _FILTER[0](watched, held)
    watched.installEventFilter(made)
    return made


def web_engine() -> Any:
    """Return ``PySide6.QtWebEngineWidgets`` or ``None`` if unavailable."""
    if _HOST_WEB_ENGINE is not None:
        return _HOST_WEB_ENGINE()
    if os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", OFFSCREEN_FLAGS)
    try:
        from PySide6 import QtWebEngineWidgets
    except ImportError:
        return None
    return QtWebEngineWidgets
