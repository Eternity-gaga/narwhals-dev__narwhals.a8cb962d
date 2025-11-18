from __future__ import annotations

from typing import Any

from narwhals._ibis.dataframe import map_ibis_dtype_to_narwhals_dtype


class IbisInterchangeSeries:
    def __init__(self, df: Any) -> None:
        self._native_series = df

    def __narwhals_series__(self) -> Any:
        return self

    def __getattr__(self, attr: str) -> Any:
        if attr == "dtype":
            return map_ibis_dtype_to_narwhals_dtype(self._native_series.type())
        raise NotImplementedError(msg)
