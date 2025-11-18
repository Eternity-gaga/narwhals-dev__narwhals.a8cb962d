from __future__ import annotations

import ast
import sys

BANNED_IMPORTS = {
    "cudf",
    "dask",
    "dask.dataframe",
    "dask_expr",
    "duckdb",
    "ibis",
    "modin",
    "numpy",
    "pandas",
    "polars",
    "pyarrow",
}


class ImportPandasChecker(ast.NodeVisitor):

    def __init__(self, file_name: str, lines: list[str]) ->None:
        """Initialize the checker with file information and state"""
        self.file_name = file_name
        self.lines = lines
        self.found_import = False

    def visit_If(self, node: ast.If) ->None:
        """Visit If nodes (including conditional imports)"""
        # Continue visiting child nodes
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) ->None:
        """Check regular import statements for banned imports"""
        for alias in node.names:
            if alias.name in BANNED_IMPORTS:
                self.found_import = True
                print(
                    f"Found banned import '{alias.name}' in "
                    f"{self.file_name}:{node.lineno}"
                )

    def visit_ImportFrom(self, node: ast.ImportFrom) ->None:
        """Check from-import statements for banned imports"""
        if node.module in BANNED_IMPORTS:
            self.found_import = True
            print(
                f"Found banned import from '{node.module}' in "
                f"{self.file_name}:{node.lineno}"
            )
        elif node.module and any(
            f"{node.module}.{name.name}" in BANNED_IMPORTS
            for name in node.names
        ):
            self.found_import = True
            print(
                f"Found banned import from '{node.module}' in "
                f"{self.file_name}:{node.lineno}"
            )


def check_import_pandas(filename: str) -> bool:
    with open(filename) as file:
        content = file.read()
    tree = ast.parse(content, filename=filename)

    checker = ImportPandasChecker(filename, content.splitlines())
    checker.visit(tree)

    return checker.found_import


if __name__ == "__main__":
    ret = 0
    for filename in sys.argv[1:]:
        if not filename.endswith(".py"):
            continue
        ret |= check_import_pandas(filename)
    sys.exit(ret)
