from __future__ import annotations

import importlib
import inspect
from enum import Enum
from enum import auto
from pathlib import Path
from typing import Any
from typing import Final
from typing import NamedTuple

import polars as pl
from jinja2 import Template

TEMPLATE_PATH: Final[Path] = Path("utils") / "api-completeness.md.jinja"
DESTINATION_PATH: Final[Path] = Path("docs") / "api-completeness"


class BackendType(Enum):
    LAZY = auto()
    EAGER = auto()
    BOTH = auto()


class Backend(NamedTuple):
    name: str
    module: str
    type_: BackendType


MODULES = ["dataframe", "series", "expr"]

BACKENDS = [
    Backend(name="pandas-like", module="_pandas_like", type_=BackendType.EAGER),
    Backend(name="arrow", module="_arrow", type_=BackendType.EAGER),
    Backend(name="dask", module="_dask", type_=BackendType.LAZY),
]

EXCLUDE_CLASSES = {"BaseFrame", "Then", "When"}

DIRECTLY_IMPLEMENTED_METHODS = ["pipe"]


def get_class_methods(kls: type[Any]) -> list[str]:
    return [m[0] for m in inspect.getmembers(kls) if not m[0].startswith("_")]


def parse_module(module_name: str, backend: str, nw_class_name: str) -> list[str]:
    try:
        module_ = importlib.import_module(f"narwhals.{backend}.{module_name}")
        class_ = inspect.getmembers(
            module_,
            predicate=lambda c: inspect.isclass(c) and c.__name__.endswith(nw_class_name),
        )
        methods_ = (
            get_class_methods(class_[0][1]) + DIRECTLY_IMPLEMENTED_METHODS
            if class_
            else []
        )

    except ModuleNotFoundError:
        methods_ = []

    return methods_


def get_backend_completeness_table() -> None:
    pass


_ = get_backend_completeness_table()
