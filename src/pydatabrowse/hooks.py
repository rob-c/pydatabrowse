"""Host data-source, formula, fitting, and file-I/O hooks for ``pydatabrowse``."""

from __future__ import annotations

import pathlib
from dataclasses import dataclass
from typing import Any

from pyfit.function import Function as _PYFIT_Function
from pyformula import compile_formula as _pf_compile_formula
from pyformula import evaluate_together as _pf_evaluate_together
from pyformula.functions import FUNCTIONS as _PF_FUNCTIONS
from pyformula.functions import Function as _PF_Function
from pyformula.jagged import Jagged as _PF_Jagged
from pyformula.names import Names as _PF_Names

from . import errors as _errors

__all__ = [
    "MAX_PANELS",
    "backend",
    "child_bootstrap",
    "is_jagged",
    "make_jagged",
    "numeric",
    "parse_url",
    "use_backend",
    "use_child_bootstrap",
    "use_url_parser",
]

#: Maximum panels shown in a multi-branch comparison grid.
MAX_PANELS = 24


class _MissingType:
    """Sentinel class for optional host object types so ``isinstance`` stays safely ``False``."""


@dataclass(frozen=True)
class _LocalUrl:
    is_local: bool
    path: str


_URL_PARSER: Any = None


def use_url_parser(fn: Any) -> None:
    """Install host URL parser returning an object with ``.is_local`` and ``.path``."""
    global _URL_PARSER
    _URL_PARSER = fn


def parse_url(text: str) -> Any:
    if _URL_PARSER is not None:
        return _URL_PARSER(text)
    raw = str(text)
    if "://" in raw and not raw.startswith("file://"):
        return _LocalUrl(False, raw)
    path = raw[7:] if raw.startswith("file://") else raw
    return _LocalUrl(True, str(pathlib.Path(path)))


def numeric(viewer: Any) -> list[str]:
    """Names of single-value numeric columns on ``viewer``."""
    return [
        column.name
        for column in viewer.columns()
        if not column.jagged and column.type.startswith(("float", "int", "uint", "bool"))
    ]


def _missing_callable(name: str) -> Any:
    def _refuse(*_args: Any, **_kwargs: Any) -> Any:
        raise _errors.unsupported_error(
            f"{name} requires a registered file/table backend; install xrdroot or register a "
            "backend with pydatabrowse.hooks.use_backend()"
        )

    return _refuse


_DEFAULTS: dict[str, Any] = {
    "open_root": _missing_callable("open_root"),
    "create": _missing_callable("create"),
    "macro_text": _missing_callable("macro_text"),
    "compile_formula": _pf_compile_formula,
    "evaluate_together": _pf_evaluate_together,
    "TreeNames": _PF_Names,
    "FUNCTIONS": _PF_FUNCTIONS,
    "FormulaFunction": _PF_Function,
    "TMATH": (),
    "FitFunction": _PYFIT_Function,
    "fit_shapes": None,
    "Graph": _MissingType,
    "Graph2D": _MissingType,
    "GRAPHS2D": (),
    "graph2d_members": _missing_callable("graph2d_members"),
    "Stack": _MissingType,
    "MultiGraph": _MissingType,
    "Group": _MissingType,
    "TREE_CLASSES": (),
    "TTreeViewer": _MissingType,
    "ESTIMATE": 1000,
    "DrawnHistogram": _MissingType,
    "DrawnProfile": _MissingType,
    "Filling": _MissingType,
    "axes_for": _missing_callable("axes_for"),
    "is_integer": lambda *_a, **_kw: False,
    "plan": _missing_callable("plan"),
    "Jagged": _PF_Jagged,
}

_BACKEND: dict[str, Any] = dict(_DEFAULTS)
_BOOTSTRAP_MODULE: str = ""


def use_backend(**items: Any) -> None:
    """Register host backend implementations (e.g. from ``xrdroot``)."""
    _BACKEND.update(items)


def backend(name: str) -> Any:
    """Look up a registered backend symbol by ``name``."""
    return _BACKEND[name]


def use_child_bootstrap(module_name: str) -> None:
    """Register a module imported in spawned worker processes to wire host hooks."""
    global _BOOTSTRAP_MODULE
    _BOOTSTRAP_MODULE = str(module_name)


def child_bootstrap() -> str:
    """Return the registered worker-process bootstrap module name, if any."""
    return _BOOTSTRAP_MODULE


def is_jagged(value: Any) -> bool:
    """Whether ``value`` is a jagged array from ``pyformula`` or the host backend."""
    host = _BACKEND["Jagged"]
    return isinstance(value, (_PF_Jagged, host))


def make_jagged(content: Any, offsets: Any) -> Any:
    """Construct a jagged array using the registered host ``Jagged`` class."""
    return _BACKEND["Jagged"](content, offsets)
