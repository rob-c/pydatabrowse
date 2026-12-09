"""Exception hierarchy and host-override seam for ``pydatabrowse``."""

from __future__ import annotations

__all__ = [
    "DataBrowseError",
    "UnsupportedFeatureError",
    "kept_mistakes",
    "mistakes",
    "root_error_type",
    "unsupported_error",
    "unsupported_error_type",
    "use_error_types",
]


class DataBrowseError(Exception):
    """Base exception for ``pydatabrowse`` workbench and plotting operations."""


class UnsupportedFeatureError(DataBrowseError):
    """Raised when an unsupported data source, chart, or operation is requested."""


_ROOT_ERROR: type[Exception] = DataBrowseError
_UNSUPPORTED_ERROR: type[Exception] = UnsupportedFeatureError


def use_error_types(
    root_error_type: type[Exception] | None = None,
    unsupported_error_type: type[Exception] | None = None,
) -> None:
    """Install host exception classes raised and caught by ``pydatabrowse``."""
    global _ROOT_ERROR, _UNSUPPORTED_ERROR
    if root_error_type is not None:
        _ROOT_ERROR = root_error_type
    if unsupported_error_type is not None:
        _UNSUPPORTED_ERROR = unsupported_error_type


def root_error_type() -> type[Exception]:
    """Return the active base error class (for ``except`` clauses)."""
    return _ROOT_ERROR


def unsupported_error_type() -> type[Exception]:
    """Return the active unsupported-feature error class (for ``except`` clauses)."""
    return _UNSUPPORTED_ERROR


def unsupported_error(message: str) -> Exception:
    """Construct the active unsupported-feature exception with ``message``."""
    return _UNSUPPORTED_ERROR(message)


def mistakes() -> tuple[type[Exception], ...]:
    """Exception tuple representing recoverable user or I/O mistakes."""
    return (_ROOT_ERROR, DataBrowseError, OSError, ValueError, KeyError)


def kept_mistakes() -> tuple[type[Exception], ...]:
    """Exception tuple representing recoverable column-caching mistakes."""
    return (KeyError, ValueError, TypeError, _UNSUPPORTED_ERROR, UnsupportedFeatureError)
