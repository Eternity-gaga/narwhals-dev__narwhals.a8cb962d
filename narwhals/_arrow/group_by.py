from __future__ import annotations

from copy import copy
from typing import TYPE_CHECKING
from typing import Any
from typing import Callable
from typing import Iterator

from narwhals._expression_parsing import is_simple_aggregation
from narwhals._expression_parsing import parse_into_exprs
from narwhals.utils import remove_prefix

if TYPE_CHECKING:
    from narwhals._arrow.dataframe import ArrowDataFrame
    from narwhals._arrow.expr import ArrowExpr
    from narwhals._arrow.typing import IntoArrowExpr

POLARS_TO_ARROW_AGGREGATIONS = {
    "len": "count",
    "n_unique": "count_distinct",
    "std": "stddev",
    "var": "variance",  # currently unused, we don't have `var` yet
}


def get_function_name_option(function_name: str) -> Any | None:
    """Map specific pyarrow compute function to respective option to match polars behaviour."""
    import pyarrow.compute as pc  # ignore-banned-import

    function_name_to_options = {
        "count": pc.CountOptions(mode="all"),
        "count_distinct": pc.CountOptions(mode="all"),
        "stddev": pc.VarianceOptions(ddof=1),
        "variance": pc.VarianceOptions(ddof=1),
    }
    return function_name_to_options.get(function_name)


class ArrowGroupBy:
    def __init__(self, df: ArrowDataFrame, keys: list[str]) -> None:
        import pyarrow as pa  # ignore-banned-import()

        self._df = df
        self._keys = list(keys)
        self._grouped = pa.TableGroupBy(self._df._native_frame, list(self._keys))

    def agg(
        self,
        *aggs: IntoArrowExpr,
        **named_aggs: IntoArrowExpr,
    ) -> ArrowDataFrame:
        exprs = parse_into_exprs(
            *aggs,
            namespace=self._df.__narwhals_namespace__(),
            **named_aggs,
        )
        output_names: list[str] = copy(self._keys)
        for expr in exprs:
            if expr._output_names is None:
                msg = (
                    "Anonymous expressions are not supported in group_by.agg.\n"
                    "Instead of `nw.all()`, try using a named expression, such as "
                    "`nw.col('a', 'b')`\n"
                )
                raise ValueError(msg)
            output_names.extend(expr._output_names)

        return agg_arrow(
            self._grouped,
            exprs,
            self._keys,
            output_names,
            self._df._from_native_frame,
        )

    def __iter__(self) -> Iterator[tuple[Any, ArrowDataFrame]]:
        key_values = (
            self._df.select(*self._keys)
            .unique(subset=self._keys, keep="first")
            .iter_rows()
        )
        nw_namespace = self._df.__narwhals_namespace__()
        yield from (
            (
                key_value,
                self._df.filter(
                    *[nw_namespace.col(k) == v for k, v in zip(self._keys, key_value)]
                ),
            )
            for key_value in key_values
        )


def agg_arrow(grouped: Any, exprs: list[ArrowExpr], keys: list[str],
    output_names: list[str], from_dataframe: Callable[[Any], ArrowDataFrame]
    ) ->ArrowDataFrame:
    """TODO: Implement this function"""
    import pyarrow as pa
    import pyarrow.compute as pc

    # Initialize empty lists to store aggregation results
    agg_results = []
    current_output_idx = len(keys)

    for expr in exprs:
        if not is_simple_aggregation(expr):
            raise ValueError("Only simple aggregations are supported in group_by.agg")

        for root_name in expr._root_names:
            function_name = expr._function_name
            arrow_function = POLARS_TO_ARROW_AGGREGATIONS.get(function_name, function_name)
            options = get_function_name_option(arrow_function)

            # Perform the aggregation
            if arrow_function == "count":
                # Count doesn't need a column name
                result = grouped.aggregate([(None, arrow_function, options)])
            else:
                result = grouped.aggregate([(root_name, arrow_function, options)])

            # Extract the aggregated column
            agg_col = result.column(len(keys) + len(agg_results))
            agg_results.append(agg_col)

            current_output_idx += 1

    # Combine keys and aggregated columns
    key_columns = [grouped.key(i) for i in range(len(keys))]
    result_table = pa.table({**{k: v for k, v in zip(keys, key_columns)},
                           **{output_names[len(keys) + i]: agg_results[i] 
                              for i in range(len(agg_results))}})

    return from_dataframe(result_table)
